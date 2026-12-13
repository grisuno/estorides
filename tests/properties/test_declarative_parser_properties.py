"""Property tests for declarative_parser: 1000 outputs per format."""
from __future__ import annotations

import json

import pytest
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st
from pydantic import ValidationError

from estorides_core.declarative_parser import MAX_RECORDS, ParseSpec, parse

_SPECS = {
    "lines": ParseSpec(format="lines", match="a", strip=["a"]),
    "regex": ParseSpec(format="regex", match=r"(?P<k>\w+)[=:](?P<v>\S*)"),
    "json": ParseSpec(format="json", each="*", fields={"k": "$key", "v": "a.*", "n": "0"}),
    "jsonl": ParseSpec(format="jsonl", fields={"v": "a"}),
    "csv": ParseSpec(format="csv", fields={"v": "a"}),
    "xml": ParseSpec(format="xml", each=".//a", fields={"v": "@b", "t": "."}),
}
_JSON = st.recursive(st.none() | st.booleans() | st.integers() | st.text(max_size=5),
                     lambda c: st.lists(c, max_size=3) | st.dictionaries(st.sampled_from("ab0"), c, max_size=3))
_OUTPUT = (
    st.text(max_size=200) | st.text(alphabet='a=:,"\n<>/b []{}01&;', max_size=120)
    | _JSON.map(json.dumps) | _JSON | st.lists(_JSON.map(json.dumps), max_size=4).map("\n".join)
    | st.text(alphabet="ab", max_size=5).map(lambda t: f"<x><a b='{t}'>{t}</a></x>")
)


@pytest.mark.parametrize("fmt", sorted(_SPECS))
@given(output=_OUTPUT)
@settings(max_examples=1000, deadline=None, suppress_health_check=(HealthCheck.too_slow,))
def test_reading_never_raises(fmt: str, output: object) -> None:
    records = parse(_SPECS[fmt], output)
    assert isinstance(records, list) and len(records) <= MAX_RECORDS
    json.dumps(records)


@given(fmt=st.sampled_from(sorted(_SPECS)), match=st.none() | st.text(alphabet="(?P<a>)[]+*\\x|{}1,", max_size=14),
       path=st.text(alphabet="./@*[]'=ab0$key", max_size=10), output=_OUTPUT)
@settings(max_examples=1000, deadline=None, suppress_health_check=(HealthCheck.too_slow,))
def test_a_spec_that_validates_can_run(fmt: str, match: str | None, path: str, output: object) -> None:
    spec = {"format": fmt, "match": match, "each": path, "fields": {"f": path}}
    if fmt in ("lines", "regex"):
        spec = {"format": fmt, "match": match}
    elif fmt == "csv":
        spec = {"format": fmt, "fields": {"f": path}}
    else:
        del spec["match"]
    try:
        parsed = ParseSpec.model_validate(spec)
    except ValidationError:
        return
    assert isinstance(parse(parsed, output), list)
