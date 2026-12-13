"""
estorides_core.profiles
=======================
Ready-made investigations: which sources, how far, for how long. A profile
is data only and never grants contact. See ``spec/profiles.md``.
"""
from __future__ import annotations

import logging
from dataclasses import replace
from pathlib import Path
from typing import Any, NamedTuple

from pydantic import Field, ValidationError, field_validator

from .config import (
    CONTACT_NONE,
    PIVOT,
    PROFILES_DIR,
    USER_PROFILES_DIR,
    contact_level,
)
from .source_loader import SourceRegistry
from .source_schema import (
    EntryModel,
    SourceInvalid,
    SourceIssue,
    check_contact,
    check_name,
    check_selectors,
    explain,
)
from .user_catalog import read_yaml_documents, yaml_paths

log = logging.getLogger("estorides.profiles")

__all__ = ["Profile", "ProfileSet", "ProfileUnusable", "choose", "engine_options", "load_profiles"]

_MAX_DEADLINE_S = 14_400


class Profile(EntryModel):
    """One profile file."""

    name: str
    description: str = Field(min_length=1, max_length=500)
    applies_to: list[str] = Field(description="Target types it accepts.")
    contact: str = Field(default=CONTACT_NONE, description="Highest contact it asks for.")
    sources: list[str] = Field(min_length=1, max_length=64)
    depth: int = Field(default=1, ge=1, le=4, description="Jumps from the target.")
    max_targets: int = Field(default=10, ge=1, le=200, description="1 looks only at the target.")
    deadline: int = Field(default=300, ge=10, le=_MAX_DEADLINE_S, description="Seconds for everything.")

    _name = field_validator("name")(check_name)
    _contact = field_validator("contact")(check_contact)
    _applies_to = field_validator("applies_to")(check_selectors)

    def accepts(self, query_type: str) -> bool:
        return "any" in self.applies_to or query_type in self.applies_to


class ProfileSet(NamedTuple):
    """`problems` has the same shape as `SourceRegistry.problems`."""

    profiles: dict[str, Profile]
    problems: list[dict[str, Any]]


class ProfileUnusable(ValueError):
    """The profile does not exist or does not take this kind of target."""


def _read(raw: object) -> Profile:
    if not isinstance(raw, dict):
        raise SourceInvalid([SourceIssue("(file)", "is not a profile", "Start with name: and one field per line.")])
    try:
        return Profile.model_validate({k: v for k, v in raw.items() if v is not None})
    except ValidationError as exc:
        raise SourceInvalid(explain(exc, Profile)) from exc


def _doubts(profile: Profile, registry: SourceRegistry) -> list[SourceIssue]:
    """What will not work as written, although the profile can be used."""
    found = []
    for name in profile.sources:
        source = registry.get(name)
        if source is None:
            found.append(SourceIssue("sources", f"{name} does not exist or is disabled", "Remove or enable it."))
        elif contact_level(source["contact"]) > contact_level(profile.contact):
            found.append(SourceIssue(
                "contact", f"{name} needs contact: {source['contact']} and will not run",
                f"Write contact: {source['contact']} or remove it."))
        elif source["tool"].get("timeout", 0) > profile.deadline:
            found.append(SourceIssue(
                "deadline", f"{name} may take {source['tool']['timeout']} s and would be cut",
                f"Write {source['tool']['timeout']} or more."))
    return found


def load_profiles(
    registry: SourceRegistry, shipped: Path = PROFILES_DIR, user: Path = USER_PROFILES_DIR,
) -> ProfileSet:
    """Every usable profile; a broken file never hides the others."""
    profiles: dict[str, Profile] = {}
    problems: list[dict[str, Any]] = []
    for origin, folder in (("shipped", shipped), ("user", user)):
        for path in yaml_paths(folder):
            try:
                read = [_read(raw) for raw in read_yaml_documents(path)]
                issues = [issue for profile in read for issue in _doubts(profile, registry)]
            except SourceInvalid as exc:
                read, issues = [], list(exc.issues)
            profiles.update({p.name: p for p in read})
            if issues:
                log.warning("profile file %s: %s", path.name,
                            "; ".join(f"{i.field} {i.problem}" for i in issues))
                problems.append({
                    "file": path.name, "origin": origin, "name": read[0].name if read else "",
                    "loaded": bool(read), "issues": [i.to_dict() for i in issues]})
    return ProfileSet(dict(sorted(profiles.items())), problems)


def choose(name: str, query_type: str, registry: SourceRegistry) -> Profile:
    """The profile for this target, or ProfileUnusable with the reason."""
    profiles = load_profiles(registry).profiles
    profile = profiles.get(name)
    if profile is None:
        raise ProfileUnusable(f"unknown profile; use one of: {', '.join(profiles)}")
    if not profile.accepts(query_type):
        raise ProfileUnusable(
            f"profile {name} takes {', '.join(profile.applies_to)}, and the target is a {query_type}")
    return profile


def engine_options(profile: Profile) -> dict[str, Any]:
    """Arguments for `PivotEngine` that carry out the profile."""
    return {
        "config": replace(PIVOT, deadline_cap_seconds=max(PIVOT.deadline_cap_seconds, profile.deadline)),
        "max_depth": profile.depth,
        "max_steps": profile.max_targets,
        "deadline_seconds": profile.deadline,
        "tool_timeout": profile.deadline,
        "source_names": list(profile.sources),
        "max_contact": profile.contact,
    }
