"""
estorides_core.tool_catalog
===========================
Which local programs a source may run, how exposing each one is, and which
options are off limits. One YAML per tool, see ``spec/tool_catalog.md``.

Shipped tools live in ``tool_recipes/``; the operator's in
``~/.config/estorides/tools/``, written by ``estorides tool trust``. Broken
files are skipped, and an operator file never loosens a shipped tool.
"""
from __future__ import annotations

import logging
import re
from collections.abc import Iterable
from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

from .config import (
    CONTACT_ACTIVE,
    CONTACT_LEVELS,
    TOOL_ALLOWLIST_OVERRIDE,
    TOOL_RECIPES_DIR,
    USER_TOOLS_DIR,
    contact_level,
)

log = logging.getLogger("estorides.tool_catalog")

__all__ = ["BINARY_RE", "ToolSpec", "find_tool", "is_general_purpose", "read_tools", "tools"]

BINARY_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9._+-]{0,63}")

# Programs that run other programs, or read and write any file. Allowing one
# would turn "may use this tool" into "may do anything".
_GENERAL_PURPOSE: frozenset[str] = frozenset("""
    sh ash bash dash zsh fish ksh mksh csh tcsh busybox toybox rbash pwsh
    python pypy perl ruby irb node nodejs deno bun php lua luajit tclsh wish expect java
    awk gawk mawk nawk sed ed ex vi vim nvim view emacs nano less more man
    env xargs find parallel nohup nice timeout time watch script screen tmux stdbuf setsid
    sudo su doas pkexec run0 systemd-run systemctl chroot unshare nsenter capsh setpriv
    docker podman runc lxc ssh scp sftp rsync telnet
    cp mv rm ln dd tee cat install chmod chown tar zip unzip cpio split
    make cmake gcc cc g++ clang ld go cargo rustc gdb strace ltrace git
    pip pipx apt apt-get dpkg npm npx yarn gem snap flatpak crontab at
""".split())
_VERSION_SUFFIX_RE = re.compile(r"[\d.-]+$")

_URL_RE = re.compile(r"https?://[^\s,]*", re.IGNORECASE)
_SCHEME_RE = re.compile(r"[A-Za-z][A-Za-z0-9+.-]*://")
_PARENT_RE = re.compile(r"\.\.(?:/|$)")
# A slash starts an absolute path unless it follows something that can be
# part of a relative one (`text/html`, `{query}/24`). Glued to a short
# option (`-o/etc/x`) it also does.
_ABSOLUTE_RE = re.compile(r"(?:(?<![\w.}*%-])|^-\w+(?=/))(/.*)")
_OUTDIR = "{outdir}/"
_READABLE = "/usr/share/"


def all_args(tool: dict[str, Any]) -> list[str]:
    """Every argument a source may pass to its program, in any call."""
    return [arg for key in ("args", "report_args") for arg in tool.get(key) or [] if isinstance(arg, str)]


def is_general_purpose(name: str) -> bool:
    """True for shells, interpreters, elevators and file tools, any version."""
    lowered = name.lower()
    return lowered in _GENERAL_PURPOSE or _VERSION_SUFFIX_RE.sub("", lowered) in _GENERAL_PURPOSE


def _uses(arg: str, option: str) -> bool:
    """Could a command-line parser read `arg` as `option`? Errs towards yes."""
    if not arg.startswith("-"):
        return False
    long_form = arg.startswith("--")
    given = arg.split("=", 1)[0].lstrip("-").replace("_", "-")
    wanted = option.lstrip("-").replace("_", "-")
    if not given:
        return False
    if len(wanted) == 1:
        return given == wanted if long_form else wanted in given
    abbreviated = wanted.startswith(given) and (long_form or len(given) > 1)
    return abbreviated or (not long_form and given.startswith(wanted))


def _reaches_outside(arg: str) -> bool:
    """True when an argument names a file outside the private folder."""
    text = _URL_RE.sub("", arg.replace(_OUTDIR, ""))
    if "~" in text or _SCHEME_RE.search(text) or _PARENT_RE.search(text):
        return True
    return any(not m.group(1).startswith(_READABLE) for m in _ABSOLUTE_RE.finditer(text))


class ToolSpec(BaseModel):
    """Limits of one program. Installation fields belong to `tool_install`."""

    model_config = ConfigDict(frozen=True, strict=True, extra="ignore")

    name: str = Field(pattern=r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")
    binary: str = Field(default="", pattern=rf"^{BINARY_RE.pattern}$")
    description: str = Field(default="", max_length=500)
    min_contact: str = CONTACT_ACTIVE
    active_args: list[str] = Field(default_factory=list)
    forbidden_args: list[str] = Field(default_factory=list)
    web_authorable: bool = False
    version_args: list[str] = Field(default_factory=lambda: ["--version"])

    @model_validator(mode="before")
    @classmethod
    def _binary_is_the_name(cls, data: Any) -> Any:
        return {"binary": data.get("name"), **data} if isinstance(data, dict) else data

    @model_validator(mode="after")
    def _is_acceptable(self) -> ToolSpec:
        if self.min_contact not in CONTACT_LEVELS:
            raise ValueError(f"unknown min_contact: {self.min_contact!r}")
        if is_general_purpose(self.binary):
            raise ValueError(f"{self.binary} can run anything, so it cannot be a tool")
        return self

    def contact_floor(self, args: Iterable[str]) -> str:
        """The least exposing class that tells the truth for these arguments."""
        if any(_uses(a, o) for a in args for o in self.active_args):
            return CONTACT_ACTIVE
        return self.min_contact

    def refused_arg(self, args: Iterable[str]) -> str | None:
        """Why this argument template is refused, or None when it is fine."""
        for arg in args:
            if arg.startswith("-") and "{query}" in arg.split("=", 1)[0]:
                return f"{arg!r} lets the target write an option; pass the target as its own argument"
            for option in self.forbidden_args:
                if _uses(arg, option):
                    return f"{arg!r} is not allowed for {self.binary} ({option} is off limits)"
            if _reaches_outside(arg):
                return f"{arg!r} points outside the private folder; write files under {_OUTDIR}"
        return None


def read_tools(folder: Path) -> dict[str, ToolSpec]:
    """Every valid tool file of a folder, by binary. Broken ones are logged."""
    found: dict[str, ToolSpec] = {}
    for path in sorted(folder.glob("*.yaml")):
        try:
            spec = ToolSpec.model_validate(yaml.safe_load(path.read_text(encoding="utf-8")))
        except ValidationError as exc:
            log.warning("tool file %s: %s", path.name, exc.errors(include_input=False)[0]["msg"])
        except (OSError, ValueError, RecursionError, yaml.YAMLError) as exc:
            log.warning("tool file %s cannot be read: %s", path.name, type(exc).__name__)
        else:
            found[spec.binary] = spec
    return found


def _state(folder: Path) -> tuple[tuple[str, int], ...]:
    out = []
    for path in sorted(folder.glob("*.yaml")):
        try:
            out.append((path.name, path.stat().st_mtime_ns))
        except OSError:  # removed meanwhile
            continue
    return tuple(out)


@lru_cache(maxsize=4)
def _tools(shipped: Path, user: Path, only: frozenset[str], _state: object) -> dict[str, ToolSpec]:
    found = {**read_tools(user), **read_tools(shipped)}
    if only:
        found = {b: found[b] if b in found else ToolSpec(name=b, binary=b)
                 for b in only if BINARY_RE.fullmatch(b) and not is_general_purpose(b)}
    return found


def tools() -> dict[str, ToolSpec]:
    """Every allowed program by binary name; files are re-read when they change."""
    return dict(_tools(TOOL_RECIPES_DIR, USER_TOOLS_DIR, TOOL_ALLOWLIST_OVERRIDE,
                       (_state(TOOL_RECIPES_DIR), _state(USER_TOOLS_DIR))))


def find_tool(binary: str) -> ToolSpec | None:
    """The limits of a program, or None when it is not allowed."""
    return tools().get(binary)


def below_floor(contact: str, floor: str) -> bool:
    """True when a source claims to be less exposing than its tool is."""
    return contact_level(contact) < contact_level(floor)
