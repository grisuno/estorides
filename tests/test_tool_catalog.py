"""BDD tests for tool_catalog and tool_trust (spec/tool_catalog.md)."""
from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
import yaml

from estorides_core import system_app_sources, tool_catalog, tool_trust
from estorides_core.config import SOURCES_DIR, TOOL_RECIPES_DIR
from estorides_core.source_loader import SourceRegistry
from estorides_core.source_schema import SourceInvalid
from estorides_core.tool_catalog import ToolSpec, find_tool, is_general_purpose, read_tools, tools
from estorides_core.tool_trust import TrustRefused, trust


def source(binary: str, args: list[str], contact: str = "active", **extra: Any) -> dict[str, Any]:
    return {"name": "s", "category": "20. X", "contact": contact,
            "tool": {"binary": binary, "args": args}, **extra}


@pytest.fixture
def user(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    folder = tmp_path / "tools"
    monkeypatch.setattr(tool_catalog, "USER_TOOLS_DIR", folder)
    monkeypatch.setattr(tool_trust, "USER_TOOLS_DIR", folder)
    return folder


@pytest.fixture
def reg(tmp_path: Path, user: Path) -> SourceRegistry:
    (tmp_path / "shipped").mkdir()
    registry = SourceRegistry(tmp_path / "shipped", tmp_path / "sources")
    registry.load()
    return registry


def spec_of(binary: str) -> ToolSpec:
    spec = find_tool(binary)
    assert spec is not None
    return spec


class TestShipped:
    def test_s1_every_recipe_is_complete(self) -> None:
        files = list(TOOL_RECIPES_DIR.glob("*.yaml"))
        assert len(read_tools(TOOL_RECIPES_DIR)) == len(files)
        for path in files:
            raw = yaml.safe_load(path.read_text(encoding="utf-8"))
            assert {"description", "min_contact", "web_authorable"} <= set(raw), path.name
            assert raw["name"] == path.stem

    def test_s1_every_source_complies(self) -> None:
        reg = SourceRegistry(SOURCES_DIR)
        reg.load()
        for src in reg.catalog():
            if src["kind"] == "system_app":
                spec, args = spec_of(src["tool"]["binary"]), src["tool"]["args"]
                assert spec.refused_arg(args) is None, src["name"]
                assert not tool_catalog.below_floor(src["contact"], spec.contact_floor(args)), src["name"]

    @pytest.mark.parametrize("binary", [
        "msfconsole", "ncat", "socat", "netcat", "hydra", "medusa", "ncrack", "patator", "john",
        "hashcat", "sqlmap", "recon-ng", "smbclient", "r2",
    ])
    def test_dangerous_tools_are_not_for_the_web(self, binary: str) -> None:
        assert spec_of(binary).web_authorable is False


class TestArguments:
    @pytest.mark.parametrize(("binary", "args"), [
        ("sqlmap", ["--os-shell"]), ("sqlmap", ["--os-sh"]), ("sqlmap", ["--os_shell=x"]),
        ("tcpdump", ["-z", "cmd"]), ("tcpdump", ["-nz", "cmd"]), ("tcpdump", ["-zcmd"]),
        ("ffuf", ["--input-cmd=x"]), ("ffuf", ["-input-cmd", "x"]),
        ("nmap", ["-iR", "100"]), ("nmap", ["-iR100"]), ("nuclei", ["-code"]),
        ("nuclei", ["-turl", "x"]), ("nuclei", ["-co"]), ("sqlmap", ["--o"]), ("sqlmap", ["--os-sh=a=b"]),
        ("tcpdump", ["--z"]),
    ])
    def test_s3_forbidden_options_in_any_spelling(self, binary: str, args: list[str]) -> None:
        assert "off limits" in str(spec_of(binary).refused_arg(args))

    def test_similar_options_still_work(self) -> None:
        assert spec_of("sqlmap").refused_arg(["-o", "--output-dir=x"]) is None
        assert spec_of("tcpdump").refused_arg(["--zebra"]) is None

    def test_underscores_and_dashes_are_the_same(self) -> None:
        assert ToolSpec(name="t", forbidden_args=["--os_shell"]).refused_arg(["--os-shell"])

    @pytest.mark.parametrize("arg", [
        "~root", "/etc/passwd", "-o/etc/x", "--out=/home/me/x", "@/etc/passwd", "a,/etc/x", "../x", "-o../x",
        "{outdir}/../x", "{outdir}/..", "~/x", "--f=~/x", "file:///etc/passwd", "FILE:/etc/passwd",
        "gopher://x/", "/usr/share/../../etc/passwd", "/usr/shared", "https://e.com/,/etc/passwd",
    ])
    def test_s4_paths_outside_the_folder(self, arg: str) -> None:
        assert "outside the private folder" in str(spec_of("nmap").refused_arg([arg, "{query}"]))

    @pytest.mark.parametrize("arg", ["-{query}", "--{query}", "-o{query}", "--{query}=x"])
    def test_target_cannot_write_an_option(self, arg: str) -> None:
        assert "lets the target write an option" in str(spec_of("nmap").refused_arg([arg]))

    @pytest.mark.parametrize("args", [
        ["-sV", "--top-ports", "100", "-oX", "{outdir}/r.xml", "{query}"],
        ["-w", "/usr/share/wordlists/dirb/common.txt", "-u", "https://{query}/a/b"],
        ["--url=https://{query}/x", "--domain={query}", "--q=a={query}"], ["{query}/24"], ["-H", "Accept: text/html"],
        ["-H", "Accept: */*"], ["1..100"], ["-"], ["--"], ["-p", "1-100"], ["--script", "default,safe"],
    ])
    def test_ordinary_arguments_are_fine(self, args: list[str]) -> None:
        assert spec_of("nmap").refused_arg(args) is None

    def test_options_that_make_a_passive_tool_active(self) -> None:
        spec = spec_of("amass")
        assert spec.contact_floor(["enum", "-passive", "-d", "{query}"]) == "none"
        assert spec.contact_floor(["enum", "-brute", "-d", "{query}"]) == "active"


class TestCatalogFiles:
    def test_defaults_are_the_strictest(self) -> None:
        spec = ToolSpec(name="thing")
        assert (spec.binary, spec.min_contact, spec.web_authorable) == ("thing", "active", False)
        assert spec.version_args == ["--version"]

    def test_broken_files_are_skipped(self, user: Path) -> None:
        user.mkdir()
        for i, text in enumerate((
            "a: [", "3", "name: bash", "name: x\nbinary: /bin/x", "name: x\nmin_contact: pasive",
            "name: x\nbinary: python3.12", "name: 7", "name: x\nweb_authorable: 1",
        )):
            (user / f"f{i}.yaml").write_text(text, encoding="utf-8")
        (user / "g.yaml").write_bytes(b"\xff")
        (user / "ok.yaml").write_text("name: good_one\nbinary: good-one\n", encoding="utf-8")
        assert set(read_tools(user)) == {"good-one"}

    def test_operator_file_cannot_loosen_a_shipped_tool(self, user: Path) -> None:
        user.mkdir()
        (user / "nmap.yaml").write_text("name: nmap\nmin_contact: none\n", encoding="utf-8")
        assert spec_of("nmap").min_contact == "active"

    def test_changes_are_seen_at_once(self, user: Path) -> None:
        assert find_tool("thing") is None
        user.mkdir()
        (user / "thing.yaml").write_text("name: thing\n", encoding="utf-8")
        assert find_tool("thing") is not None
        (user / "thing.yaml").unlink()
        assert find_tool("thing") is None

    def test_override_replaces_the_list(self, user: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setattr(tool_catalog, "TOOL_ALLOWLIST_OVERRIDE", frozenset({"amass", "mine", "bash", "/x"}))
        assert set(tools()) == {"amass", "mine"}
        assert spec_of("amass").min_contact == "none"
        assert spec_of("mine") == ToolSpec(name="mine")

    @pytest.mark.parametrize("name", ["bash", "python3", "python3.13", "Perl5.40", "sudo", "g++", "nc" * 0 + "vim"])
    def test_general_purpose(self, name: str) -> None:
        assert is_general_purpose(name)

    @pytest.mark.parametrize("name", ["nmap", "enum4linux", "r2", "netcat", "x"])
    def test_tools_are_not_general_purpose(self, name: str) -> None:
        assert not is_general_purpose(name)


class TestRegistry:
    def test_s2_contact_below_the_floor(self, reg: SourceRegistry) -> None:
        data = source("nmap", ["{query}"], contact="none")
        with pytest.raises(SourceInvalid) as exc:
            reg.save(data)
        assert exc.value.issues[0].to_dict() == {
            "field": "contact", "problem": "cannot be none: nmap used this way is active",
            "fix": "Write contact: active"}
        reg.folder.put("s", data)
        reg.load()
        loaded = reg.get("s")
        assert loaded is not None and loaded["contact"] == "active"
        assert reg.problems[0]["issues"][0]["field"] == "contact"

    def test_refused_argument(self, reg: SourceRegistry) -> None:
        data = source("nmap", ["-oN", "/home/x", "{query}"])
        with pytest.raises(SourceInvalid, match="args"):
            reg.save(data)
        reg.folder.put("s", data)
        reg.load()
        assert reg.get("s") is None and reg.problems[0]["loaded"] is False

    def test_unknown_program(self, reg: SourceRegistry) -> None:
        data = source("thing", ["{query}"])
        with pytest.raises(SourceInvalid) as exc:
            reg.save(data)
        assert exc.value.issues[0].fix == "Run in a terminal: estorides tool trust thing"
        reg.folder.put("s", data)
        reg.load()
        assert reg.get("s") is not None and reg.problems[0]["loaded"] is True

    def test_a_short_list_is_not_a_problem_of_the_shipped_files(
        self, monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        monkeypatch.setattr(tool_catalog, "TOOL_ALLOWLIST_OVERRIDE", frozenset({"nmap"}))
        reg = SourceRegistry(SOURCES_DIR)
        reg.load()
        assert reg.problems == []

    @pytest.mark.parametrize("binary", ["msfconsole", "thing"])
    def test_s7_the_web_cannot_use_them(self, reg: SourceRegistry, binary: str) -> None:
        assert reg.check(source(binary, ["{query}"]), web=True).issues[0].field == "tool.binary"

    def test_a_dangerous_tool_is_possible_by_hand(self, reg: SourceRegistry) -> None:
        assert reg.save(source("hydra", ["{query}"]))["name"] == "s"


class TestExecution:
    def test_refused_right_before_running(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setattr(system_app_sources, "tool_available", lambda _b: True)
        for args, code in (
            (["-o", "/etc/x", "{query}"], "ARG_NOT_ALLOWED"), (["-iR", "{query}"], "ARG_NOT_ALLOWED"),
        ):
            assert system_app_sources.execute(source("nmap", args), "example.com").error_code == code
        unknown = system_app_sources.execute(source("thing", []), "example.com")
        assert unknown.error_code == "TOOL_NOT_ALLOWED"
        assert "estorides tool trust thing" in str(unknown.error_message)


class TestTrust:
    @pytest.fixture
    def program(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, user: Path) -> Path:
        folder = tmp_path / "bin"
        folder.mkdir()
        path = folder / "My-Tool"
        path.write_text("#!/bin/sh\necho found $1\n", encoding="utf-8")
        path.chmod(0o755)
        folder.chmod(0o755)
        monkeypatch.setenv("PATH", f"{folder}:/usr/bin:/bin")
        return path

    def test_s5_a_trusted_program_works(self, program: Path, reg: SourceRegistry) -> None:
        spec = trust("My-Tool", description="mine", min_contact="none")
        assert spec.web_authorable and spec.name == "my_tool"
        assert spec_of("My-Tool").description == "mine"
        saved = reg.save(source("My-Tool", ["{query}"], contact="none"), web=True)
        result = system_app_sources.execute(saved, "example.com")
        assert result.stdout == "found example.com\n"

    def test_default_contact_is_active(self, program: Path) -> None:
        assert trust("My-Tool").min_contact == "active"

    def test_s6_refusals(self, program: Path, user: Path) -> None:
        (program.parent / "harmless").symlink_to("/bin/sh")
        for name, reason in (
            ("bash", "any command"), ("harmless", "any command"), ("/bin/ls", "without a path"),
            ("nmap", "already"), ("no-such-thing", "not installed"),
        ):
            with pytest.raises(TrustRefused, match=reason):
                trust(name)
        with pytest.raises(TrustRefused, match="not valid"):
            trust("My-Tool", min_contact="pasive")
        assert not user.exists()

    @pytest.mark.parametrize("target", ["file", "folder"])
    def test_s6_others_could_change_it(self, program: Path, target: str) -> None:
        (program if target == "file" else program.parent).chmod(0o777)
        with pytest.raises(TrustRefused, match="other users"):
            trust("My-Tool")

    def test_cli(self, program: Path, capsys: pytest.CaptureFixture[str]) -> None:
        from estorides_cli import main
        assert main(["tool", "trust", "My-Tool", "--contact", "none"]) == 0
        assert main(["tool", "trust", "bash"]) == 1
        assert "refused: bash" in capsys.readouterr().err
        assert main(["tool", "list"]) == 0
        out = capsys.readouterr().out
        assert "My-Tool" in out and "Port and service scanner." in out
