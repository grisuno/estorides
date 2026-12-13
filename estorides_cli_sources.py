"""
estorides_cli_sources
=====================
``estorides source``: write, check and try source YAMLs from the terminal.
See ``spec/source_trial.md``.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import sys
from pathlib import Path
from typing import Any

import yaml

from estorides_core.config import SOURCES_DIR, USER_SOURCES_DIR
from estorides_core.contact_gate import grant_for_seed
from estorides_core.orchestrator import Orchestrator
from estorides_core.source_loader import Source, SourceRegistry
from estorides_core.source_schema import SourceInvalid, SourceIssue, check_name
from estorides_core.source_trial import try_source
from estorides_core.tool_catalog import find_tool
from estorides_core.user_catalog import read_yaml_documents
from estorides_core.validation import QueryValidationError, validate_query

_TEMPLATE = """\
# A source for Estorides. Lines after # are only notes.
# Check it with:  estorides source validate {file}
# Try it with:    estorides source test {name} TARGET
name: {name}
description: {description}
category: 20. System Tools (Kali)
enabled: true

# none: it never touches the target. broker: a third party does.
# active: it connects to the target.
contact: {contact}

# What you can search with it: domain, ipv4, cidr, email, username, phone, url...
applies_to: [domain]

tool:
  binary: {binary}
  # One item per argument, as you would type them. {{query}} is the target.
  args: ["{{query}}"]
  timeout: 300
  # If the program writes a file, name it here and in args:
  # output_file: "{{outdir}}/result.json"

# How to read what it prints. `lines` keeps the lines that contain `match`.
# Others: regex, json, jsonl, csv, xml. See docs/crear_tu_fuente.md
parse:
  format: lines
  # match: "open"

# How much to trust it, from A (official record) to F.
reliability: C
source_type: secondary
"""


def _registry() -> SourceRegistry:
    registry = SourceRegistry(SOURCES_DIR, USER_SOURCES_DIR)
    registry.load()
    return registry


def _print_issues(where: str, issues: Any) -> None:
    for issue in issues:
        print(f"{where}: {issue['field']} {issue['problem']}. {issue['fix']}", file=sys.stderr)


def cmd_list(args: argparse.Namespace) -> int:
    registry = _registry()
    for source in registry.catalog():
        origin = registry.origin(source["name"])
        if args.mine and origin == "shipped":
            continue
        state = "" if source["enabled"] else " (off)"
        print(f"{source['name']:34} {origin:8} {source['contact']:7} "
              f"{','.join(source['applies_to'])}{state}")
    return 0


def cmd_validate(args: argparse.Namespace) -> int:
    """Problems of the files given, or of the whole catalog."""
    registry = _registry()
    if not args.files:
        for problem in registry.problems:
            _print_issues(problem["file"], problem["issues"])
        print(f"{len(registry.catalog())} sources, {len(registry.problems)} file(s) with problems")
        return 1 if registry.problems else 0
    failed = False
    for file in args.files:
        try:
            docs = read_yaml_documents(Path(file))
            issues = [i for doc in docs for i in registry.check(doc).issues]
            if not docs:
                issues = [SourceIssue("(file)", "is empty", "Start with name:")]
        except SourceInvalid as exc:
            issues = list(exc.issues)
        _print_issues(file, [i.to_dict() for i in issues])
        failed = failed or bool(issues)
        if not issues:
            print(f"{file}: ok")
    return 1 if failed else 0


def cmd_new(args: argparse.Namespace) -> int:
    spec = find_tool(args.tool)
    if spec is None:
        print(f"{args.tool} is not a tool of the catalog. If it is installed, run: "
              f"estorides tool trust {args.tool}", file=sys.stderr)
        return 1
    try:
        check_name(args.name)
    except ValueError as exc:
        print(f"name {exc}", file=sys.stderr)
        return 1
    path = USER_SOURCES_DIR / f"{args.name}.yaml"
    if path.exists() or args.name in {s["name"] for s in _registry().catalog()}:
        print(f"there is already a source called {args.name}", file=sys.stderr)
        return 1
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    description = json.dumps(spec.description or f"Runs {spec.binary}", ensure_ascii=False)
    path.write_text(_TEMPLATE.format(
        name=args.name, file=path, binary=spec.binary, contact=spec.min_contact, description=description,
    ), encoding="utf-8")
    print(f"wrote {path}. Open it in a text editor, then: estorides source test {args.name} TARGET")
    return 0


def _find(registry: SourceRegistry, name: str) -> Source:
    """A source by name, or the one inside a file."""
    known = {s["name"]: s for s in registry.catalog()}
    if name in known:
        return known[name]
    if not Path(name).is_file():
        raise SourceInvalid([SourceIssue("name", f"{name} is no source or file", "See: estorides source list")])
    docs = read_yaml_documents(Path(name))
    if len(docs) != 1:
        raise SourceInvalid([SourceIssue("(file)", "must hold exactly one source", "Split it.")])
    source, issues = registry.check(docs[0])
    if source is None:
        raise SourceInvalid(issues)
    return Source(source)


def cmd_test(args: argparse.Namespace) -> int:
    orchestrator = Orchestrator()
    try:
        source = _find(orchestrator.registry, args.source)
        query = validate_query(args.target).normalised
    except SourceInvalid as exc:
        _print_issues(args.source, [i.to_dict() for i in exc.issues])
        return 1
    except QueryValidationError as exc:
        print(f"target: {exc}", file=sys.stderr)
        return 1
    # Naming the target is the consent, as in `estorides run`.
    trial = asyncio.run(try_source(orchestrator, source, query, grant_for_seed(query, True)))
    if args.raw:
        print(trial.output)
    for record in trial.records:
        print(yaml.safe_dump(record, allow_unicode=True, sort_keys=False, default_flow_style=True, width=200).strip()
              if isinstance(record, (dict, list)) else record)
    print(f"\n{trial.record_count} records, {len(trial.entities)} entities, {trial.seconds} s")
    for entity in trial.entities:
        print(f"  {entity['type']:<14} {entity['value']}")
    for link in trial.links:
        print(f"  {link['from']} {link['relation']} {link['to']}")
    if trial.error:
        print(f"{trial.error}: {trial.message}", file=sys.stderr)
    elif not trial.record_count:
        print("Nothing was read. Use --raw to see what the source answered.", file=sys.stderr)
    return 0 if trial.ok else 1


def add_parsers(sub: Any) -> None:
    """Attach the ``source`` command tree to the main parser."""
    actions = sub.add_parser("source", help="write, check and try your own sources").add_subparsers(
        dest="source_action", required=True)
    listing = actions.add_parser("list", help="show the sources")
    listing.add_argument("--mine", action="store_true", help="only yours and the ones you changed")
    listing.set_defaults(func=cmd_list)
    validate = actions.add_parser("validate", help="explain what is wrong in a YAML")
    validate.add_argument("files", nargs="*", help="files to check; without them, the whole catalog")
    validate.set_defaults(func=cmd_validate)
    new = actions.add_parser("new", help="write a commented YAML to fill in")
    new.add_argument("name", help="lowercase letters, numbers and _")
    new.add_argument("--tool", required=True, help="program it runs, see `estorides tool list`")
    new.set_defaults(func=cmd_new)
    test = actions.add_parser("test", help="run one source against a target you may contact")
    test.add_argument("source", help="name, or path of a YAML")
    test.add_argument("target")
    test.add_argument("--raw", action="store_true", help="also print the answer as it came")
    test.set_defaults(func=cmd_test)
