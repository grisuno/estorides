"""Property fuzzing for spec/plate_osint.md (doctrine §6)."""
from __future__ import annotations

import re

from hypothesis import given, settings
from hypothesis import strategies as st

from estorides_core.entity_extraction import extract_structured
from estorides_core.plate import normalize_plate, parse_plate

_ALPHABET = st.text(max_size=80) | st.from_regex(r"[A-Za-z0-9:.\- ]{0,30}", fullmatch=True)
_JSON = st.recursive(
    st.none() | st.booleans() | st.integers() | st.text(max_size=40),
    lambda c: st.lists(c, max_size=4) | st.dictionaries(st.text(max_size=16), c, max_size=5),
    max_leaves=15,
)


@given(_ALPHABET)
@settings(max_examples=1000, deadline=None)
def test_parse_plate_is_total_and_idempotent(text: str) -> None:
    info = parse_plate(text)
    if info is None:
        assert normalize_plate(text) == ""
        return
    assert re.fullmatch(r"[A-Z0-9]{4,10}", info.normalized)
    assert len(info.country) == 2
    probe = info.normalized if info.country == "XX" else f"{info.country}:{info.normalized}"
    again = parse_plate(probe)
    assert again is not None
    assert again.normalized == info.normalized
    assert normalize_plate(text) == info.normalized


@given(st.dictionaries(
    st.sampled_from(["plate", "patente", "ppu", "placa", "owner", "propietario",
                     "nombre", "telefono", "correo", "email"]),
    _JSON, max_size=6,
))
@settings(max_examples=1000, deadline=None)
def test_structured_extraction_treats_plate_payloads_as_data(payload: dict) -> None:
    found = extract_structured(payload, "vehicle")
    for entity in found:
        assert entity.type in {"plate", "person", "email", "phone_e164", "org", "username"}
        if entity.type == "plate":
            assert parse_plate(entity.value) is not None
