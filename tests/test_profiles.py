"""BDD tests for profiles and run time limits (spec/profiles.md)."""
from __future__ import annotations

import asyncio
import json
import time
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest
import yaml

import estorides_cli_catalog
from estorides_cli import main
from estorides_core import profiles as profiles_module
from estorides_core import tool_runner
from estorides_core.config import PIVOT, PROFILES_DIR, SOURCES_DIR
from estorides_core.contact_gate import grant_for_seed
from estorides_core.orchestrator import Orchestrator
from estorides_core.pivot_engine import PivotEngine
from estorides_core.profiles import ProfileUnusable, choose, engine_options, load_profiles
from estorides_core.source_loader import SourceRegistry
from estorides_core.tool_runner import ToolErrorResult, ToolLimits, ToolResult, run_tool

GOOD = {"name": "mine", "description": "d", "applies_to": ["domain"], "sources": ["dns_google"]}


@pytest.fixture(scope="module")
def registry() -> SourceRegistry:
    found = SourceRegistry(SOURCES_DIR)
    found.load()
    return found


def write(folder: Path, name: str, data: object) -> None:
    folder.mkdir(exist_ok=True)
    (folder / f"{name}.yaml").write_text(yaml.safe_dump(data), encoding="utf-8")


class _Sink:
    def __init__(self) -> None:
        self.events: list[Any] = []

    def emit(self, event: Any) -> None:
        self.events.append(event)


class _Runner:
    """example.com leads to a subdomain and a third party."""

    def __init__(self) -> None:
        self.calls: dict[str, dict[str, Any]] = {}

    async def run(self, query: str, **kw: Any) -> dict[str, Any]:
        self.calls[query] = kw
        found = ["api.example.com", "other.net"] if query == "example.com" else [f"x.{query}"]
        return {"entities": [{"type": "domain", "value": v} for v in found]}


class TestLoading:
    def test_s1_shipped_profiles_are_sound(self, registry: SourceRegistry) -> None:
        found = load_profiles(registry, user=Path("/nonexistent"))
        assert list(found.profiles) == ["dominio_pasivo", "infra_activa", "persona", "red_local"]
        assert found.problems == []

    def test_s1_every_source_takes_something_the_profile_can_reach(self, registry: SourceRegistry) -> None:
        # ipv4 and domain also come up on the way, from any starting point.
        reachable = {"domain", "ipv4", "any"}
        for profile in load_profiles(registry, user=Path("/nonexistent")).profiles.values():
            for name in profile.sources:
                source = registry.get(name)
                assert source and set(source["applies_to"]) & (reachable | set(profile.applies_to)), name

    def test_passive_profiles_touch_nobody(self, registry: SourceRegistry) -> None:
        found = load_profiles(registry, user=Path("/nonexistent")).profiles
        for name in ("dominio_pasivo", "persona"):
            assert found[name].contact == "none"

    @pytest.mark.parametrize(("change", "field", "words"), [
        ({"name": "Mi Perfil"}, "name", "mi_perfil"),
        ({"sourcs": ["a"]}, "sourcs", "Did you mean 'sources'?"),
        ({"sources": []}, "sources", "is not valid"),
        ({"sources": "dns_google"}, "sources", "must be a list"),
        ({"contact": "activo"}, "contact", "Did you mean 'active'?"),
        ({"applies_to": ["domian"]}, "applies_to", "Did you mean 'domain'?"),
        ({"applies_to": []}, "applies_to", "is empty"),
        ({"depth": 9}, "depth", "less than or equal to 4"),
        ({"deadline": "300"}, "deadline", "must be a whole number"),
        ({"description": ""}, "description", "is empty"),
    ])
    def test_s3_a_broken_file_is_explained_and_alone(
        self, tmp_path: Path, registry: SourceRegistry, change: dict[str, Any], field: str, words: str,
    ) -> None:
        write(tmp_path, "bad", {**GOOD, **change})
        write(tmp_path, "good", GOOD)
        found = load_profiles(registry, tmp_path, tmp_path / "none")
        assert list(found.profiles) == ["mine"]
        (problem,) = found.problems
        assert problem["file"] == "bad.yaml" and problem["loaded"] is False and problem["name"] == ""
        assert problem["origin"] == "shipped"
        (issue,) = problem["issues"]
        assert issue["field"] == field and words in f"{issue['problem']} {issue['fix']}"

    @pytest.mark.parametrize("content", ["a: [", "- just text", "42"])
    def test_s3_not_a_profile(self, tmp_path: Path, registry: SourceRegistry, content: str) -> None:
        (tmp_path / "x.yaml").write_text(content, encoding="utf-8")
        found = load_profiles(registry, tmp_path, tmp_path)
        assert found.profiles == {} and found.problems[0]["issues"][0]["field"] == "(file)"

    @pytest.mark.parametrize(("change", "field", "words"), [
        ({"sources": ["nope"]}, "sources", "nope does not exist"),
        ({"sources": ["kali_amass"]}, "sources", "is disabled"),
        ({"sources": ["kali_httpx"]}, "contact", "needs contact: active"),
        ({"sources": ["kali_nuclei"], "contact": "active"}, "deadline", "may take 1800 s"),
    ])
    def test_doubts_do_not_unload(
        self, tmp_path: Path, registry: SourceRegistry, change: dict[str, Any], field: str, words: str,
    ) -> None:
        write(tmp_path, "mine", {**GOOD, **change})
        found = load_profiles(registry, tmp_path / "none", tmp_path)
        assert "mine" in found.profiles
        (problem,) = found.problems
        assert (problem["loaded"], problem["name"], problem["origin"]) == (True, "mine", "user")
        assert problem["issues"][0]["field"] == field and words in problem["issues"][0]["problem"]

    def test_the_operator_profile_wins(self, tmp_path: Path, registry: SourceRegistry) -> None:
        write(tmp_path / "a", "x", GOOD)
        write(tmp_path / "b", "y", {**GOOD, "description": "own", "depth": None})
        found = load_profiles(registry, tmp_path / "a", tmp_path / "b")
        assert found.profiles["mine"].description == "own" and found.profiles["mine"].depth == 1

    def test_s8_choose(self, registry: SourceRegistry) -> None:
        assert choose("red_local", "cidr", registry).name == "red_local"
        with pytest.raises(ProfileUnusable, match="takes domain, and the target is a username"):
            choose("dominio_pasivo", "username", registry)
        with pytest.raises(ProfileUnusable, match="use one of: dominio_pasivo, infra_activa"):
            choose("nope", "domain", registry)

    def test_any_takes_everything(self) -> None:
        profile = profiles_module.Profile(**{**GOOD, "applies_to": ["any"]})
        assert profile.accepts("mac")


class TestEngine:
    def _run(self, runner: _Runner, consent: bool, **change: Any) -> _Sink:
        sink = _Sink()
        profile = profiles_module.Profile(**{**GOOD, "contact": "active", **change})
        engine = PivotEngine(runner, sink, persist=False,
                             grant=grant_for_seed("example.com", consent), **engine_options(profile))
        asyncio.run(engine.run("domain", "example.com"))
        return sink

    def test_s2_a_profile_grants_nothing(self) -> None:
        runner = _Runner()
        self._run(runner, consent=False)
        assert {k: v["max_contact"] for k, v in runner.calls.items()} == {
            "example.com": "broker", "api.example.com": "broker", "other.net": "broker"}
        self._run(runner, consent=True)
        assert {k: v["max_contact"] for k, v in runner.calls.items()} == {
            "example.com": "active", "api.example.com": "active", "other.net": "broker"}

    def test_s2_a_passive_profile_stays_passive_with_consent(self) -> None:
        runner = _Runner()
        self._run(runner, consent=True, contact="none")
        assert {v["max_contact"] for v in runner.calls.values()} == {"none"}

    def test_s6_same_sources_within_bounds(self) -> None:
        runner = _Runner()
        self._run(runner, consent=True, sources=["a", "b"], deadline=500)
        assert set(runner.calls) == {"example.com", "api.example.com", "other.net"}
        for call in runner.calls.values():
            assert call["source_names"] == ["a", "b"]
            assert 490 < call["tool_limits"].wait_s <= 500
            assert call["timeout"] == PIVOT.per_target_timeout_seconds
        runner = _Runner()
        self._run(runner, consent=True, max_targets=1)
        assert set(runner.calls) == {"example.com"}
        runner = _Runner()
        self._run(runner, consent=True, depth=2)
        assert "x.api.example.com" in runner.calls and "x.x.api.example.com" not in runner.calls

    def test_a_run_without_profile_keeps_its_limits(self) -> None:
        runner = _Runner()
        asyncio.run(PivotEngine(runner, _Sink(), persist=False).run("domain", "example.com"))
        call = runner.calls["example.com"]
        assert call["source_names"] is None and call["tool_limits"].wait_s is None
        assert call["tool_limits"].should_stop() is False
        assert call["max_contact"] == "broker"


@pytest.fixture
def script(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Any:
    """Let `run_tool` start a shell script under an allowed name."""
    def make(body: str) -> None:
        path = tmp_path / "strings"
        path.write_text(f"#!/bin/sh\n{body}\n", encoding="utf-8")
        path.chmod(0o755)
        monkeypatch.setattr(tool_runner, "_resolve_binary", lambda _name: str(path))
    return make


class TestToolLimits:
    def test_s4_keeps_what_was_printed(self, script: Any, tmp_path: Path) -> None:
        mark = tmp_path / "alive"
        script(f"echo one.example.com; echo warn >&2; sleep 4; touch {mark}; sleep 60")
        start = time.monotonic()
        result = run_tool("strings", ["x"], timeout=1)
        assert time.monotonic() - start < 3
        assert isinstance(result, ToolResult)
        assert (result.error_code, result.stdout, result.stderr) == ("TOOL_TIMEOUT", "one.example.com\n", "warn\n")
        assert result.error_message == "tool exceeded 1s timeout" and result.exit_code == -1
        time.sleep(3.5)
        assert not mark.exists()

    def test_s4_nothing_printed(self, script: Any) -> None:
        script("sleep 60")
        result = run_tool("strings", ["x"], timeout=1)
        assert isinstance(result, ToolErrorResult) and result.error_code == "TOOL_TIMEOUT"

    def test_no_time_left_starts_nothing(self, script: Any, tmp_path: Path) -> None:
        script(f"touch {tmp_path}/started")
        result = run_tool("strings", ["x"], timeout=0)
        assert isinstance(result, ToolErrorResult)
        assert (result.error_code, result.message) == ("TOOL_TIMEOUT", "the run had no time left to start it")
        assert not (tmp_path / "started").exists()

    def test_s5_stop(self, script: Any) -> None:
        script("echo partial; echo why >&2; sleep 60")
        start = time.monotonic()
        result = run_tool("strings", ["x"], timeout=30, should_stop=lambda: time.monotonic() - start > 0.5)
        assert time.monotonic() - start < 2.5
        assert isinstance(result, ToolResult)
        assert (result.error_code, result.stdout, result.stderr) == ("TOOL_STOPPED", "partial\n", "why\n")
        assert (result.error_message, result.truncated) == ("the run was stopped", False)


@pytest.mark.filterwarnings("ignore::ResourceWarning")
class TestOrchestrator:
    SLOW = {"name": "slow", "category": "x", "contact": "none", "applies_to": ["domain"],
            "parse": {"format": "lines"}, "tool": {"binary": "strings", "args": ["{query}"], "timeout": 60}}

    def _run(self, tmp_path: Path, limits: ToolLimits | None, **kw: Any) -> dict[str, Any]:
        write(tmp_path / "src", "slow", self.SLOW)
        write(tmp_path / "src", "loud", {**self.SLOW, "name": "loud", "on_request": True})
        registry = SourceRegistry(tmp_path / "src")
        registry.load()
        llm = SimpleNamespace(generate=lambda *_a, **_k: "")
        orchestrator = Orchestrator(registry=registry, llm=llm)  # type: ignore[arg-type]
        return asyncio.run(orchestrator.run(
            "example.com", persist=False, deadline=5, tool_limits=limits, **kw))

    def test_s4_the_run_waits_and_uses_the_result(self, script: Any, tmp_path: Path) -> None:
        script("sleep 1; echo found.example.com; sleep 60")
        start = time.monotonic()
        result = self._run(tmp_path, ToolLimits(wait_s=3))
        assert time.monotonic() - start < 8
        (observation,) = result["observations"]
        assert observation["parsed"] == ["found.example.com"]
        assert observation["meta"]["error"] == "TOOL_TIMEOUT"
        assert "found.example.com" in {e["value"] for e in result["entities"]}

    def test_s7_loud_sources_need_to_be_named(self, script: Any, tmp_path: Path) -> None:
        script("echo a.example.com")
        assert [o["source"] for o in self._run(tmp_path, ToolLimits(wait_s=5))["observations"]] == ["slow"]
        named = self._run(tmp_path, ToolLimits(wait_s=5), source_names=["loud"])
        assert [o["source"] for o in named["observations"]] == ["loud"]

    def test_s7_the_noisy_tools_are_marked(self, registry: SourceRegistry) -> None:
        assert {s["name"] for s in registry.catalog() if s["on_request"]} == {
            f"kali_{n}" for n in ("nuclei", "nikto", "gobuster", "nmap_services", "enum4linux", "sslyze")}


class TestSurfaces:
    def test_web(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("ESTORIDES_AUTH_TOKEN", "tok")
        import estorides_web

        made: list[dict[str, Any]] = []

        class _Engine:
            def __init__(self, **kw: Any) -> None:
                made.append(kw)

            async def run(self, *_a: Any) -> None:
                return None

        monkeypatch.setattr(estorides_web, "PivotEngine", _Engine)
        client = estorides_web.create_app().test_client()
        assert client.get("/api/profiles").status_code == 401
        client.environ_base["HTTP_AUTHORIZATION"] = "Bearer tok"
        listed = client.get("/api/profiles").get_json()
        assert "dominio_pasivo" in {p["name"] for p in listed["profiles"]} and listed["problems"] == []
        url = "/api/run/stream/start"
        refused = client.post(url, json={"query": "bob", "profile": "dominio_pasivo"})
        assert refused.status_code == 400 and "takes domain" in refused.get_json()["message"]
        started = client.post(url, json={"query": "example.com", "profile": "infra_activa"})
        assert started.status_code == 200 and started.get_json()["max_steps"] == 10
        for _ in range(100):
            if made:
                break
            time.sleep(0.1)
        (kw,) = made
        assert kw["deadline_seconds"] == 7200 and "kali_nuclei" in kw["source_names"]
        assert kw["grant"].active is False

    def test_cli(self, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], tmp_path: Path) -> None:
        runner = _Runner()
        runner.registry = SourceRegistry(SOURCES_DIR)  # type: ignore[attr-defined]
        runner.registry.load()  # type: ignore[attr-defined]
        monkeypatch.setattr(estorides_cli_catalog, "Orchestrator", lambda: runner)
        out = tmp_path / "r.json"
        assert main(["run", "example.com", "--profile", "infra_activa", "--out-json", str(out)]) == 0
        assert "api.example.com" in capsys.readouterr().out
        saved = json.loads(out.read_text())
        assert saved["profile"]["name"] == "infra_activa" and saved["result"]["steps_done"] == 3
        assert runner.calls["example.com"]["max_contact"] == "active"
        assert main(["run", "bob", "--profile", "infra_activa"]) == 2
        assert "the target is a username" in capsys.readouterr().err

    def test_cli_list(self, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str],
                      tmp_path: Path) -> None:
        assert main(["profile", "list"]) == 0
        assert "red_local" in capsys.readouterr().out
        write(tmp_path, "bad", {**GOOD, "depth": 9})
        monkeypatch.setattr(estorides_cli_catalog, "load_profiles",
                            lambda r: load_profiles(r, PROFILES_DIR, tmp_path))
        assert main(["profile", "list"]) == 1
        assert "bad.yaml: depth" in capsys.readouterr().err
