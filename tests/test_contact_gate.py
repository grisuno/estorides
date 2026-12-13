"""BDD tests for estorides_core.contact_gate (spec/contact_gate.md)."""
from __future__ import annotations

import asyncio
import queue
from types import SimpleNamespace
from typing import Any

import pytest

from estorides_core import orchestrator as orch_mod
from estorides_core.contact_gate import ContactGrant, grant_for_seed, grant_from_request, seed_scope
from estorides_core.orchestrator import Orchestrator
from estorides_core.pivot_engine import PivotEngine


class TestSeedScope:
    @pytest.mark.parametrize(("seed", "target"), [
        ("example.com", "example.com"),
        ("example.com", "api.example.com"),
        ("https://example.com/login", "api.example.com"),
        ("bob@example.com", "example.com"),
        ("192.168.1.0/24", "192.168.1.77"),
        ("192.168.1.7/24", "192.168.1.77"),
        ("8.8.8.8", "8.8.8.8"),
        ("http://8.8.8.8:8080/x", "8.8.8.8"),
    ])
    def test_s1_consented_target_is_active(self, seed: str, target: str) -> None:
        assert grant_for_seed(seed, True).ceiling_for(target) == "active"

    @pytest.mark.parametrize(("seed", "target"), [
        ("example.com", "cdn.thirdparty.net"),
        ("example.com", "notexample.com"),
        ("example.com", "example.com.evil.net"),
        ("8.8.8.8", "8.8.4.4"),
        ("192.168.1.0/24", "192.168.2.1"),
        ("re:.*", "victim.com"),
        ("*.com", "victim.com"),
        ("johndoe", "victim.com"),
    ])
    def test_s2_s5_s7_other_targets_stay_broker(self, seed: str, target: str) -> None:
        assert grant_for_seed(seed, True).ceiling_for(target) == "broker"

    @pytest.mark.parametrize("seed", ["", "   ", "johndoe", "*.com", "re:.*", "John Smith"])
    def test_seeds_without_network_scope(self, seed: str) -> None:
        assert seed_scope(seed) is None


class TestRequestGrant:
    def test_strict_true_is_consent(self) -> None:
        grant = grant_from_request({"active_consent": True}, "example.com")
        assert grant.ceiling_for("example.com") == "active"

    @pytest.mark.parametrize("body", [
        {}, {"active_consent": "true"}, {"active_consent": 1}, None, ["active_consent"],
    ])
    def test_s4_anything_else_is_not_consent(self, body: Any) -> None:
        assert grant_from_request(body, "example.com").ceiling_for("example.com") == "broker"

    def test_s6_lan_ceiling_is_authoritative(self) -> None:
        body = {"active_consent": True}
        denied = grant_from_request(body, "192.168.1.5", lan_ceiling="none")
        allowed = grant_from_request({}, "192.168.1.5", lan_ceiling="active")
        assert denied.ceiling_for("192.168.1.5") == "broker"
        assert allowed.ceiling_for("192.168.1.5") == "active"


class TestOrchestratorCeiling:
    @pytest.fixture
    def seen(self, monkeypatch: pytest.MonkeyPatch) -> list[str | None]:
        calls: list[str | None] = []

        def fake(self: Any, names: Any, **kw: Any) -> list[Any]:
            calls.append(kw["max_contact"])
            return []

        monkeypatch.setattr(Orchestrator, "_select_sources", fake)
        return calls

    def _run(self, **kw: Any) -> None:
        asyncio.run(Orchestrator().run("example.com", persist=False, **kw))

    def test_ceiling_reaches_selection(self, seen: list[str | None]) -> None:
        self._run(max_contact="broker")
        self._run()
        assert seen == ["broker", None]

    def test_s8_passive_only_wins(self, seen: list[str | None],
                                  monkeypatch: pytest.MonkeyPatch) -> None:
        self._run(max_contact="active", passive_only=True)
        monkeypatch.setattr(orch_mod, "PASSIVE_ONLY", True)
        self._run(max_contact="active")
        assert seen == ["none", "none"]


class _Sink:
    def emit(self, event: Any) -> None:
        pass


class _Runner:
    """Fake orchestrator: example.com leads to a sibling and a third party."""

    def __init__(self) -> None:
        self.ceilings: dict[str, str | None] = {}

    async def run(self, query: str, **kw: Any) -> dict[str, Any]:
        self.ceilings[query] = kw.get("max_contact")
        found = ["api.example.com", "thirdparty.net"] if query == "example.com" else []
        return {"entities": [{"type": "domain", "value": v} for v in found]}


class TestPivotScope:
    def test_s2_pivot_never_probes_third_parties(self) -> None:
        runner = _Runner()
        engine = PivotEngine(runner=runner, sink=_Sink(), persist=False,
                             grant=grant_for_seed("example.com", True))
        asyncio.run(engine.run("domain", "example.com"))
        assert runner.ceilings == {
            "example.com": "active", "api.example.com": "active", "thirdparty.net": "broker",
        }


class TestWebRoutes:
    """S3, S6: every run route hands the grant to the engine."""

    @pytest.fixture
    def post(self, monkeypatch: pytest.MonkeyPatch) -> Any:
        import estorides_web
        monkeypatch.setenv("ESTORIDES_AUTH_TOKEN", "t0ken")
        client = estorides_web.create_app().test_client()

        def send(url: str, **body: Any) -> Any:
            return client.post(url, json=body, headers={"Authorization": "Bearer t0ken"})

        return send

    def test_run(self, post: Any, monkeypatch: pytest.MonkeyPatch) -> None:
        seen: list[str | None] = []

        async def fake_run(_self: Any, _query: str, **kw: Any) -> dict[str, Any]:
            seen.append(kw.get("max_contact"))
            return {"entities": [], "observations": [], "results": []}

        monkeypatch.setattr(Orchestrator, "run", fake_run)
        post("/api/run", query="example.com")
        post("/api/run", query="example.com", active_consent=True)
        # LAN consent without the active checkbox must not open the gate.
        post("/api/run", query="192.168.1.5", lan_consent=True, active_consent=True)
        assert seen == ["broker", "active", "broker"]

    def test_stream(self, post: Any, monkeypatch: pytest.MonkeyPatch) -> None:
        import estorides_web
        grants: queue.Queue[ContactGrant] = queue.Queue()

        class FakeEngine:
            def __init__(self, **kw: Any) -> None:
                grants.put(kw["grant"])

            async def run(self, *_a: Any) -> None:
                return None

        monkeypatch.setattr(estorides_web, "PivotEngine", FakeEngine)
        for extra, expected in (({}, "broker"), ({"active_consent": True}, "active")):
            assert post("/api/run/stream/start", query="example.com", **extra).status_code == 200
            grant = grants.get(timeout=60)
            assert grant.ceiling_for("api.example.com") == expected

    def test_discover(self, post: Any, monkeypatch: pytest.MonkeyPatch) -> None:
        import estorides_web
        grants: list[ContactGrant] = []

        def fake_start(_loop: Any, **kw: Any) -> Any:
            grants.append(kw["grant"])
            return SimpleNamespace(job_id="d1", case_id="c1", status="queued")

        monkeypatch.setattr(estorides_web, "start_discover_threadsafe", fake_start)
        post("/api/discover/start", value="example.com")
        post("/api/discover/start", value="example.com", active_consent=True)
        assert [g.ceiling_for("example.com") for g in grants] == ["broker", "active"]


class TestConsentUi:
    def test_checkbox_is_unticked_and_sent_with_every_run(self) -> None:
        from estorides_core.config import STATIC_DIR, TEMPLATES_DIR
        html = (TEMPLATES_DIR / "index.html").read_text(encoding="utf-8")
        tag = html[html.index('<input id="active-consent"'):].split(">", 1)[0]
        assert 'type="checkbox"' in tag and "checked" not in tag
        js = (STATIC_DIR / "js" / "estorides.js").read_text(encoding="utf-8")
        assert "active_consent: !!(consent && consent.checked)" in js
        assert js.count("lanRunFields(q)") == 5  # definition plus four run requests
