"""
estorides_cli_catalog
=====================
``estorides tool`` and ``estorides profile``: the YAML catalogs from the terminal.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from dataclasses import asdict
from pathlib import Path
from typing import Any

from estorides_core.config import CONTACT_LEVELS, SOURCES_DIR, USER_SOURCES_DIR
from estorides_core.contact_gate import grant_for_seed
from estorides_core.orchestrator import Orchestrator
from estorides_core.pivot_engine import PivotEngine, PivotEvent
from estorides_core.profiles import ProfileUnusable, choose, engine_options, load_profiles
from estorides_core.source_loader import SourceRegistry
from estorides_core.tool_catalog import tools
from estorides_core.tool_doctor import doctor
from estorides_core.tool_install import install_tool
from estorides_core.tool_trust import TrustRefused, trust


def cmd_tool_list(_args: argparse.Namespace) -> int:
    for binary, spec in sorted(tools().items()):
        print(f"{binary:18} {spec.min_contact:8} {spec.description}")
    return 0


def cmd_tool_trust(args: argparse.Namespace) -> int:
    try:
        spec = trust(args.binary, description=args.description, min_contact=args.contact)
    except TrustRefused as exc:
        print(f"refused: {exc}", file=sys.stderr)
        return 1
    print(f"{spec.binary} can now be used in sources (contact: {spec.min_contact} or above)")
    return 0


def _registry() -> SourceRegistry:
    registry = SourceRegistry(SOURCES_DIR, USER_SOURCES_DIR)
    registry.load()
    return registry


def cmd_tool_doctor(args: argparse.Namespace) -> int:
    report = doctor(_registry().catalog(), check=args.check)
    for tool in report["tools"]:
        if not tool["sources"] and not args.all:
            continue
        state = "ok" if tool["available"] else "missing"
        print(f"{tool['name']:18} {state:8} {tool['version'] or '':14} {', '.join(tool['sources'])}")
        for source, options in tool["unknown_options"].items():
            print(f"  {source}: the help of {tool['name']} does not mention {', '.join(options)}")
    summary = report["summary"]
    print(f"{summary['available']} of {summary['total']} installed; "
          "`estorides tool install <name>` adds a missing one")
    return 0


def cmd_tool_install(args: argparse.Namespace) -> int:
    result = install_tool(args.binary)
    print(result.error or f"{args.binary}: installed", file=sys.stdout if result.success else sys.stderr)
    return 0 if result.success else 1


class _PrintSink:
    """Shows a run on stderr and keeps every event for the JSON."""

    def __init__(self) -> None:
        self.events: list[dict[str, Any]] = []

    def emit(self, event: PivotEvent) -> None:
        self.events.append({"type": event.type, **event.data})
        target = event.data.get("target", {}).get("value", "")
        if event.type == "source_tick":
            mark = "OK" if event.data["ok"] else "--"
            print(f"  [{mark}] {event.data['source']:<28} {target}  "
                  f"{event.data['status']} ({event.data['elapsed_ms'] / 1000:.1f}s)", file=sys.stderr)
        elif event.type == "target_start":
            print(f"{target}:", file=sys.stderr)


async def run_profile(args: argparse.Namespace, query_type: str, proxy: str | None) -> int:
    """`estorides run --profile`: naming the target is the consent for it."""
    orchestrator = Orchestrator()
    try:
        profile = choose(args.profile, query_type, orchestrator.registry)
    except ProfileUnusable as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(f"{profile.name}: {profile.description} (contact: {profile.contact})", file=sys.stderr)
    sink = _PrintSink()
    engine = PivotEngine(orchestrator, sink, grant=grant_for_seed(args.query, True),
                         passive_only=args.passive_only, proxy=proxy, **engine_options(profile))
    result = await engine.run(query_type, args.query)
    entities = [e["entity"] for e in sink.events if e["type"] == "entity"]
    for entity in entities[:50]:
        print(f"  {entity['type']:<14} {entity['value']}")
    print(f"{len(entities)} entities from {result.steps_done} target(s)"
          + (f"; stopped at {result.stop_reason}" if result.stop_reason else ""))
    out = Path(args.out_json or f"estorides_{profile.name}_{int(time.time())}.json")
    out.write_text(json.dumps(
        {"query": args.query, "profile": profile.model_dump(), "result": asdict(result), "events": sink.events},
        indent=2, ensure_ascii=False, default=str), encoding="utf-8")
    print(f"Full JSON: {out}")
    return 0 if result.error is None else 1


def cmd_profile_list(_args: argparse.Namespace) -> int:
    found = load_profiles(_registry())
    for profile in found.profiles.values():
        print(f"{profile.name:18} {profile.contact:8} {', '.join(profile.applies_to):24} {profile.description}")
    for problem in found.problems:
        for issue in problem["issues"]:
            print(f"{problem['file']}: {issue['field']} {issue['problem']}. {issue['fix']}", file=sys.stderr)
    return 1 if found.problems else 0


def add_parsers(sub: Any) -> None:
    """Attach the ``tool`` command tree to the main parser."""
    profile = sub.add_parser("profile", help="ready-made investigations").add_subparsers(
        dest="profile_action", required=True)
    profile.add_parser("list", help="show them, and what is wrong in any file").set_defaults(func=cmd_profile_list)
    tool = sub.add_parser("tool", help="manage the local programs sources may use")
    actions = tool.add_subparsers(dest="tool_action", required=True)
    actions.add_parser("list", help="list the allowed programs").set_defaults(func=cmd_tool_list)
    check = actions.add_parser("doctor", help="what is installed and which sources need it")
    check.add_argument("--check", action="store_true", help="run each program to read its version and options")
    check.add_argument("--all", action="store_true", help="also the programs no source uses")
    check.set_defaults(func=cmd_tool_doctor)
    install = actions.add_parser("install", help="install a program of the catalog")
    install.add_argument("binary")
    install.set_defaults(func=cmd_tool_install)
    new = actions.add_parser("trust", help="allow a program installed on this machine")
    new.add_argument("binary", help="program name, for example subfinder")
    new.add_argument("--contact", choices=sorted(CONTACT_LEVELS), default="active",
                     help="none: never touches the target; broker: a third party does; "
                          "active: it connects to it (default)")
    new.add_argument("--description", default="", help="what it does, in a few words")
    new.set_defaults(func=cmd_tool_trust)
