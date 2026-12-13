"""
estorides_core.user_catalog
===========================
Reading and writing the operator's own YAML folders.

The shipped catalog is read-only; what a person creates or changes lives in
``~/.config/estorides`` and wins over it. See ``spec/user_catalog.md``.
"""
from __future__ import annotations

import logging
import os
import re
import shutil
import tempfile
from pathlib import Path
from typing import Any

import yaml

from .source_schema import SourceInvalid, SourceIssue

log = logging.getLogger("estorides.user_catalog")

__all__ = ["YamlFolder", "parse_yaml_documents", "read_yaml_documents", "yaml_paths"]

_SAFE_NAME_RE = re.compile(r"[a-z0-9][a-z0-9_]{0,63}")


def yaml_paths(folder: Path) -> list[Path]:
    """Every YAML below `folder`, in a stable order."""
    return sorted(p for ext in ("*.yaml", "*.yml") for p in folder.rglob(ext))


def parse_yaml_documents(text: str) -> list[Any]:
    """Every document, with lists flattened; SourceInvalid when it is not YAML."""
    try:
        docs = list(yaml.safe_load_all(text))
    except yaml.YAMLError as exc:
        mark = getattr(exc, "problem_mark", None)
        where = f" near line {mark.line + 1}" if mark else ""
        raise SourceInvalid([SourceIssue(
            "(file)", f"is not valid YAML{where}", "Check indentation, quotes and colons.")]) from exc
    except (ValueError, RecursionError) as exc:
        raise SourceInvalid([SourceIssue(
            "(file)", "has a value that cannot be read", "Put long numbers in quotes.")]) from exc
    return [item for doc in docs if doc is not None for item in (doc if isinstance(doc, list) else [doc])]


def read_yaml_documents(path: Path) -> list[Any]:
    """`parse_yaml_documents` over a file."""
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        raise SourceInvalid([SourceIssue(
            "(file)", "cannot be read", "Save it as UTF-8 text and check its permissions.")]) from exc
    return parse_yaml_documents(text)


def _write(path: Path, docs: list[Any]) -> None:
    """Replace `path` atomically, keeping the old content next to it."""
    if path.exists():
        shutil.copyfile(path, f"{path}.bak")
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".", suffix=".tmp")  # 0600
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            yaml.safe_dump_all(docs, fh, allow_unicode=True, sort_keys=False)
        os.replace(tmp, path)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise


class YamlFolder:
    """Named entries kept as YAML, one file each; hand-made layouts are respected."""

    def __init__(self, path: Path) -> None:
        self.path = path

    def put(self, name: str, data: dict[str, Any]) -> Path:
        """Write `data` as ``<name>.yaml``, wherever the entry was before."""
        if not _SAFE_NAME_RE.fullmatch(name):
            raise ValueError(f"unsafe name: {name!r}")
        self.path.mkdir(parents=True, exist_ok=True, mode=0o700)
        target = self.path / f"{name}.yaml"
        self._drop(name, keep=target)
        others = [d for d in read_yaml_documents(target) if not _is(d, name)] if target.exists() else []
        _write(target, [data, *others])
        log.info("wrote %s", target)
        return target

    def remove(self, name: str) -> bool:
        """Remove the entry; other entries of the same file survive."""
        return self._drop(name)

    def _drop(self, name: str, keep: Path | None = None) -> bool:
        found = False
        for path in yaml_paths(self.path):
            if path == keep:
                continue
            try:
                docs = read_yaml_documents(path)
            except SourceInvalid:
                continue
            rest = [d for d in docs if not _is(d, name)]
            if len(rest) == len(docs):
                continue
            found = True
            _write(path, rest)
            if not rest:
                path.unlink()
        return found


def _is(doc: object, name: str) -> bool:
    return isinstance(doc, dict) and doc.get("name") == name
