"""
estorides_cli_catalog
=====================
``estorides tool ...``: the catalog of local programs from the terminal.
"""
from __future__ import annotations

import argparse
import sys
from typing import Any

from estorides_core.config import CONTACT_LEVELS
from estorides_core.tool_catalog import tools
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


def add_parsers(sub: Any) -> None:
    """Attach the ``tool`` command tree to the main parser."""
    tool = sub.add_parser("tool", help="manage the local programs sources may use")
    actions = tool.add_subparsers(dest="tool_action", required=True)
    actions.add_parser("list", help="list the allowed programs").set_defaults(func=cmd_tool_list)
    new = actions.add_parser("trust", help="allow a program installed on this machine")
    new.add_argument("binary", help="program name, for example subfinder")
    new.add_argument("--contact", choices=sorted(CONTACT_LEVELS), default="active",
                     help="none: never touches the target; broker: a third party does; "
                          "active: it connects to it (default)")
    new.add_argument("--description", default="", help="what it does, in a few words")
    new.set_defaults(func=cmd_tool_trust)
