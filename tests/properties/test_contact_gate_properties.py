"""Property tests for contact_gate (spec/contact_gate.md)."""
from __future__ import annotations

from hypothesis import given, settings
from hypothesis import strategies as st

from estorides_core.contact_gate import grant_for_seed, grant_from_request

_JSON = st.recursive(
    st.none() | st.booleans() | st.integers() | st.text(max_size=20),
    lambda c: st.lists(c, max_size=4) | st.dictionaries(st.text(max_size=20), c, max_size=4),
    max_leaves=8,
)


@given(body=_JSON, seed=st.text(max_size=80), target=st.text(max_size=80))
@settings(max_examples=1000, deadline=None)
def test_never_raises_and_is_never_active_without_consent(
    body: object, seed: str, target: str,
) -> None:
    ceiling = grant_from_request(body, seed).ceiling_for(target)
    consented = isinstance(body, dict) and body.get("active_consent") is True
    assert ceiling in ("broker", "active")
    assert consented or ceiling == "broker"


@given(seed=st.text(max_size=80))
@settings(max_examples=1000, deadline=None)
def test_unrelated_host_is_never_in_scope(seed: str) -> None:
    assert grant_for_seed(seed, True).ceiling_for("unrelated-victim.invalid") == "broker"
