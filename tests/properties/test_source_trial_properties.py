"""Pasted samples are hostile input: reading one never raises."""
from __future__ import annotations

import json

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from estorides_core.source_loader import Source
from estorides_core.source_schema import check_source
from estorides_core.source_trial import read_sample

JSON = st.recursive(st.none() | st.booleans() | st.integers() | st.text(),
                    lambda inner: st.lists(inner) | st.dictionaries(st.text(), inner), max_leaves=8)
PARSES = [None, {"format": "lines"}, {"format": "regex", "match": r"(?P<domain>\S+)"}, {"format": "json"},
          {"format": "jsonl"}, {"format": "csv"}, {"format": "xml", "each": ".//a", "fields": {"b": "@b"}}]


@pytest.mark.parametrize("parse", PARSES)
@settings(max_examples=1000, deadline=None)
@given(text=st.text(max_size=400) | JSON.map(json.dumps))
def test_reading_never_raises_and_is_serialisable(parse: dict[str, object] | None, text: str) -> None:
    data = {"name": "s", "category": "c", "contact": "none", "applies_to": ["domain"],
            "tool": {"url": "https://example.com/{query}"}}
    source, _ = check_source({**data, "parse": parse} if parse else data)
    assert source is not None
    trial = read_sample(Source(source), text)
    json.dumps(trial.to_dict())
    assert len(trial.records) <= 50 and len(trial.entities) <= 100 and trial.record_count >= len(trial.records)
