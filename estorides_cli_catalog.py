"""
estorides_cli_catalog
=====================
``estorides tool ...``: the catalog of local programs from the terminal.
"""
from __future__ import annotations

import argparse
import sys
from typing import Any

from estorides_core.config import CONTACT_LEVELS, SOURCES_DIR, USER_SOURCES_DIR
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


def cmd_tool_doctor(args: argparse.Namespace) -> int:
    registry = SourceRegistry(SOURCES_DIR, USER_SOURCES_DIR)
    registry.load()
    report = doctor(registry.catalog(), check=args.check)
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


def add_parsers(sub: Any) -> None:
    """Attach the ``tool`` command tree to the main parser."""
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
