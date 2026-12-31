"""BDD tests for spec/plate_osint.md — patentes, fuentes y loop autónomo."""
from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Any

import pytest

from estorides_core.config import PIVOT, PIVOT_POLICY_FULL, SOURCES_DIR
from estorides_core.entity_extraction import (
    detect_query_type,
    extract_from_json,
    extract_structured,
    normalize_query,
)
from estorides_core.orchestrator import Orchestrator
from estorides_core.parsers import get_parser
from estorides_core.pivot_engine import ListEventSink, PivotEngine
from estorides_core.plate import PlateInfo, normalize_plate, parse_plate
from estorides_core.plate_web import fetch_publication, parse_publication, publication_key
from estorides_core.source_loader import SourceRegistry
from estorides_core.source_schema import SELECTOR_TYPES
from estorides_core.validation import validate_query

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture(scope="module")
def registry() -> SourceRegistry:
    reg = SourceRegistry(SOURCES_DIR)
    reg.load()
    return reg


def _select(reg: SourceRegistry, query_type: str, *, include_paid: bool = True) -> list[dict[str, Any]]:
    orch = Orchestrator.__new__(Orchestrator)
    orch.registry = reg
    return orch._select_sources(None, include_paid=include_paid, query_type=query_type, max_contact=None)


class TestPlateParsing:
    def test_s1_cl_explicit_and_normalised(self) -> None:
        info = parse_plate("cl:bbbb-11")
        assert isinstance(info, PlateInfo)
        assert info.normalized == "BBBB11"
        assert info.country == "CL"
        assert normalize_plate("cl:bbbb-11") == "BBBB11"
        assert normalize_plate("b b b b 1 1") == "BBBB11"

    @pytest.mark.parametrize(("text", "country", "normalized"), [
        ("CL:BBB010", "CL", "BBB010"),
        ("AR:AB123CD", "AR", "AB123CD"),
        ("BR:ABC1D23", "BR", "ABC1D23"),
        ("ES:1234ABC", "ES", "1234ABC"),
        ("GB:AB12CDE", "GB", "AB12CDE"),
        ("US:1ABC234", "US", "1ABC234"),
        ("CL:AB1234", "CL", "AB1234"),
    ])
    def test_s1_country_formats(self, text: str, country: str, normalized: str) -> None:
        info = parse_plate(text)
        assert info is not None
        assert (info.country, info.normalized) == (country, normalized)

    def test_s2_auto_detect_and_ambiguity(self) -> None:
        chile = parse_plate("bbbb-11")
        assert chile is not None and (chile.country, chile.normalized) == ("CL", "BBBB11")
        es = parse_plate("1234 ABC")
        assert es is not None and (es.country, es.normalized) == ("ES", "1234ABC")
        ambiguous = parse_plate("AB123CD")
        assert ambiguous is not None and ambiguous.normalized == "AB123CD"
        assert ambiguous.country == "XX"

    def test_s3_invalid_inputs_are_none(self) -> None:
        for bad in [
            "", "   ", "CL:123", "ZZ:BBBB11", "BBBB11\x00", "CVE-2021-44228",
            "+56 9 1234 5678", "00:11:22:33:44:55", "1.2.3.4", "a/b",
            "A" * 10_000,
        ]:
            assert parse_plate(bad) is None, bad
        assert parse_plate(None) is None  # type: ignore[arg-type]

    def test_s3_existing_types_do_not_regress(self) -> None:
        for text, expected in [
            ("putin", "username"),
            ("BAW123", "username"),
            ("400a1b", "username"),
            ("example.com", "domain"),
            ("+34600000000", "phone"),
            ("1.2.3.4", "ipv4"),
            ("CVE-2021-44228", "cve"),
        ]:
            assert detect_query_type(text) == expected, text

    def test_query_normalisation_to_plate_type(self) -> None:
        assert detect_query_type("BBBB11") == "plate"
        assert detect_query_type("cl:bbbb-11") == "plate"
        assert normalize_query("cl:bbbb-11") == "BBBB11"
        q = validate_query("bbbb-11")
        assert (q.type, q.normalised) == ("plate", "BBBB11")
        q2 = validate_query("CL:BBB010")
        assert (q2.type, q2.normalised) == ("plate", "BBB010")

    def test_selector_types_include_new_kinds(self) -> None:
        assert {"plate", "person", "org"} <= SELECTOR_TYPES


class TestPlateSources:
    def test_sources_load_and_are_passive(self, registry: SourceRegistry) -> None:
        for name in ("patenteschile_vehicle", "boostr_vehicle"):
            source = registry.get(name)
            assert source is not None, name
            assert "plate" in source["applies_to"]
            assert source["contact"] == "none"
            assert source["requires_key"] is True
            assert source["key_env"].startswith("ESTORIDES_SRC_")
        keyless = registry.get("patenteschile_consulta")
        assert keyless is not None
        assert keyless["requires_key"] is False
        assert "plate" in keyless["applies_to"]
        assert keyless["tool"]["url"] == "https://patenteschile.cl/api/consulta"

    def test_s4_plate_only_routes_to_plate_sources(self, registry: SourceRegistry) -> None:
        chosen = _select(registry, "plate")
        names = {s["name"] for s in chosen}
        assert {"patenteschile_vehicle", "boostr_vehicle", "patenteschile_consulta"} <= names
        assert all("plate" in s["applies_to"] for s in chosen)
        assert "urlhaus_recent" not in names  # an `any` source
        assert all(s["contact"] == "none" for s in chosen)

    def test_s7_key_env_enables_source_without_include_paid(
        self, registry: SourceRegistry, monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        monkeypatch.delenv("ESTORIDES_SRC_PATENTESCHILE_KEY", raising=False)
        without = {s["name"] for s in _select(registry, "plate", include_paid=False)}
        assert "patenteschile_vehicle" not in without
        monkeypatch.setenv("ESTORIDES_SRC_PATENTESCHILE_KEY", "pch_test")
        with_key = {s["name"] for s in _select(registry, "plate", include_paid=False)}
        assert "patenteschile_vehicle" in with_key
        assert "boostr_vehicle" not in with_key

    def test_s6_vehicle_payload_extracts_owner_contacts(self) -> None:
        payload = {
            "status": "success",
            "data": {
                "plate": "BBBB11",
                "make": "SUBARU",
                "model": "NEW WRX",
                "year": 2014,
                "owner": {
                    "fullname": "Juan Pérez",
                    "email": "juan@example.com",
                    "phone": "+56 9 1234 5678",
                    "documentNumber": "12345678-9",
                },
            },
        }
        parsed = get_parser("vehicle")(payload)
        assert parsed["plate"] == "BBBB11"
        assert parsed["make"] == "SUBARU"
        assert parsed["owner"]["fullname"] == "Juan Pérez"
        entities = extract_from_json(parsed, "boostr_vehicle") + extract_structured(parsed, "boostr_vehicle")
        found = {(e.type, e.value) for e in entities}
        assert ("plate", "BBBB11") in found
        assert ("person", "Juan Pérez") in found
        assert ("email", "juan@example.com") in found
        assert ("phone_e164", "+56 9 1234 5678") in found

    def test_s6_patenteschile_flat_payload(self) -> None:
        payload = {
            "patente": "zzzz-00", "encontrada": True, "tipo": "AUTOMOVIL",
            "marca": "FICTICIA", "modelo": "EJEMPLO", "anio_fabricacion": 2020,
        }
        parsed = get_parser("vehicle")(payload)
        entities = extract_structured(parsed, "patenteschile_vehicle")
        assert any(e.type == "plate" and e.value == "ZZZZ00" for e in entities)

    def test_consulta_envelope_parses_vehicle(self) -> None:
        payload = {
            "ok": True, "encontrado": True,
            "vehiculo": {
                "patente": "BBBB11", "tipo": "AUTOMOVIL", "marca": "CHEVROLET",
                "modelo": "CORSA EXTRA PWR 1.6", "anio": 2007, "chasis": "7H0008861",
            },
        }
        parsed = get_parser("vehicle")(payload)
        assert parsed["patente"] == "BBBB11"
        assert parsed["marca"] == "CHEVROLET"
        assert parsed["plate"] == "BBBB11"
        assert parsed["encontrado"] is True
        entities = extract_structured(parsed, "patenteschile_consulta")
        assert any(e.type == "plate" and e.value == "BBBB11" for e in entities)

    def test_publication_filter_and_key(self) -> None:
        data = {
            "c": "noviembre de 2026",
            "t": ["MOTO", "AUTOMOVIL"],
            "m": ["HONDA", "CHEVROLET"],
            "r": {"BBB010": [0, 0, "NX4 FALCON", 2014, 2014]},
        }
        assert publication_key("bbb-010") == "BBB010"
        assert publication_key("AB123") == "AB0123"  # moto padding
        found = parse_publication(data, "BBB010", "BBB010")
        assert found["found"] is True
        assert (found["tipo"], found["marca"], found["modelo"]) == ("MOTO", "HONDA", "NX4 FALCON")
        assert (found["anio"], found["primera"]) == ("2014", "2014")
        missing = parse_publication(data, "ZZZ999", "ZZZ999")
        assert missing["found"] is False

    def test_publication_fetch_filters_only_requested_plate(self) -> None:
        class _Client:
            def __init__(self) -> None:
                self.urls: list[str] = []

            async def fetch(self, method: str, url: str, **_kw: Any) -> tuple[Any, dict[str, Any]]:
                self.urls.append(url)
                return {
                    "c": "corte", "t": ["MOTO"], "m": ["HONDA"],
                    "r": {"BBB010": [0, 0, "NX4 FALCON", 2014, 2014]},
                }, {"status": 200, "url": url}

        client = _Client()
        result = asyncio.run(fetch_publication(client, "bbb010"))
        assert result is not None
        source, parsed, _raw, meta = result
        assert source["name"] == "patenteschile_publicacion"
        assert client.urls == ["https://patenteschile.cl/p/BBB.json"]
        assert parsed["found"] is True and parsed["marca"] == "HONDA"
        assert meta["source"] == "patenteschile_publicacion"
        assert asyncio.run(fetch_publication(client, "AB123CD")) is None

    def test_orchestrator_plate_publication_observation(self, monkeypatch: pytest.MonkeyPatch) -> None:
        import estorides_core.plate_web as plate_web

        async def fake(_client: Any, plate: str) -> Any:
            return (
                dict(plate_web.PUBLICATION_SOURCE),
                {"plate": plate, "found": True, "marca": "HONDA", "modelo": "NX4 FALCON"},
                {"r": {}},
                {"source": "patenteschile_publicacion", "status": 200},
            )

        monkeypatch.setattr(plate_web, "fetch_publication", fake)
        orch = Orchestrator.__new__(Orchestrator)
        seen: list[tuple[str, Any]] = []
        result = asyncio.run(orch._run_plate_publication(
            object(), "BBB010",  # type: ignore[arg-type]
            on_done=lambda name, ok, status, ms: seen.append((name, ok)),
            on_result=lambda obs: seen.append(("obs", obs["parsed"]["marca"])),
        ))
        assert result is not None
        source, parsed, raw, meta = result
        assert source["name"] == "patenteschile_publicacion"
        assert parsed["marca"] == "HONDA" and raw == {"r": {}}
        assert meta["source"] == "patenteschile_publicacion"
        assert seen == [("obs", "HONDA"), ("patenteschile_publicacion", True)]

    def test_parser_vehicle_is_total(self) -> None:
        parser = get_parser("vehicle")
        for bad in (None, "x", 42, [], {}, {"data": None}, {"data": "x"}):
            assert isinstance(parser(bad), dict)


class _LoopRunner:
    def __init__(self) -> None:
        self.calls: list[tuple[str, str | None]] = []

    async def run(self, query: str, **kw: Any) -> dict[str, Any]:
        self.calls.append((query, kw.get("query_type")))
        if query == "BBBB11":
            return {"entities": [{"type": "person", "value": "Juan Pérez", "source": "boostr_vehicle"}]}
        if query == "Juan Pérez":
            return {"entities": [
                {"type": "email", "value": "juan@example.com", "source": "search"},
                {"type": "phone_e164", "value": "+56912345678", "source": "search"},
            ]}
        if query == "juan@example.com":
            return {"entities": [{"type": "username", "value": "juanp", "source": "search"}]}
        if query == "+56912345678":
            return {"entities": [{"type": "url", "value": "https://juan.cl", "source": "phone"}]}
        return {"entities": []}


class TestAutonomousLoop:
    def test_s5_full_policy_pivots_plate_to_owner_to_contacts(self) -> None:
        assert {"plate", "person", "phone", "phone_e164", "email", "url"} <= PIVOT_POLICY_FULL.pivotable_types
        runner = _LoopRunner()
        sink = ListEventSink()
        engine = PivotEngine(
            runner=runner, sink=sink, config=PIVOT, policy=PIVOT_POLICY_FULL,
            max_depth=3, max_steps=12, max_entities=100, persist=False,
        )
        result = asyncio.run(engine.run("plate", "BBBB11"))
        assert result.status == "done"
        calls = dict((q, qt) for q, qt in runner.calls)
        assert calls["BBBB11"] == "plate"
        assert calls["Juan Pérez"] == "person"
        assert calls["juan@example.com"] == "email"
        assert calls["+56912345678"] == "phone_e164"
        assert calls["juanp"] == "username"
        assert calls["https://juan.cl"] == "url"
        entities = [e.data["entity"] for e in sink.events if e.type == "entity"]
        assert {"person", "email", "phone_e164", "username", "url"} <= {e["type"] for e in entities}
        assert any(
            (ev.data.get("entity") or {}).get("type") == "phone_e164" and ev.data.get("pivoted")
            for ev in sink.events if ev.type == "entity"
        )
