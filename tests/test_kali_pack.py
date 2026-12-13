"""BDD tests for the shipped Kali sources and the doctor (spec/kali_pack.md)."""
from __future__ import annotations

import asyncio
import json
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

import estorides_cli_catalog
from estorides_cli import main
from estorides_core import tool_doctor
from estorides_core.config import SOURCES_DIR
from estorides_core.declarative_parser import parser_for
from estorides_core.entity_extraction import detect_query_type, extract_from_json
from estorides_core.orchestrator import Orchestrator
from estorides_core.source_loader import SourceRegistry
from estorides_core.system_app_sources import execute
from estorides_core.tool_catalog import find_tool
from estorides_core.tool_doctor import doctor
from estorides_core.tool_install import recipe_available
from estorides_core.tool_runner import ToolResult
from estorides_core.validation import validate_query

FIXTURES = Path(__file__).parent / "fixtures" / "kali"


@pytest.fixture(scope="module")
def registry() -> SourceRegistry:
    found = SourceRegistry(SOURCES_DIR)
    found.load()
    return found


@pytest.fixture(scope="module")
def tools(registry: SourceRegistry) -> dict[str, dict[str, Any]]:
    return {s["name"]: s for s in registry.catalog() if s["kind"] == "system_app"}


class TestS1RealOutput:
    """What the real programs print, with names and addresses replaced."""

    CASES: dict[str, dict[str, Any]] = {
        "nmap_services": {"ipv4": "192.0.2.10", "mac": "00:11:22:33:44:55", "vendor": "Example Corp",
                          "domain": "www.example.com", "ports": ["22", "80"], "services": ["ssh", "http"],
                          "products": ["OpenSSH", "nginx"], "versions": ["9.6", "1.24.0"]},
        "whatweb": {"url": "http://127.0.0.1:18080", "title": "Hello", "generator": "WordPress 6.1",
                    "email": "admin@example.com", "status": 200},
        "wafw00f": {"url": "http://127.0.0.1:18080", "detected": False},
        "httpx": {"url": "http://127.0.0.1:18080", "title": "Hello", "ipv4": "127.0.0.1", "status": 200},
        "sslscan": {"host": "127.0.0.1", "accepted_tls": ["1.0", "1.1", "1.2", "1.3"],
                    "certificate_domains": "DNS:local.test, DNS:www.local.test", "expired": "false"},
        "sslyze": {"ipv4": "127.0.0.1", "certificate_domains": ["local.test", "www.local.test"]},
        "nikto": {"path": "/", "finding": "SimpleHTTP/0.6 appears to be outdated (current is at least 1.2)."},
        "gobuster": {"url": "http://127.0.0.1:18080/admin", "status": "301", "size": "0"},
        "dnsrecon": {"record": "SOA", "domain": "example.com", "nameserver": "elliott.ns.cloudflare.com"},
        "urlcrazy": {"domain": "example.com", "trick": "Original"},
        "whois": {"field": "Domain Name", "value": "EXAMPLE.COM"},
        "searchsploit_cve": {"exploit_id": "51183", "cve": "CVE-2021-44228"},
        "subfinder": {},
        "nuclei": {"template": "git-config", "severity": "medium", "ipv4": "127.0.0.1",
                   "url": "http://127.0.0.1/.git/config"},
        "enum4linux": {"workgroup": "EXAMPLE"},
        "nbtscan": {"ipv4": "192.0.2.10", "host": "HOST1"},
        "snmpwalk": {"oid": "iso.3.6.1.2.1.1.1.0", "kind": "STRING", "value": "Linux host1 6.1.0 x86_64"},
        "onesixtyone": {"ipv4": "127.0.0.1", "community": "public", "system": "Linux host1 6.1.0 x86_64"},
        "amass": {"domain": "www.example.com"},
        "spiderfoot": {"mail_server": "mail.example.com"},
        "dnstwist": {"domain": "example.com", "trick": "*original"},
    }

    @pytest.mark.parametrize("name", sorted(CASES))
    def test_fields(self, tools: dict[str, dict[str, Any]], name: str) -> None:
        text = (FIXTURES / f"{name}.txt").read_text(encoding="utf-8")
        records = parser_for(tools[f"kali_{name}"])(text)
        assert self.CASES[name].items() <= records[0].items()
        assert extract_from_json(records, name) or name == "enum4linux"  # only share names here

    @pytest.mark.parametrize(("name", "field", "expected"), [
        ("enum4linux", "share", ["docs", "IPC$"]),
        ("amass", "domain", ["www.example.com", "mail.example.com"]),
        ("snmpwalk", "value", ["Linux host1 6.1.0 x86_64", "iso.3.6.1.4.1.8072.3.2.10", "(2263) 0:00:22.63",
                               "admin@example.com"]),
        ("spiderfoot", "ipv4", ["192.0.2.10"]), ("spiderfoot", "ipv6", ["2001:db8::10"]),
        ("spiderfoot", "domain", ["www.example.com"]), ("spiderfoot", "name_server", ["ns1.example.com"]),
    ])
    def test_every_record(self, tools: dict[str, dict[str, Any]], name: str, field: str, expected: list[str]) -> None:
        records = parser_for(tools[f"kali_{name}"])((FIXTURES / f"{name}.txt").read_text(encoding="utf-8"))
        assert [r[field] for r in records if r.get(field)] == expected

    def test_unresolved_lookalikes_are_left_out(self, tools: dict[str, dict[str, Any]]) -> None:
        records = parser_for(tools["kali_urlcrazy"])((FIXTURES / "urlcrazy.txt").read_text())
        assert len(records) == 3 and all(r["ipv4"] for r in records)

    @pytest.mark.parametrize(("name", "line", "expected"), [
        ("nbtscan", "192.0.2.5,FILESERVER     ,<server>,<unknown>,00:11:22:33:44:55", {
            "ipv4": "192.0.2.5", "host": "FILESERVER", "mac": "00:11:22:33:44:55"}),
        ("onesixtyone", "192.0.2.1 [public] Linux router 5.10", {
            "ipv4": "192.0.2.1", "community": "public", "system": "Linux router 5.10"}),
        ("snmpwalk", 'SNMPv2-MIB::sysContact.0 = STRING: admin@example.com', {
            "oid": "SNMPv2-MIB::sysContact.0", "value": "admin@example.com"}),
        ("enum4linux", "user:[bob] rid:[0x3e8]", {"username": "bob"}),
        ("enum4linux", "\tprint$          Disk      Printer Drivers", {"share": "print$"}),
        ("ike_scan", "192.0.2.1\tMain Mode Handshake returned HDR=(CKY-R=0)", {"ipv4": "192.0.2.1"}),
        ("nuclei", json.dumps({"template-id": "CVE-2021-1", "matched-at": "http://e.com", "info": {
            "name": "Bug", "severity": "high", "classification": {"cve-id": ["cve-2021-1"]}}}), {
            "template": "CVE-2021-1", "finding": "Bug", "severity": "high", "cve": "cve-2021-1"}),
    ])
    def test_documented_formats(
        self, tools: dict[str, dict[str, Any]], name: str, line: str, expected: dict[str, str],
    ) -> None:
        (record,) = parser_for(tools[f"kali_{name}"])(line)
        assert expected.items() <= record.items()

    def test_a_banner_is_not_a_finding(self, tools: dict[str, dict[str, Any]]) -> None:
        banner = "Starting ike-scan 1.9.6 with 1 hosts (http://www.nta-monitor.com/tools/ike-scan/)"

        def run(binary: str, *_a: Any, **_k: Any) -> ToolResult:
            return ToolResult(tool_name=binary, exit_code=0, stdout=banner, stderr="", duration_s=0.1,
                              parsed_entities=[], confidence=0.0, raw_output_sha1="")

        source = {**tools["kali_ike_scan"], "tool": {"binary": "strings", "args": ["{query}"]}}
        assert execute(source, "192.0.2.1", _runner=run).parsed == []


class TestS2S3Types:
    @pytest.mark.parametrize("text", ["192.168.1.0/24", "192.168.1.7/24", "10.0.0.0/8", "2001:db8::/32"])
    def test_networks(self, text: str) -> None:
        assert validate_query(text).type == "cidr"

    @pytest.mark.parametrize(("text", "kind"), [
        ("192.168.1.0/33", "domain"), ("example.com/24", "domain"), ("1.2.3.4/255.255.255.0", "domain"),
        ("1.2.3.4", "ipv4"), ("a/b", "username"), ("10.0.0.0/8 x", "keyword"),
    ])
    def test_lookalikes(self, text: str, kind: str) -> None:
        assert detect_query_type(text) == kind

    def test_mac_is_accepted(self) -> None:
        assert validate_query("00:11:22:33:44:55").type == "mac"

    def _selected(self, registry: SourceRegistry, kind: str) -> set[str]:
        orchestrator = Orchestrator(registry=registry)
        chosen = orchestrator._select_sources(None, include_paid=True, query_type=kind)
        return {s["name"] for s in chosen}

    def test_only_sources_that_name_the_type(self, registry: SourceRegistry) -> None:
        assert self._selected(registry, "cidr") == {
            "kali_nmap_hosts", "kali_nmap_ports", "kali_nbtscan", "kali_onesixtyone"}
        assert "macvendors_lookup" in self._selected(registry, "mac")
        assert not any(n.startswith("kali_") for n in self._selected(registry, "mac"))
        assert self._selected(registry, "coordinates") == {"nominatim_reverse", "timezone_by_coordinates"}


class TestS4Proxy:
    def _run(self, registry: SourceRegistry, names: list[str], monkeypatch: pytest.MonkeyPatch,
             proxy: str | None) -> tuple[dict[str, Any], list[str]]:
        ran: list[str] = []

        async def fake(self: Any, *args: Any, **_k: Any) -> Any:
            source = next(a for a in args if isinstance(a, dict))
            ran.append(source["name"])
            return source, [], None, {"source": source["name"]}

        monkeypatch.setattr(Orchestrator, "_run_system_app", fake)
        monkeypatch.setattr(Orchestrator, "_run_http_source", fake)
        orchestrator = Orchestrator(
            registry=registry, llm=SimpleNamespace(generate=lambda *_a, **_k: ""))  # type: ignore[arg-type]
        return asyncio.run(orchestrator.run(
            "example.com", source_names=names, proxy=proxy, persist=False)), ran

    @pytest.mark.filterwarnings("ignore::ResourceWarning")
    def test_local_tools_stay_out(self, registry: SourceRegistry, monkeypatch: pytest.MonkeyPatch) -> None:
        names = ["kali_whois", "dns_google"]
        result, ran = self._run(registry, names, monkeypatch, "http://127.0.0.1:9050")
        assert ran == ["dns_google"] and result["skipped_tools"] == ["kali_whois"]
        result, ran = self._run(registry, names, monkeypatch, None)
        assert sorted(ran) == ["dns_google", "kali_whois"] and result["skipped_tools"] == []

    def test_only_tools_explains_why(self, registry: SourceRegistry, monkeypatch: pytest.MonkeyPatch) -> None:
        result, ran = self._run(registry, ["kali_whois"], monkeypatch, "http://127.0.0.1:1")
        assert ran == [] and "proxy" in result["error"] and result["skipped_tools"] == ["kali_whois"]


class TestS5Doctor:
    SOURCES = [
        {"name": "s_nmap", "tool": {"binary": "nmap", "args": ["-T4", "--gone", "-oX", "x", "{query}", "-9"]}},
        {"name": "s_gob", "tool": {"binary": "gobuster", "args": ["dir", "-q", "--old=1"]}},
        {"name": "s_http", "tool": {"url": "https://e.com"}},
        {"name": "s_odd", "tool": {"binary": "notintherecipes", "args": []}},
    ]

    def _run(self, binary: str, args: list[str], timeout: int) -> Any:
        assert timeout == 10
        answers = {
            ("nmap", "--version"): "at 13:30.735546\nhost 127.0.0.1\n\x1b[1mNmap\x1b[0m v7.99.1 x",
            ("nmap", "--help"): "-T<0-5>: speed", ("nmap", "-h"): "-oN/-oX <file>",
            ("gobuster", "--version"): "nothing", ("gobuster", "--help"): "--old",
            ("gobuster", "dir", "--help"): "--quiet, -q",
        }
        return SimpleNamespace(stdout=answers.get((binary, *args), ""), stderr="")

    def _report(self, monkeypatch: pytest.MonkeyPatch, **kw: Any) -> dict[str, dict[str, Any]]:
        monkeypatch.setattr(tool_doctor, "tool_available", lambda b: b in ("nmap", "gobuster", "notintherecipes"))
        found = doctor(self.SOURCES, _run=self._run, **kw)
        summary = found["summary"]
        assert summary["total"] == len(found["tools"]) == summary["available"] + summary["missing"]
        assert summary["available"] == 3
        assert summary["installable"] == sum(t["installable"] for t in found["tools"]) > 10
        assert [t["name"] for t in found["tools"]] == sorted(t["name"] for t in found["tools"])
        return {t["name"]: t for t in found["tools"]}

    def test_quick_report_runs_nothing(self, monkeypatch: pytest.MonkeyPatch) -> None:
        tools = self._report(monkeypatch)
        assert tools["nmap"] == {"name": "nmap", "available": True, "recipe": True, "installable": False,
                                 "sources": ["s_nmap"], "version": None, "unknown_options": {}}
        assert tools["whois"]["installable"] is True
        assert tools["notintherecipes"]["recipe"] is False and "sh" not in tools

    def test_check_reads_version_and_options(self, monkeypatch: pytest.MonkeyPatch) -> None:
        tools = self._report(monkeypatch, check=True)
        assert tools["nmap"]["version"] == "7.99.1"
        assert tools["nmap"]["unknown_options"] == {"s_nmap": ["--gone"]}
        assert tools["gobuster"]["version"] is None
        assert tools["gobuster"]["unknown_options"] == {"s_gob": ["--old"]}
        assert tools["notintherecipes"]["version"] is None

    def test_a_silent_tool_accuses_nobody(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setattr(tool_doctor, "tool_available", lambda _b: True)
        silent = SimpleNamespace(stdout="", stderr="")
        found = doctor(self.SOURCES, check=True, _run=lambda *_a, **_k: silent)
        assert all(t["unknown_options"] == {} and t["version"] is None for t in found["tools"])


class TestDoctorSurfaces:
    def test_cli(self, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
        monkeypatch.setattr(estorides_cli_catalog, "doctor", lambda _s, check: {
            "tools": [
                {"name": "nmap", "available": True, "version": "7.1" if check else None, "sources": ["a", "b"],
                 "unknown_options": {"a": ["--gone"]} if check else {}},
                {"name": "unused", "available": False, "version": None, "sources": [], "unknown_options": {}}],
            "summary": {"available": 1, "total": 2}})
        assert main(["tool", "doctor"]) == 0
        out = capsys.readouterr().out
        assert "nmap" in out and "a, b" in out and "unused" not in out and "1 of 2" in out
        assert main(["tool", "doctor", "--check", "--all"]) == 0
        out = capsys.readouterr().out
        assert "7.1" in out and "does not mention --gone" in out and "missing" in out

    def test_cli_install(self, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
        assert main(["tool", "install", "bash"]) == 1
        assert "allowlist" in capsys.readouterr().err
        monkeypatch.setattr(estorides_cli_catalog, "install_tool",
                            lambda _n: SimpleNamespace(success=True, error=None))
        assert main(["tool", "install", "nmap"]) == 0
        assert "nmap: installed" in capsys.readouterr().out

    def test_web_route_checks_only_on_request(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("ESTORIDES_AUTH_TOKEN", "tok")
        from estorides_web import create_app

        app = create_app()
        asked: list[bool] = []

        def fake(_sources: Any, *, check: bool) -> dict[str, Any]:
            asked.append(check)
            return {"tools": []}

        monkeypatch.setattr("estorides_web_tools.doctor", fake)
        client = app.test_client()
        assert client.get("/api/tools/doctor").status_code == 401
        client.environ_base["HTTP_AUTHORIZATION"] = "Bearer tok"
        for url in ("/api/tools/doctor", "/api/tools/doctor?check=1"):
            assert client.get(url).status_code == 200
        assert asked == [False, True]


class TestS6ShippedPack:
    def test_every_tool_has_a_recipe_and_its_floor(self, tools: dict[str, dict[str, Any]]) -> None:
        assert len(tools) >= 38
        for name, source in tools.items():
            spec = find_tool(source["tool"]["binary"])
            assert spec is not None and recipe_available(spec.name), name
            assert spec.description, name
            if spec.contact_floor(source["tool"]["args"]) == "active":
                assert source["contact"] == "active", name

    def test_nobody_guesses_passwords(self, tools: dict[str, dict[str, Any]]) -> None:
        banned = {"hydra", "medusa", "ncrack", "patator", "john", "hashcat", "sqlmap", "msfconsole"}
        assert banned.isdisjoint(s["tool"]["binary"] for s in tools.values())

    def test_nuclei_is_polite(self, tools: dict[str, dict[str, Any]]) -> None:
        args = tools["kali_nuclei"]["tool"]["args"]
        excluded = args[args.index("-exclude-tags") + 1].split(",")
        assert {"intrusive", "dos", "fuzz", "bruteforce", "default-login"} <= set(excluded)
        assert "-ni" in args and args[args.index("-rate-limit") + 1] == "50"
