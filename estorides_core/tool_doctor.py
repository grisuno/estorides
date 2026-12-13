"""
estorides_core.tool_doctor
==========================
Which local programs are ready, which can be installed, and which sources
depend on each. See ``spec/kali_pack.md``.
"""
from __future__ import annotations

import ipaddress
import re
from collections.abc import Callable, Iterable
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, dataclass, field, replace
from typing import Any

from .tool_catalog import ToolSpec, tools
from .tool_install import recipe_available, tool_available
from .tool_runner import run_tool

__all__ = ["ToolStatus", "doctor", "tool_help"]

_CHECK_TIMEOUT_S = 10
_CHECK_WORKERS = 8
_HELP_ARGS = ("--help", "-h")
# Not glued to more digits or a clock time, so a log date is no version.
_VERSION_RE = re.compile(r"(?<![\w.:-])v?(\d+(?:\.\d+)+\w*)")
_COLOUR_RE = re.compile(r"\x1b\[[0-9;]*m")
_OPTION_RE = re.compile(r"(?<![\w-])--?[A-Za-z][\w-]*")
# `-T4`, `-v2c`: a one-letter option with its value glued on.
_GLUED_VALUE_RE = re.compile(r"(-[A-Za-z])\d\w*")


@dataclass(frozen=True)
class ToolStatus:
    """State of one program on this machine."""

    name: str
    available: bool
    recipe: bool
    installable: bool
    sources: list[str] = field(default_factory=list)
    version: str | None = None
    unknown_options: dict[str, list[str]] = field(default_factory=dict)


def _output(binary: str, args: list[str], run: Callable[..., Any]) -> str:
    result = run(binary, args, timeout=_CHECK_TIMEOUT_S)
    return _COLOUR_RE.sub("", f"{result.stdout}\n{result.stderr}")


def _version(text: str) -> str | None:
    """The first version number that is not an example address in the help."""
    for found in _VERSION_RE.findall(text):
        try:
            if not ipaddress.ip_address(found).is_global:
                continue
        except ValueError:
            pass
        return str(found)
    return None


def _subcommand(args: list[str]) -> tuple[str, ...]:
    """`("dir",)` for tools such as gobuster, whose help depends on it."""
    return tuple(args[:1]) if args and args[0].isalpha() else ()


def tool_help(binary: str, *, _run: Callable[..., Any] = run_tool) -> str:
    """The program's own help; some answer to `--help`, some only to `-h`."""
    return max((_output(binary, [flag], _run).strip() for flag in _HELP_ARGS), key=len)


def _unknown_options(args: Iterable[str], known: set[str]) -> list[str]:
    found = []
    for arg in args:
        option = _OPTION_RE.match(arg)
        if option is None or option.group() in known:
            continue
        glued = _GLUED_VALUE_RE.fullmatch(option.group())
        if glued is None or glued.group(1) not in known:
            found.append(option.group())
    return found


def _check(
    status: ToolStatus, spec: ToolSpec, args: dict[str, list[str]], run: Callable[..., Any],
) -> ToolStatus:
    """Ask the program its version and compare its help with what sources use."""
    known = {
        command: {o for flag in _HELP_ARGS
                  for o in _OPTION_RE.findall(_output(spec.binary, [*command, flag], run))}
        for command in {_subcommand(used) for used in args.values()}
    }
    unknown = {name: _unknown_options(used, known[_subcommand(used)]) for name, used in args.items()
               if known[_subcommand(used)]}
    return replace(status, version=_version(_output(spec.binary, spec.version_args, run)),
                   unknown_options={name: options for name, options in unknown.items() if options})


def doctor(
    sources: Iterable[dict[str, Any]], *, check: bool = False, _run: Callable[..., Any] = run_tool,
) -> dict[str, Any]:
    """Report on every program of the catalog or used by a source."""
    used: dict[str, dict[str, list[str]]] = {}
    for source in sources:
        binary = source["tool"].get("binary")
        if binary:
            used.setdefault(binary, {})[source["name"]] = list(source["tool"]["args"])
    specs = tools()
    report = []
    for binary in sorted({*used, *specs}):
        available = tool_available(binary)
        recipe = binary in specs and recipe_available(specs[binary].name)
        report.append(ToolStatus(
            name=binary, available=available, recipe=recipe, installable=recipe and not available,
            sources=sorted(used.get(binary, {}))))
    if check:
        with ThreadPoolExecutor(_CHECK_WORKERS) as pool:
            report = list(pool.map(
                lambda s: _check(s, specs[s.name], used.get(s.name, {}), _run)
                if s.available and s.name in specs else s, report))
    available_count = sum(s.available for s in report)
    return {
        "tools": [asdict(s) for s in report],
        "summary": {
            "total": len(report),
            "available": available_count,
            "missing": len(report) - available_count,
            "installable": sum(s.installable for s in report),
        },
    }
