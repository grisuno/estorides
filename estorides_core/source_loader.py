"""
estorides_core.source_loader
============================
Loads all YAML sources, normalises the schema, and provides a registry
the rest of the engine can iterate over.
"""
from __future__ import annotations

import logging
import re
from collections import Counter
from collections.abc import Iterable
from pathlib import Path
from typing import Any

import yaml

from .config import DEFAULT_CONTACT, contact_level
from .source_schema import (
    SourceInvalid,
    SourceIssue,
    check_source,
    compact_source,
    repair_source,
)

log = logging.getLogger("estorides.sources")


class Source(dict[str, Any]):
    """A source is a YAML-defined OSINT data provider.

    Stored as a dict for JSON-serialisation convenience, but exposes
    attribute access for ergonomic call sites."""

    def __init__(self, data: dict[str, Any]) -> None:
        super().__init__(data)

    def __getattr__(self, key: str) -> Any:
        try:
            return self[key]
        except KeyError as exc:  # pragma: no cover - dunder edge
            raise AttributeError(key) from exc


def read_yaml_documents(path: Path) -> list[Any]:
    """Every document of a file, with lists flattened; SourceInvalid if unreadable."""
    try:
        docs = list(yaml.safe_load_all(path.read_text(encoding="utf-8")))
    except yaml.YAMLError as exc:
        mark = getattr(exc, "problem_mark", None)
        where = f" near line {mark.line + 1}" if mark else ""
        raise SourceInvalid([SourceIssue(
            "(file)", f"is not valid YAML{where}", "Check indentation, quotes and colons.")]) from exc
    except (OSError, ValueError, RecursionError) as exc:
        raise SourceInvalid([SourceIssue(
            "(file)", "cannot be read", "Save it as UTF-8 text and check its permissions.")]) from exc
    return [item for doc in docs if doc is not None for item in (doc if isinstance(doc, list) else [doc])]


def dump_yaml(source: dict[str, Any]) -> str:
    """Serialise a normalised source the way a person would write it."""
    return yaml.safe_dump(compact_source(source), allow_unicode=True, sort_keys=False)


class SourceRegistry:
    """Loads YAML sources from the sources/ directory and exposes them by name."""

    def __init__(self, sources_dir: Path) -> None:
        self.sources_dir: Path = sources_dir
        self.problems: list[dict[str, Any]] = []
        self._by_name: dict[str, Source] = {}
        self._disabled: dict[str, Source] = {}

    # ---------------------------------------------------------------- load --
    def load(self) -> None:
        self.problems = []
        self._by_name.clear()
        self._disabled.clear()
        if not self.sources_dir.exists():
            log.error("sources dir missing: %s", self.sources_dir)
            return
        for path in sorted(p for ext in ("*.yaml", "*.yml") for p in self.sources_dir.rglob(ext)):
            self._load_file(path)
        log.info("loaded %d sources, %d with problems", len(self._by_name), len(self.problems))

    def _report(self, path: Path, name: str, loaded: bool, issues: Iterable[SourceIssue]) -> None:
        file = path.relative_to(self.sources_dir).as_posix()
        found = [i.to_dict() for i in issues]
        self.problems.append({"file": file, "name": name, "loaded": loaded, "issues": found})
        log.warning("source file %s: %s", file, "; ".join(f"{i['field']} {i['problem']}" for i in found))

    def _load_file(self, path: Path) -> None:
        try:
            docs = read_yaml_documents(path)
        except SourceInvalid as exc:
            self._report(path, "", False, exc.issues)
            return
        for raw in docs:
            check = repair_source(raw)
            declared = raw.get("name") if isinstance(raw, dict) else None
            name = declared[:64] if isinstance(declared, str) else ""
            if check.issues:
                self._report(path, name, check.source is not None, check.issues)
            if check.source is not None:
                self._register(Source(check.source), path)

    def _register(self, source: Source, path: Path) -> None:
        name = source["name"]
        if not source["enabled"]:
            self._disabled[name] = source
            return
        if name in self._by_name:
            self._report(path, name, True, [SourceIssue(
                "name", "is already used by another file, which this one replaces", "Rename one of them.")])
        self._by_name[name] = source

    # --------------------------------------------------------------- access --
    def get(self, name: str) -> Source | None:
        return self._by_name.get(name)

    def all(self) -> list[Source]:
        return list(self._by_name.values())

    def catalog(self) -> list[Source]:
        """Every usable source, disabled ones included, sorted by name."""
        merged = {**self._disabled, **self._by_name}
        return [merged[n] for n in sorted(merged)]

    def by_category(self, category: str) -> list[Source]:
        return sorted((s for s in self.all() if s["category"] == category), key=lambda s: s["name"])

    def categories(self) -> list[str]:
        return sorted({s["category"] for s in self.all()})

    def names(self) -> list[str]:
        return sorted(self._by_name.keys())

    def filter(
        self,
        *,
        requires_key: bool | None = None,
        max_contact: str | None = None,
    ) -> list[Source]:
        """Return sources matching the given predicates.

        `max_contact` keeps only sources whose contact class is at or below
        the given ceiling (e.g. "none" for a passive-only run, "broker" to
        also allow third-party probes). Sources with an unknown contact
        class are treated as the most exposing and thus excluded by any
        ceiling below `active`."""
        items: Iterable[Source] = list(self._by_name.values())
        if requires_key is not None:
            items = [s for s in items if bool(s["requires_key"]) == requires_key]
        if max_contact is not None:
            ceiling = contact_level(max_contact)
            items = [s for s in items if contact_level(s.get("contact", DEFAULT_CONTACT)) <= ceiling]
        return list(items)

    # -------------------------------------------------------------- save / del --
    def _category_dir_name(self, category: str) -> str:
        """Derive a filesystem-safe directory name from a category label.

        E.g. ``"06. Breach Intelligence"`` → ``"06_breach_intelligence"``.
        """
        parts = category.split(".", 1)
        if len(parts) > 1:
            prefix_parts = parts[0].strip().split()
            prefix = prefix_parts[0].strip().zfill(2) if prefix_parts else "00"
            suffix = parts[1].strip().lower()
        else:
            prefix = "00"
            suffix = parts[0].strip().lower()
        suffix = re.sub(r'[^a-z0-9]+', '_', suffix).strip('_')
        return f"{prefix}_{suffix}"

    def _source_path(self, name: str, category: str) -> Path:
        """Derive the filesystem path for a source based on its name and category."""
        category_dir = self.sources_dir / self._category_dir_name(category)
        safe_name = re.sub(r'[^a-z0-9_]', '_', name.lower().replace('-', '_'))
        return category_dir / f"{safe_name}.yaml"

    def _find_source_file(self, name: str) -> Path | None:
        """Locate a source file on disk by name, scanning all category dirs."""
        for f in self.sources_dir.rglob("*.y*ml"):
            try:
                with f.open("r", encoding="utf-8") as fh:
                    docs = list(yaml.safe_load_all(fh))
            except (yaml.YAMLError, OSError, UnicodeDecodeError):
                continue
            for doc in docs:
                if isinstance(doc, dict) and doc.get("name") == name:
                    return f.resolve()
        return None

    def write_source_file(self, data: dict[str, Any]) -> Path:
        """Write a source dict to the correct YAML file, overwriting if exists.

        Raises :class:`SourceInvalid` (a ValueError) with one issue per
        problem. The caller reloads the registry. Returns the path written.
        """
        source, issues = check_source(data)
        if source is None:
            raise SourceInvalid(issues)
        path = self._source_path(source["name"], source["category"])
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(dump_yaml(source), encoding="utf-8")
        log.info("wrote source %s → %s", source["name"], path)
        return path

    def delete_source_file(self, name: str) -> None:
        """Delete a source file by name. Raises KeyError if not found on disk."""
        path = self._find_source_file(name)
        if path is None:
            raise KeyError(f"no source file found for: {name}")
        path.unlink()
        log.info("deleted source file %s", path)

    # ----------------------------------------------------------------- fmt --
    def summary(self) -> dict[str, Any]:
        """Compact summary used by /api/status."""
        return {
            "total": len(self._by_name),
            "problems": len(self.problems),
            "categories": [
                {"name": cat, "count": count}
                for cat, count in sorted(Counter(s["category"] for s in self.all()).items())
            ],
            "sources": [
                {
                    "name": s["name"],
                    "category": s["category"],
                    "kind": s.get("kind", "http_api"),
                    "requires_key": s["requires_key"],
                    "contact": s.get("contact", DEFAULT_CONTACT),
                    "logs_queries": bool(s.get("logs_queries", False)),
                    "description": s["description"],
                }
                for s in sorted(self._by_name.values(), key=lambda x: x["name"])
            ],
        }
