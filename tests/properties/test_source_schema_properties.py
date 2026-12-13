"""Property tests for source_schema (spec/source_schema.md)."""
from __future__ import annotations

import json

from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

from estorides_core.source_schema import check_source, repair_source

_KEYS = st.sampled_from([
    "name", "description", "category", "os", "kind", "enabled", "requires_key", "key_env",
    "contact", "logs_queries", "parser", "entity_hints", "applies_to", "tool", "pagination",
    "url", "method", "headers", "params", "body", "binary", "args", "parse", "format", "each", "match",
    "output_file", "timeout", "strategy",
]) | st.text(max_size=8)
_LEAF = st.none() | st.booleans() | st.integers() | st.floats() | st.text(max_size=30) | st.sampled_from(
    ["https://e.com/{query}", "{query}", "nmap", "active", "domain", "my_source", "{outdir}/x"])
_VALUE = st.recursive(
    _LEAF, lambda c: st.lists(c, max_size=4) | st.dictionaries(_KEYS, c, max_size=6), max_leaves=12)


@given(raw=_VALUE)
@settings(max_examples=1000, deadline=None, suppress_health_check=(HealthCheck.too_slow,))
def test_total_and_exclusive(raw: object) -> None:
    check = check_source(raw)
    assert (check.source is None) == bool(check.issues)
    json.dumps([i.to_dict() for i in check.issues])


@given(contact=_VALUE, extra=st.dictionaries(_KEYS, _VALUE, max_size=4))
@settings(max_examples=1000, deadline=None, suppress_health_check=(HealthCheck.too_slow,))
def test_repair_never_lowers_contact_or_changes_the_binary(contact: object, extra: dict[str, object]) -> None:
    raw = {"name": "my_tool", "category": "x", **extra,
           "tool": {"binary": "nmap", "args": ["{query}"]}, "contact": contact}
    check = repair_source(raw)
    if check.source is not None:
        assert check.source["tool"]["binary"] == "nmap"
        assert check.source["contact"] == (
            "none" if contact is None else contact if contact in ("none", "broker") else "active")
        assert check_source(check.source).issues == ()
