"""BDD tests for spec/source_trial.md."""
from __future__ import annotations

import asyncio
import re
from pathlib import Path
from typing import Any

import pytest
import yaml

import estorides_cli
import estorides_cli_sources as cli
from estorides_core import orchestrator as engine
from estorides_core import source_trial
from estorides_core.contact_gate import ContactGrant, grant_for_seed
from estorides_core.source_loader import Source, SourceRegistry
from estorides_core.source_schema import SELECTOR_TYPES
from estorides_core.source_trial import Trial, read_sample, try_source
from estorides_core.system_app_sources import SystemAppResult
from estorides_core.tool_runner import ToolLimits

ROOT = Path(__file__).resolve().parents[1]
XML = '<r><host><address addr="203.0.113.7"/><port id="80"/></host></r>'


def tool(name: str = "scan", **extra: Any) -> dict[str, Any]:
    return {"name": name, "category": "20. Tools", "contact": "active", "applies_to": ["ipv4", "domain"],
            "tool": {"binary": "nmap", "args": ["-F", "{query}"]},
            "parse": {"format": "xml", "each": ".//host",
                      "fields": {"ipv4": "address/@addr", "port": "port/@id"}}, **extra}


def web(**extra: Any) -> dict[str, Any]:
    return {"name": "site", "category": "01. DNS", "contact": "none", "applies_to": ["domain"],
            "tool": {"url": "https://example.com/{query}"}, **extra}


@pytest.fixture
def reg(tmp_path: Path) -> SourceRegistry:
    (tmp_path / "shipped").mkdir()
    registry = SourceRegistry(tmp_path / "shipped", tmp_path / "user")
    registry.load()
    return registry


def made(reg: SourceRegistry, data: dict[str, Any]) -> Source:
    source, issues = reg.check(data)
    assert source is not None, issues
    return Source(source)


class Fetcher:
    """Stands in for the orchestrator and records what it was asked."""

    def __init__(self, answer: Any = ([], "", {}), raises: BaseException | None = None) -> None:
        self.answer, self.raises = answer, raises
        self.calls: list[tuple[str, str, float | None]] = []

    async def fetch_one(self, source: Source, query: str, limits: ToolLimits) -> tuple[Any, Any, dict[str, Any]]:
        self.calls.append((source["name"], query, limits.wait_s))
        if self.raises is not None:
            raise self.raises
        return self.answer


def attempt(fetcher: Fetcher, source: Source, query: str, grant: ContactGrant | None = None) -> Trial:
    return asyncio.run(try_source(fetcher, source, query, grant or ContactGrant()))


class TestReadSample:
    def test_s1_tool_output(self, reg: SourceRegistry) -> None:
        trial = read_sample(made(reg, tool()), XML)
        assert trial.ok and trial.error is None and trial.output == XML
        assert trial.records == [{"ipv4": "203.0.113.7", "port": "80"}] and trial.record_count == 1
        assert {"type": "ipv4", "value": "203.0.113.7"} in trial.entities
        assert trial.links == [{"from": "203.0.113.7", "relation": "exposes_port", "to": "80"}]

    @pytest.mark.parametrize("text", ['{"host": "a.example.com"}', '[{"host": "a.example.com"}]'])
    def test_web_json_is_read_as_json(self, reg: SourceRegistry, text: str) -> None:
        source = made(reg, web(parse={"format": "json", "fields": {"domain": "host"}}))
        assert read_sample(source, text).records == [{"domain": "a.example.com"}]

    def test_web_text_is_not_lost(self, reg: SourceRegistry) -> None:
        trial = read_sample(made(reg, web(parse={"format": "lines"})), "one\ntwo")
        assert trial.records == ["one", "two"] and trial.entities == []

    def test_a_single_record_is_one(self, reg: SourceRegistry) -> None:
        trial = read_sample(made(reg, web()), '{"mail": "x@example.com"}')
        assert trial.record_count == 1 and {"type": "email", "value": "x@example.com"} in trial.entities

    def test_people_are_found_by_their_column(self, reg: SourceRegistry) -> None:
        trial = read_sample(made(reg, web(parse={"format": "csv"})), "username\nada_l\n")
        assert {"type": "username", "value": "ada_l"} in trial.entities

    def test_json_reaches_built_in_parsers_as_data(self, reg: SourceRegistry,
                                                   monkeypatch: pytest.MonkeyPatch) -> None:
        seen: list[Any] = []
        monkeypatch.setattr(source_trial, "parser_for", lambda _: seen.append)
        read_sample(made(reg, web()), "[1]")
        read_sample(made(reg, web()), "one")
        read_sample(made(reg, tool()), "[1]")
        assert seen == [[1], {"raw_text": "one"}, "[1]"]

    def test_a_failing_parser_is_said(self, reg: SourceRegistry, monkeypatch: pytest.MonkeyPatch) -> None:
        def broken(_: Any) -> Any:
            raise KeyError("x")
        monkeypatch.setattr(source_trial, "parser_for", lambda _: broken)
        trial = read_sample(made(reg, web()), "x")
        assert trial.ok is False and trial.error == "cannot-read" and trial.message == "The parser failed: KeyError"

    def test_limits(self, reg: SourceRegistry) -> None:
        text = "\n".join(f"h{i}.example.com" for i in range(3000))
        trial = read_sample(made(reg, web(parse={"format": "lines"})), text)
        assert trial.record_count == 3000 and len(trial.records) == 50
        assert len(trial.entities) == 100 and len(trial.output) == 20_000


class TestTrySource:
    def test_s2_shows_what_came(self, reg: SourceRegistry) -> None:
        fetcher = Fetcher(([{"ipv4": "203.0.113.7"}], {"raw_text": "hello"}, {}))
        trial = attempt(fetcher, made(reg, tool()), "203.0.113.7", grant_for_seed("203.0.113.7", True))
        assert trial.ok is True and trial.output == "hello" and trial.record_count == 1
        assert trial.error is None and trial.message == ""
        assert trial.entities == [{"type": "ipv4", "value": "203.0.113.7"}]
        assert fetcher.calls == [("scan", "203.0.113.7", 60.0)] and 0 <= trial.seconds < 5

    @pytest.mark.parametrize(("raw", "shown"), [(None, ""), ({"a": {1}}, '{\n  "a": "{1}"\n}'), ({"a": "é"}, '{\n  "a": "é"\n}'), ("t", "t")])
    def test_output_text(self, reg: SourceRegistry, raw: Any, shown: str) -> None:
        trial = attempt(Fetcher((None, raw, {})), made(reg, web()), "example.com")
        assert trial.output == shown and trial.records == [] and trial.record_count == 0

    @pytest.mark.parametrize("grant", [ContactGrant(), grant_for_seed("other.example", True)])
    def test_s3_no_consent_or_out_of_scope(self, reg: SourceRegistry, grant: ContactGrant) -> None:
        fetcher = Fetcher()
        trial = attempt(fetcher, made(reg, tool()), "example.com", grant)
        assert trial.ok is False and trial.error == "consent-needed" and trial.message == (
            "This source connects to the target. Confirm that you are allowed to test it.")
        assert fetcher.calls == []

    def test_s5_wrong_target(self, reg: SourceRegistry) -> None:
        fetcher = Fetcher()
        trial = attempt(fetcher, made(reg, web(applies_to=["domain", "email"])), "CVE-2024-3094")
        assert trial.ok is False and trial.error == "wrong-target" and not fetcher.calls
        assert trial.message == "This source takes domain, email, and the target is a cve."

    def test_proxy_only_stops_local_tools(self, reg: SourceRegistry, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setattr(source_trial, "effective_proxies", lambda: {"all": "socks5://127.0.0.1:9050"})
        fetcher = Fetcher()
        trial = attempt(fetcher, made(reg, tool()), "example.com", grant_for_seed("example.com", True))
        assert trial.ok is False and trial.error == "proxy" and not fetcher.calls
        assert trial.message == (
            "A proxy is set, and local programs would not use it. Unset it to test this source.")
        assert attempt(fetcher, made(reg, web()), "example.com").ok

    def test_failure_keeps_the_output(self, reg: SourceRegistry) -> None:
        fetcher = Fetcher((None, "usage: nmap", {"error": "TOOL_TIMEOUT", "error_detail": "too slow"}))
        trial = attempt(fetcher, made(reg, web()), "example.com")
        assert (trial.ok, trial.error, trial.message, trial.output) == (
            False, "TOOL_TIMEOUT", "too slow", "usage: nmap")

    def test_no_answer_in_time(self, reg: SourceRegistry) -> None:
        trial = attempt(Fetcher(raises=TimeoutError()), made(reg, web()), "example.com")
        assert trial.ok is False and trial.error == "timeout" and trial.message == "No answer in 60 s."
        assert 0 <= trial.seconds < 5


class TestFetchOne:
    """The real orchestrator behind a trial."""

    @staticmethod
    def engine(reg: SourceRegistry) -> engine.Orchestrator:
        orchestrator = engine.Orchestrator.__new__(engine.Orchestrator)
        orchestrator.registry = reg
        return orchestrator

    @pytest.mark.parametrize(("wait", "expected"), [(60.0, 20), (5.0, 5)])
    def test_tool(self, reg: SourceRegistry, monkeypatch: pytest.MonkeyPatch, wait: float, expected: int) -> None:
        seen: dict[str, Any] = {}

        def execute(source: Any, query: str, *, timeout: int, _runner: Any) -> SystemAppResult:
            seen.update(timeout=timeout, query=query, stop=_runner.keywords["should_stop"])
            return SystemAppResult(source["name"], "nmap", False, 1, "", "bad option", 0.1, parsed=[],
                                   error_code="TOOL_FAILED", error_message="exit 1")

        monkeypatch.setattr(engine, "execute_system_app", execute)
        source = made(reg, tool(tool={"binary": "nmap", "args": ["{query}"], "timeout": 20}))

        def stop() -> bool:
            return False

        answer = asyncio.run(self.engine(reg).fetch_one(source, "example.com", ToolLimits(wait, stop)))
        assert answer == ([], "bad option", {"error": "TOOL_FAILED", "error_detail": "exit 1"})
        assert seen == {"timeout": expected, "query": "example.com", "stop": stop}

    def test_web_source_respects_the_wait(self, reg: SourceRegistry, monkeypatch: pytest.MonkeyPatch) -> None:
        async def slow(*_: Any) -> Any:
            await asyncio.sleep(5)
        orchestrator = self.engine(reg)
        monkeypatch.setattr(orchestrator, "_run_http_source", slow)
        with pytest.raises(TimeoutError):
            asyncio.run(orchestrator.fetch_one(made(reg, web()), "example.com", ToolLimits(wait_s=0.05)))

    def test_the_file_is_the_answer(self, reg: SourceRegistry) -> None:
        from estorides_core.system_app_sources import execute
        from estorides_core.tool_runner import ToolResult

        def runner(binary: str, args: list[str], *, cwd: str, **_: Any) -> ToolResult:
            Path(cwd, "r.xml").write_text(XML, encoding="utf-8")
            return ToolResult(binary, 0, "banner", "", 0.1, [], 0.5, "")

        source = made(reg, tool(tool={"binary": "nmap", "args": ["-oX", "{outdir}/r.xml", "{query}"],
                                      "output_file": "{outdir}/r.xml"}))
        result = execute(source, "example.com", _runner=runner)
        assert result.answer == XML or result.error_code == "TOOL_NOT_FOUND"


class TestWeb:
    @pytest.fixture
    def client(self, reg: SourceRegistry, monkeypatch: pytest.MonkeyPatch) -> Any:
        monkeypatch.setenv("ESTORIDES_AUTH_TOKEN", "tok")
        from estorides_web import create_app
        app = create_app()
        app.extensions["estorides_orchestrator"].registry = reg
        client = app.test_client()
        client.environ_base["HTTP_AUTHORIZATION"] = "Bearer tok"
        return client

    @pytest.fixture
    def fetched(self, client: Any, monkeypatch: pytest.MonkeyPatch) -> list[Any]:
        fetcher = Fetcher(([{"domain": "a.example.com"}], "out", {}))
        monkeypatch.setattr(client.application.extensions["estorides_orchestrator"], "fetch_one", fetcher.fetch_one)
        return fetcher.calls

    @pytest.mark.parametrize(("method", "url"), [
        ("POST", "/api/sources/preview"), ("POST", "/api/sources/test"),
        ("GET", "/api/tools/catalog"), ("GET", "/api/tools/nmap/help")])
    def test_token(self, client: Any, method: str, url: str) -> None:
        client.environ_base.pop("HTTP_AUTHORIZATION")
        assert client.open(url, method=method, json={}).status_code == 401

    def test_s1_preview(self, client: Any, fetched: list[Any], reg: SourceRegistry) -> None:
        for body in ({"source": tool()}, {"yaml": yaml.safe_dump(tool())}):
            answer = client.post("/api/sources/preview", json={**body, "sample": XML}).get_json()
            assert answer["records"] == [{"ipv4": "203.0.113.7", "port": "80"}]
        assert fetched == [] and reg.catalog() == []

    def test_s2_test_saves_nothing(self, client: Any, fetched: list[Any], reg: SourceRegistry) -> None:
        body = {"source": tool(), "query": " example.com ", "active_consent": True}
        answer = client.post("/api/sources/test", json=body).get_json()
        assert answer["ok"] and answer["output"] == "out" and fetched == [("scan", "example.com", 60.0)]
        assert reg.catalog() == []

    @pytest.mark.parametrize("consent", [None, False, "true", 1])
    def test_s3_consent(self, client: Any, fetched: list[Any], consent: Any) -> None:
        body = {"source": tool(), "query": "example.com", "active_consent": consent}
        assert client.post("/api/sources/test", json=body).get_json()["error"] == "consent-needed"
        assert fetched == []

    def test_lan_gate(self, client: Any, fetched: list[Any], monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.delenv("ESTORIDES_LAN_ALLOW_ACTIVE", raising=False)
        body = {"source": tool(), "query": "192.168.1.10", "active_consent": True}
        refused = client.post("/api/sources/test", json=body)
        assert refused.status_code == 403 and refused.get_json()["error"] == "lan-consent-required"
        only_lan = {**body, "lan_consent": True}
        assert client.post("/api/sources/test", json=only_lan).get_json()["error"] == "consent-needed"
        assert fetched == []
        full = {**only_lan, "allow_active": True, "requested_contact": "active"}
        assert client.post("/api/sources/test", json=full).get_json()["ok"] and len(fetched) == 1

    @pytest.mark.parametrize(("change", "field"), [
        ({"tool": {"binary": "bash", "args": ["{query}"]}}, "tool.binary"),
        ({"tool": {"binary": "msfconsole", "args": ["{query}"]}}, "tool.binary"),
        ({"tool": {"binary": "nmap", "args": ["-iR", "5"]}}, "tool.args"),
        ({"contact": "none"}, "contact"),
    ])
    def test_s4_refused(self, client: Any, fetched: list[Any], change: dict[str, Any], field: str) -> None:
        for url in ("/api/sources/test", "/api/sources/preview"):
            res = client.post(url, json={"source": {**tool(), **change}, "query": "example.com",
                                         "sample": "x", "active_consent": True})
            assert res.status_code == 400
            assert res.get_json()["issues"][0]["field"] == field and res.get_json()["issues"][0]["fix"]
        assert fetched == []

    @pytest.mark.parametrize("value", [None, "", "  ", 5, "x" * 1_000_001])
    def test_missing_text(self, client: Any, fetched: list[Any], value: Any) -> None:
        for url, name in (("/api/sources/test", "query"), ("/api/sources/preview", "sample")):
            res = client.post(url, json={"source": web(), name: value})
            assert res.status_code == 400 and res.get_json()["issues"][0]["field"] == name
        assert fetched == []

    def test_bad_target(self, client: Any, fetched: list[Any]) -> None:
        res = client.post("/api/sources/test", json={"source": web(), "query": "a\x00b;`id`"})
        assert res.status_code == 400 and fetched == []

    def test_validate_returns_the_source(self, client: Any) -> None:
        good = client.post("/api/sources/validate", json={"yaml": yaml.safe_dump(web())}).get_json()
        assert good["source"]["name"] == "site" and good["source"]["tool"]["url"].startswith("https://")
        assert client.post("/api/sources/validate", json={"name": "x"}).get_json()["source"] is None

    def test_tools_offered(self, client: Any) -> None:
        tools = {t["binary"]: t for t in client.get("/api/tools/catalog").get_json()["tools"]}
        assert tools["nmap"]["min_contact"] == "active" and tools["nmap"]["description"]
        assert "-iR" in tools["nmap"]["forbidden_args"] and isinstance(tools["nmap"]["available"], bool)
        assert not {"msfconsole", "hydra", "bash"} & set(tools)

    def test_help(self, client: Any, monkeypatch: pytest.MonkeyPatch) -> None:
        import estorides_web_tools as routes
        monkeypatch.setattr(routes, "tool_available", lambda name: name != "whois")
        monkeypatch.setattr(routes, "tool_help", lambda name: name + "x" * 70_000)
        assert len(client.get("/api/tools/nmap/help").get_json()["help"]) == 60_000
        for name in ("bash", "msfconsole", "whois"):
            assert client.get(f"/api/tools/{name}/help").status_code == 404


class TestPage:
    HTML = (ROOT / "templates" / "source_manager.html").read_text(encoding="utf-8")
    JS = (ROOT / "static" / "js" / "source_manager.js").read_text(encoding="utf-8")

    def test_s7_no_inline_code_or_html_from_data(self) -> None:
        assert not re.search(r"\sstyle=|\son\w+=|<style", self.HTML)
        assert all("src=" in tag or 'type="application/json"' in tag
                   for tag in re.findall(r"<script[^>]*>", self.HTML))
        assert not re.search(r"innerHTML|outerHTML|insertAdjacentHTML|document\.write|\beval\(|cssText", self.JS)

    def test_every_element_the_script_uses_exists(self) -> None:
        assert set(re.findall(r"\$\('([\w-]+)'\)", self.JS)) <= set(re.findall(r'id="([\w-]+)"', self.HTML))

    def test_s7_types_come_from_the_schema(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("ESTORIDES_AUTH_TOKEN", "tok")
        from estorides_web import create_app
        app = create_app()
        client = app.test_client()
        client.environ_base["HTTP_AUTHORIZATION"] = "Bearer tok"
        page = client.get("/admin/sources").get_data(as_text=True)
        for kind in SELECTOR_TYPES:
            assert f'"{kind}"' in page

    def test_bundle_view_waits_for_its_first_graph(self) -> None:
        script = (ROOT / "static" / "js" / "graph_bundle.js").read_text(encoding="utf-8")
        assert "if (!stage || !CFG) return;" in script

    def test_profile_is_never_dropped(self) -> None:
        script = (ROOT / "static" / "js" / "estorides.js").read_text(encoding="utf-8")
        fallback = script.index("return runQueryBlocking(q);")
        assert "if (profile) {" in script[fallback - 900:fallback]


class TestCli:
    @pytest.fixture
    def user(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
        folder = tmp_path / "mine"
        monkeypatch.setattr(cli, "USER_SOURCES_DIR", folder)
        return folder

    def test_s6_new_loads_clean_and_never_overwrites(self, user: Path, capsys: pytest.CaptureFixture[str]) -> None:
        for binary in ("nmap", "whois"):
            assert estorides_cli.main(["source", "new", f"my_{binary}", "--tool", binary]) == 0
            file = user / f"my_{binary}.yaml"
            assert estorides_cli.main(["source", "validate", str(file)]) == 0
            file.write_text("mine: 1", encoding="utf-8")
            assert estorides_cli.main(["source", "new", f"my_{binary}", "--tool", binary]) == 1
            assert file.read_text(encoding="utf-8") == "mine: 1"
            file.unlink()
        assert "estorides source test my_nmap" in capsys.readouterr().out

    @pytest.mark.parametrize(("name", "binary"), [
        ("x", "bash"), ("../x", "nmap"), ("A b", "nmap"), ("kali_whois", "whois")])
    def test_new_refuses(self, user: Path, name: str, binary: str) -> None:
        assert estorides_cli.main(["source", "new", name, "--tool", binary]) == 1
        assert not user.exists() or not list(user.iterdir())

    def test_validate(self, user: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
        assert estorides_cli.main(["source", "validate"]) == 0
        bad, good, empty = tmp_path / "bad.yaml", tmp_path / "good.yaml", tmp_path / "empty.yaml"
        bad.write_text(yaml.safe_dump(web(descripcion="x")), encoding="utf-8")
        good.write_text(yaml.safe_dump(web()), encoding="utf-8")
        empty.write_text("", encoding="utf-8")
        assert estorides_cli.main(["source", "validate", str(bad), str(good)]) == 1
        out = capsys.readouterr()
        assert "descripcion" in out.err and "Did you mean 'description'" in out.err and f"{good}: ok" in out.out
        assert estorides_cli.main(["source", "validate", str(empty)]) == 1
        assert estorides_cli.main(["source", "validate", str(tmp_path / "no.yaml")]) == 1
        user.mkdir()
        (user / "bad.yaml").write_text(yaml.safe_dump(web(descripcion="x")), encoding="utf-8")
        assert estorides_cli.main(["source", "validate"]) == 1

    def test_list(self, user: Path, capsys: pytest.CaptureFixture[str]) -> None:
        user.mkdir()
        (user / "site.yaml").write_text(yaml.safe_dump(web(enabled=False)), encoding="utf-8")
        assert estorides_cli.main(["source", "list", "--mine"]) == 0
        line, = capsys.readouterr().out.splitlines()
        assert line.split() == ["site", "user", "none", "domain", "(off)"]
        estorides_cli.main(["source", "list"])
        assert "kali_whois" in capsys.readouterr().out

    def test_test_a_file(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
                         capsys: pytest.CaptureFixture[str], reg: SourceRegistry) -> None:
        fetcher = Fetcher(([{"domain": "a.example.com"}, "plain"], "raw answer", {}))
        fetcher.registry = reg  # type: ignore[attr-defined]
        monkeypatch.setattr(cli, "Orchestrator", lambda: fetcher)
        file = tmp_path / "s.yaml"
        file.write_text(yaml.safe_dump(tool()), encoding="utf-8")
        assert estorides_cli.main(["source", "test", str(file), "example.com", "--raw"]) == 0
        out = capsys.readouterr().out
        assert "raw answer" in out and "{domain: a.example.com}" in out and "\nplain\n" in out
        assert "2 records, 1 entities" in out and fetcher.calls == [("scan", "example.com", 60.0)]
        assert estorides_cli.main(["source", "test", "nope", "example.com"]) == 1
        assert estorides_cli.main(["source", "test", str(file), "CVE-2024-3094"]) == 1
        assert len(fetcher.calls) == 1
        fetcher.answer = ([], "", {})
        assert estorides_cli.main(["source", "test", str(file), "example.com"]) == 0
        assert "Nothing was read" in capsys.readouterr().err
