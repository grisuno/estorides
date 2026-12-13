"""
estorides_core.tool_trust
=========================
Adding a program of this machine to the catalog: ``estorides tool trust``.

A local act on purpose. No web route reaches this module, so holding the web
token never means running arbitrary programs. See ``spec/tool_catalog.md``.
"""
from __future__ import annotations

import os
import re
import shutil
import stat
from pathlib import Path

from .config import CONTACT_ACTIVE, USER_TOOLS_DIR
from .tool_catalog import BINARY_RE, ToolSpec, find_tool, is_general_purpose
from .user_catalog import YamlFolder

__all__ = ["TrustRefused", "trust"]


class TrustRefused(ValueError):
    """The program cannot be a tool; the message says why."""


def _modifiable_by_others(path: Path) -> Path | None:
    """First of the file and its folders that another account could replace."""
    for item in (path, *path.parents):
        info = item.stat()
        sticky_dir = stat.S_ISDIR(info.st_mode) and info.st_mode & stat.S_ISVTX
        if info.st_uid not in (0, os.geteuid()) or (
            info.st_mode & (stat.S_IWGRP | stat.S_IWOTH) and not sticky_dir
        ):
            return item
    return None


def trust(
    binary: str,
    *,
    description: str = "",
    min_contact: str = CONTACT_ACTIVE,
) -> ToolSpec:
    """Allow sources to run `binary`. Raises :class:`TrustRefused`."""
    if not BINARY_RE.fullmatch(binary):
        raise TrustRefused("give the program name without a path, for example: subfinder")
    if find_tool(binary) is not None:
        raise TrustRefused(f"{binary} is already in the catalog")
    found = shutil.which(binary)
    if found is None:
        raise TrustRefused(f"{binary} is not installed, or is not in PATH")
    real = Path(found).resolve()
    if is_general_purpose(binary) or is_general_purpose(real.name):
        raise TrustRefused(f"{binary} can run any command or change any file")
    weak = _modifiable_by_others(real)
    if weak is not None:
        raise TrustRefused(f"other users of this machine could change {weak}")
    data = {
        "name": re.sub(r"[^a-z0-9]+", "_", binary.lower()).strip("_"),
        "binary": binary, "description": description, "min_contact": min_contact,
        "web_authorable": True,
    }
    try:
        spec = ToolSpec.model_validate(data)
    except ValueError as exc:
        raise TrustRefused(f"not valid: {exc}") from exc
    YamlFolder(USER_TOOLS_DIR).put(spec.name, data)
    return spec
