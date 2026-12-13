"""
estorides_core.source_trial
===========================
Run one source, saved or not, and show what it gives. Same contact and
scope rules as a run. See ``spec/source_trial.md``.
"""
from __future__ import annotations

import json
import time
from dataclasses import asdict, dataclass, field
from typing import Any, Protocol

from .config import contact_level, effective_proxies
from .contact_gate import ContactGrant
from .declarative_parser import parser_for
from .entity_extraction import detect_query_type, extract_from_json, extract_structured, merge
from .orchestrator import accepts
from .relationship_inference import record_links
from .source_loader import Source
from .system_app_sources import is_system_app
from .tool_runner import ToolLimits

__all__ = ["TRIAL_SECONDS", "Trial", "read_sample", "try_source"]

TRIAL_SECONDS = 60.0
_MAX_OUTPUT = 20_000
_MAX_RECORDS = 50
_MAX_ENTITIES = 100


class _Fetcher(Protocol):
    async def fetch_one(self, source: Source, query: str, limits: ToolLimits) -> tuple[Any, Any, dict[str, Any]]:
        ...


@dataclass(frozen=True)
class Trial:
    """What a person needs to see to know whether the source works."""

    ok: bool
    error: str | None = None
    message: str = ""
    output: str = ""
    records: list[Any] = field(default_factory=list)
    record_count: int = 0
    entities: list[dict[str, str]] = field(default_factory=list)
    links: list[dict[str, str]] = field(default_factory=list)
    seconds: float = 0.0

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _text(raw: object) -> str:
    if isinstance(raw, dict) and isinstance(raw.get("raw_text"), str):
        raw = raw["raw_text"]
    text = raw if isinstance(raw, str) else "" if raw is None else json.dumps(
        raw, indent=2, ensure_ascii=False, default=str)
    return text[:_MAX_OUTPUT]


def _shown(parsed: Any, name: str) -> dict[str, Any]:
    records = parsed if isinstance(parsed, list) else [] if parsed is None else [parsed]
    found = merge([*extract_from_json(parsed, name), *extract_structured(parsed, name)], fuzzy=False) if records else []
    return {
        "records": records[:_MAX_RECORDS],
        "record_count": len(records),
        "entities": [{"type": e.type, "value": e.value} for e in found[:_MAX_ENTITIES]],
        "links": [{"from": link[1], "relation": link[2], "to": link[4]}
                  for link in record_links(parsed)[:_MAX_ENTITIES]],
    }


def read_sample(source: Source, text: str) -> Trial:
    """Read pasted output the way the source would. Runs nothing."""
    data: Any = text
    if not is_system_app(source):
        try:
            data = json.loads(text)
        except (ValueError, RecursionError):
            data = {"raw_text": text}
    try:
        parsed = parser_for(source)(data)
    except Exception as exc:  # a built-in parser given something else
        return Trial(ok=False, error="cannot-read", message=f"The parser failed: {type(exc).__name__}")
    return Trial(ok=True, output=text[:_MAX_OUTPUT], **_shown(parsed, source["name"]))


async def try_source(fetcher: _Fetcher, source: Source, query: str, grant: ContactGrant) -> Trial:
    """Run the source against a target the person is allowed to contact."""
    kind = detect_query_type(query)
    if not accepts(source, kind):
        return Trial(ok=False, error="wrong-target", message=(
            f"This source takes {', '.join(source['applies_to'])}, and the target is a {kind}."))
    if contact_level(source["contact"]) > contact_level(grant.ceiling_for(query)):
        return Trial(ok=False, error="consent-needed", message=(
            "This source connects to the target. Confirm that you are allowed to test it."))
    if is_system_app(source) and effective_proxies():
        return Trial(ok=False, error="proxy", message=(
            "A proxy is set, and local programs would not use it. Unset it to test this source."))
    start = time.monotonic()
    try:
        parsed, raw, meta = await fetcher.fetch_one(source, query, ToolLimits(wait_s=TRIAL_SECONDS))
    except TimeoutError:
        return Trial(ok=False, error="timeout", message=f"No answer in {TRIAL_SECONDS:.0f} s.",
                     seconds=round(time.monotonic() - start, 1))
    error = meta.get("error")
    return Trial(
        ok=not error, error=str(error) if error else None, message=str(meta.get("error_detail") or ""),
        output=_text(raw), seconds=round(time.monotonic() - start, 1), **_shown(parsed, source["name"]))
