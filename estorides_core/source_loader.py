"""
estorides_core.source_loader
============================
Loads all YAML sources, normalises the schema, and provides a registry
the rest of the engine can iterate over.
"""
from __future__ import annotations

import logging
import threading
from collections import Counter
from collections.abc import Iterable
from pathlib import Path
from typing import Any, NamedTuple
from urllib.parse import urlsplit

import yaml

from .config import (
    CONTACT_ACTIVE,
    SOURCE_KEY_ENV_PREFIX,
    SOURCE_KEY_ENVS,
    TEMPLATE_ENVS,
    contact_level,
)
from .reliability_scoring import declare_source
from .source_schema import (
    SourceCheck,
    SourceInvalid,
    SourceIssue,
    check_source,
    compact_source,
    repair_source,
)
from .tool_catalog import all_args, below_floor, find_tool, is_general_purpose
from .user_catalog import YamlFolder, read_yaml_documents, yaml_paths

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


def dump_yaml(source: dict[str, Any]) -> str:
    """Serialise a normalised source the way a person would write it."""
    return yaml.safe_dump(compact_source(source), allow_unicode=True, sort_keys=False)


class _Layer(NamedTuple):
    sources: dict[str, Source]
    problems: list[dict[str, Any]]


def _secrets_used(source: dict[str, Any]) -> set[str]:
    """Shared environment variables whose value this source would send out."""
    tool = source["tool"]
    text = repr([tool.get(k) for k in ("url", "headers", "params", "body")])
    used = {env for env in TEMPLATE_ENVS if f"{{{env.lower()}}}" in text}
    if source["key_env"] in SOURCE_KEY_ENVS:
        used.add(source["key_env"])
    return used


def _endpoint(source: dict[str, Any]) -> str:
    """Scheme and host a source talks to, exactly as written."""
    parts = urlsplit(source["tool"].get("url", ""))
    return f"{parts.scheme}://{parts.netloc}".lower()


def _secret_issues(source: dict[str, Any], shipped: dict[str, Source]) -> tuple[SourceIssue, ...]:
    """A shared key may only travel where the shipped catalog already sends it."""
    for secret in sorted(_secrets_used(source)):
        homes = sorted({_endpoint(s) for s in shipped.values() if secret in _secrets_used(s)})
        if _endpoint(source) not in homes:
            return (SourceIssue(
                "tool.url", f"would send {secret} to a site it does not belong to",
                f"Use your own key in {SOURCE_KEY_ENV_PREFIX}<NAME>"
                + (f", or keep the site {homes[0]}" if homes else "")),)
    return ()


def _refuse(problem: str, fix: str) -> SourceInvalid:
    return SourceInvalid([SourceIssue("name", problem, fix)])


def _tool_issues(source: dict[str, Any], *, web: bool = False) -> tuple[SourceIssue, ...]:
    """What the tool catalog refuses about a local-program source."""
    binary = source["tool"].get("binary")
    if binary is None:
        return ()
    spec = find_tool(binary)
    if spec is None:
        return (SourceIssue("tool.binary", f"{binary!r} is not a tool of the catalog",
                            "Shells and languages can run anything, so they are never a tool. Choose another program."
                            if is_general_purpose(binary) else f"Run in a terminal: estorides tool trust {binary}"),)
    if web and not spec.web_authorable:
        return (SourceIssue("tool.binary", f"{binary!r} cannot be used in sources made from the web",
                            "Write the YAML by hand in the user folder."),)
    args = all_args(source["tool"])
    refused = spec.refused_arg(args)
    if refused is not None:
        return (SourceIssue("tool.args", refused, "Change or remove that argument."),)
    floor = spec.contact_floor(args)
    if below_floor(source["contact"], floor):
        return (SourceIssue("contact", f"cannot be {source['contact']}: {binary} used this way is {floor}",
                            f"Write contact: {floor}"),)
    return ()


def _apply_policy(
    source: dict[str, Any], shipped: dict[str, Source] | None,
) -> tuple[dict[str, Any] | None, tuple[SourceIssue, ...]]:
    """Policy for files on disk; `shipped` is None for the shipped layer itself."""
    if shipped is not None:
        issues = _secret_issues(source, shipped)
        if issues:
            return None, issues
    issues = _tool_issues(source)
    for issue in issues:
        if issue.field == "contact":
            spec = find_tool(source["tool"]["binary"])
            floor = spec.contact_floor(all_args(source["tool"])) if spec else CONTACT_ACTIVE
            return {**source, "contact": floor}, issues
        if issue.field == "tool.args":
            return None, issues
        # Unknown program: it cannot run until trusted, which needs no reload.
        # A list restricted on purpose does not make shipped files a problem.
        return source, issues if shipped is not None else ()
    return source, ()


class SourceRegistry:
    """The shipped catalog with the operator's own sources on top.

    Without `user_dir` there is a single, writable layer (tests, tools).
    """

    def __init__(self, sources_dir: Path, user_dir: Path | None = None) -> None:
        self.sources_dir: Path = sources_dir
        self.folder = YamlFolder(user_dir or sources_dir)
        self.problems: list[dict[str, Any]] = []
        self._layered = user_dir is not None
        self._shipped: dict[str, Source] = {}
        self._user: dict[str, Source] = {}
        self._by_name: dict[str, Source] = {}
        self._write_lock = threading.RLock()

    # ---------------------------------------------------------------- load --
    def load(self) -> None:
        """Read both layers, then swap them in: a run never sees half a catalog."""
        if not self.sources_dir.exists():
            log.error("sources dir missing: %s", self.sources_dir)
        shipped = self._read_layer(self.sources_dir, "shipped", None)
        user = _Layer({}, [])
        if self._layered:
            user = self._read_layer(self.folder.path, "user", shipped.sources)
        self._shipped, self._user = shipped.sources, user.sources
        self.problems = shipped.problems + user.problems
        for name, source in {**self._shipped, **self._user}.items():
            declare_source(name, source["reliability"], source["source_type"])
        self._by_name = {n: s for n, s in {**self._shipped, **self._user}.items() if s["enabled"]}
        log.info("loaded %d sources, %d with problems", len(self._by_name), len(self.problems))

    def _read_layer(self, base: Path, origin: str, shipped: dict[str, Source] | None) -> _Layer:
        layer = _Layer({}, [])

        def report(path: Path, name: str, loaded: bool, issues: Iterable[SourceIssue]) -> None:
            found = [i.to_dict() for i in issues]
            file = path.relative_to(base).as_posix()
            layer.problems.append(
                {"file": file, "origin": origin, "name": name, "loaded": loaded, "issues": found})
            log.warning("source file %s: %s", file, "; ".join(f"{i['field']} {i['problem']}" for i in found))

        for path in yaml_paths(base):
            try:
                docs = read_yaml_documents(path)
            except SourceInvalid as exc:
                report(path, "", False, exc.issues)
                continue
            for raw in docs:
                source, issues = repair_source(raw)
                if source is not None:
                    source, found = _apply_policy(source, shipped)
                    issues += found
                declared = raw.get("name") if isinstance(raw, dict) else None
                if issues:
                    report(path, str(declared or "")[:64], source is not None, issues)
                if source is None:
                    continue
                old = layer.sources.get(source["name"])
                if old is not None and old["enabled"]:
                    if not source["enabled"]:
                        continue
                    report(path, source["name"], True, [SourceIssue(
                        "name", "is already used by another file, which this one replaces",
                        "Rename one of them.")])
                layer.sources[source["name"]] = Source(source)
        return layer

    # --------------------------------------------------------------- access --
    def get(self, name: str) -> Source | None:
        return self._by_name.get(name)

    def all(self) -> list[Source]:
        return list(self._by_name.values())

    def catalog(self) -> list[Source]:
        """Every usable source, disabled ones included, sorted by name."""
        merged = {**self._shipped, **self._user}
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
            items = [s for s in items if s["requires_key"] == requires_key]
        if max_contact is not None:
            ceiling = contact_level(max_contact)
            items = [s for s in items if contact_level(s["contact"]) <= ceiling]
        return list(items)

    def origin(self, name: str) -> str:
        """`shipped`, `user`, or `modified` (a user copy of a shipped one)."""
        if name in self._user:
            return "modified" if name in self._shipped else "user"
        if name in self._shipped:
            return "shipped"
        raise KeyError(name)

    # --------------------------------------------------------------- write --
    def check(self, data: object, *, web: bool = False) -> SourceCheck:
        """Everything a save would refuse about `data` itself."""
        source, issues = check_source(data)
        if source is not None:
            issues = _tool_issues(source, web=web)
            if self._layered:
                issues += _secret_issues(source, self._shipped)
        return SourceCheck(None if issues else source, issues)

    def save(self, data: object, *, replaces: str | None = None, web: bool = False) -> Source:
        """Validate and store a source, then reload. SourceInvalid if refused."""
        with self._write_lock:
            source, issues = self.check(data, web=web)
            if source is None:
                raise SourceInvalid(issues)
            name = source["name"]
            renaming = replaces is not None and replaces != name
            if renaming and self.origin(str(replaces)) != "user":
                raise _refuse("belongs to a shipped source and cannot change", f"Write {replaces}")
            if replaces is not None:
                self.origin(replaces)
            if name != replaces and (name in self._shipped or name in self._user):
                raise _refuse("is already used by another source", "Choose another name.")
            self.folder.put(name, compact_source(source))
            if renaming:
                self.folder.remove(str(replaces))
            self.load()
            return Source(source)

    def set_enabled(self, name: str, enabled: bool) -> Source:
        """Turn a source on or off; a shipped one gets a user copy."""
        source = {**self._shipped, **self._user}[name]
        return self.save({**source, "enabled": enabled}, replaces=name)

    def remove(self, name: str) -> str:
        """Delete a user source, or drop its changes when it is a shipped one."""
        with self._write_lock:
            origin = self.origin(name)
            if origin == "shipped" and self._layered:
                raise _refuse("is a shipped source and cannot be deleted", "Disable it instead.")
            self.folder.remove(name)
            self.load()
            return "restored" if origin == "modified" else "deleted"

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
                    "kind": s["kind"],
                    "requires_key": s["requires_key"],
                    "contact": s["contact"],
                    "logs_queries": s["logs_queries"],
                    "description": s["description"],
                }
                for s in sorted(self._by_name.values(), key=lambda x: x["name"])
            ],
        }
