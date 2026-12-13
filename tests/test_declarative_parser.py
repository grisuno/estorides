"""BDD tests for estorides_core.declarative_parser (spec/declarative_parser.md)."""
from __future__ import annotations

import time
import uuid
from pathlib import Path
from typing import Any

import pytest
import yaml
from pydantic import ValidationError

from estorides_core import declarative_parser as dp
from estorides_core.config import SOURCES_DIR
from estorides_core.declarative_parser import ParseSpec, parse, parser_for
from estorides_core.reliability_scoring import reliability_from_name, source_type_from_name
from estorides_core.source_loader import SourceRegistry

NMAP = """<?xml version="1.0"?><!DOCTYPE nmaprun>
<nmaprun><host><address addr="192.0.2.7" addrtype="ipv4"/><ports>
<port protocol="tcp" portid="22"><state state="open"/><service name="ssh" product="OpenSSH"/></port>
<port protocol="tcp" portid="80"><state state="open"/><service name="http"/></port>
</ports></host><host><address addr="192.0.2.8" addrtype="ipv4"/></host></nmaprun>"""


def run(payload: Any, **spec: Any) -> list[Any]:
    return parse(ParseSpec(**spec), payload)


class TestFormats:
    def test_s1_nmap_xml(self) -> None:
        assert run(NMAP, format="xml", each=".//host", fields={
            "ipv4": "address/@addr", "ports": "ports/port/@portid",
            "services": "ports/port/service/@name",
        }) == [{"ipv4": "192.0.2.7", "ports": ["22", "80"], "services": ["ssh", "http"]},
               {"ipv4": "192.0.2.8"}]

    def test_xml_attributes_text_and_root(self) -> None:
        assert run(NMAP, format="xml", each=".//service")[0] == {"name": "ssh", "product": "OpenSSH"}
        assert run("<a k='v'> x <b>y</b></a>", format="xml", fields={"k": "@k", "t": ".", "b": "b"}) == [
            {"k": "v", "t": "x y", "b": "y"}]
        assert run("<a k='v'>t</a>", format="xml") == [{"k": "v", "text": "t"}]

    def test_s2_lines(self) -> None:
        text = "banner\n [+] GitHub: x \n\n[-] no\n[+][+] two"
        assert run(text, format="lines", match=r"^\[\+\]", strip=["[+]"]) == ["GitHub: x", "[+] two"]
        assert run(text, format="lines") == ["banner", "[+] GitHub: x", "[-] no", "[+][+] two"]

    def test_regex_gives_every_match_of_a_line(self) -> None:
        assert run("a@x.com b@y.org\nnone\nc@z.net", format="regex",
                   match=r"(?P<email>(?P<user>\w+)@\S+)(?P<never>Q)?") == [
            {"email": "a@x.com", "user": "a"}, {"email": "b@y.org", "user": "b"},
            {"email": "c@z.net", "user": "c"}]

    def test_s3_json_object_by_key(self) -> None:
        data = '{"GitHub": {"url": "u", "n": {"x": [1, 2]}}, "Other": {"url": ""}}'
        assert run(data, format="json", each="*", fields={
            "site": "$key", "url": "url", "first": "n.x.0", "all": "n.x.*"}, require=["url"]) == [
            {"site": "GitHub", "url": "u", "first": 1, "all": [1, 2]}]

    @pytest.mark.parametrize(("payload", "each", "expected"), [
        ('[{"a": 1}, {"a": 2}]', None, [{"a": 1}, {"a": 2}]),
        ('{"a": 1}', None, [{"a": 1}]),
        ('{"r": [{"a": 1}]}', "r.*", [{"a": 1}]),
        ('{"r": [{"a": 1}]}', "r", [[{"a": 1}]]),
        ('[[1], [2]]', "*.*", [1, 2]),
        ('[1]', "5", []), ('{"a": 1}', "a.b", []), ('[1]', "x", []), ('3', "*", []),
    ])
    def test_json_paths(self, payload: str, each: str | None, expected: list[Any]) -> None:
        assert run(payload, format="json", each=each) == expected

    @pytest.mark.parametrize("text", [
        'log line\n{"a": 1}', 'x [info {"a": 1}'.replace("[info ", ""), '{"a": 1} trailing', '{"a": 1}',
    ])
    def test_json_with_log_noise(self, text: str) -> None:
        assert run(text, format="json") == [{"a": 1}]

    @pytest.mark.parametrize(("text", "expected"), [
        ('x {"a": {"b": 1}}', [{"a": {"b": 1}}]), ("x [[1]]", [[1]]), ("x [1]", [1]), ('[0] {"a": 1', [0]),
    ])
    def test_json_starts_at_the_first_bracket(self, text: str, expected: list[Any]) -> None:
        assert run(text, format="json") == expected

    def test_paths_that_do_not_fit_one_record_do_not_lose_the_others(self) -> None:
        data = [{"a": 5}, {"a": "b7"}, {"a": [1]}, {"a": {"b": 2}}]
        assert run(data, format="json", fields={"v": "a.b"}) == [{"v": 2}]
        assert run([*data, {"a": [1, 3]}], format="json", fields={"v": "a.1"}) == [{"v": 3}]
        assert run(data, format="json", fields={"v": "a.*"}) == [{"v": 1}, {"v": 2}]
        assert run([{"a": {"b": 1}, "c": ["x"]}], format="json", fields={
            "k": "a.b.$key", "i": "c.0.$key", "j": "c.*.$key"}) == [{"k": "b", "i": "0", "j": "0"}]
        assert run({"s": {"a": 1}}, format="json", each="*", fields={"k": "$key", "n": "$key.a"}) == [{"k": "s"}]
        assert run([{"a": ["", 1, None]}], format="json", fields={"v": "a.*"}) == [{"v": 1}]

    def test_xml_conditions_and_attributes(self) -> None:
        text = "<r><a k='1' v='x'/><a k='2' v='y'>t</a><a v='z'/></r>"
        assert run(text, format="xml", fields={
            "one": "a[@k='1']/@v", "text": "a[@k='2']", "keys": "a/@k"}) == [
            {"one": "x", "text": "t", "keys": ["1", "2"]}]
        assert run("<r><a>x<b>y</b></a></r>", format="xml", each="a") == [{"text": "xy"}]
        assert run("<r><a/></r>", format="xml", each="a") == []

    def test_a_line_is_kept_once(self) -> None:
        assert run("a a a", format="lines", match="a") == ["a a a"]

    def test_json_already_parsed_or_wrapped(self) -> None:
        assert run({"a": 1}, format="json") == [{"a": 1}]
        assert run([{"a": 1}], format="json") == [{"a": 1}]
        assert run({"raw_text": "x\ny"}, format="lines") == ["x", "y"]

    def test_jsonl(self) -> None:
        text = '{"host": "a", "x": 1}\nnoise\n\n{"host": "b"}\n[{"host": "c"}]'
        assert run(text, format="jsonl", fields={"domain": "host"}) == [
            {"domain": "a"}, {"domain": "b"}, {"domain": "c"}]

    def test_csv(self) -> None:
        assert run("name,ip\na,192.0.2.1\nb\n", format="csv") == [{"name": "a", "ip": "192.0.2.1"}, {"name": "b"}]
        assert run("a;1\nb;2", format="csv", delimiter=";", header=False, fields={"n": "0"}) == [
            {"n": "a"}, {"n": "b"}]

    def test_empty_records_are_dropped(self) -> None:
        assert run('[{}, {"a": null}, {"a": 0}]', format="json") == [{"a": 0}]
        assert run('[{"a": 1}]', format="json", fields={"b": "nope"}) == []


class TestSafety:
    @pytest.mark.parametrize("fmt", ["json", "jsonl", "xml", "csv"])
    @pytest.mark.parametrize("payload", ["", "plain text", "<a", "{", "\x00", None, 7, b"x", {"raw_text": 3}])
    def test_s4_unexpected_output(self, fmt: str, payload: Any) -> None:
        assert isinstance(run(payload, format=fmt), list)

    def test_text_without_json_or_xml_gives_nothing(self) -> None:
        assert run("plain text", format="json") == [] == run("plain text", format="xml")

    def test_s5_slow_pattern_ends(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setattr(dp, "BUDGET_S", 0.3)
        start = time.monotonic()
        text = "good aa\n" + ("a" * 3000 + "b\n") * 50 + "aa"
        assert run(text, format="lines", match="(a+)+$") == ["good aa"]
        assert run(text, format="regex", match="(?P<x>(a+)+)$") == [{"x": "aa"}]
        assert time.monotonic() - start < 3

    def test_s6_xml_entities(self) -> None:
        bomb = '<!DOCTYPE x [<!ENTITY a "b"><!ENTITY c SYSTEM "file:///etc/passwd">]><x>&a;&c;</x>'
        assert run(bomb, format="xml") == []

    def test_limits(self, monkeypatch: pytest.MonkeyPatch) -> None:
        assert len(run("x\n" * 6000, format="lines")) == 5000
        assert len(run("y" * 9000, format="lines")[0]) == 4096

    def test_a_break_in_the_middle_keeps_what_was_read(self) -> None:
        assert run('a,b\n1,2\n"' + "x" * 200_000, format="csv") == [{"a": "1", "b": "2"}]


class TestSpecProblems:
    @pytest.mark.parametrize(("spec", "field", "words"), [
        ({"format": "lines", "match": "[+]("}, "match", "is not a valid regular expression"),
        ({"format": "regex", "match": "x"}, "match", "has no named group"),
        ({"format": "regex"}, "match", "has no named group"),
        ({"format": "lines", "each": "x"}, "each", "is not used by the format lines"),
        ({"format": "json", "match": "x"}, "match", "is not used by the format json"),
        ({"format": "json", "delimiter": ";"}, "delimiter", "is not used by the format json"),
        ({"format": "json", "header": False}, "header", "is not used by the format json"),
        ({"format": "lines", "require": ["a"]}, "require", "is not used by the format lines"),
        ({"format": "regex", "match": "(?P<a>x)", "fields": {"a": "b"}}, "fields", "is not used"),
        ({"format": "csv", "strip": ["a"]}, "strip", "is not used by the format csv"),
        ({"format": "xml", "each": "//["}, "each", "is not a path ElementTree understands"),
        ({"format": "xml", "fields": {"a": "b[["}}, "fields", "is not a path ElementTree understands"),
        ({"format": "xml", "each": "/abs"}, "each", "is not a path ElementTree understands"),
    ])
    def test_explained_before_running(self, spec: dict[str, Any], field: str, words: str) -> None:
        with pytest.raises(ValidationError) as exc:
            ParseSpec(**spec)
        (error,) = exc.value.errors()
        assert error["loc"] == (field,)
        assert words in error["msg"] and error["ctx"]["fix"].endswith((".", "address", ")"))


class TestWiring:
    def test_block_wins_over_the_default_reader(self) -> None:
        assert parser_for({"parse": {"format": "lines", "match": "a"}, "parser": "raw_text"})("a\nb") == ["a"]
        assert parser_for({"parser": "text_lines", "parse": None})("a\nb") == ["a", "b"]
        assert parser_for({})({"raw_text": "a"}) == "a"

    def test_s8_ratings_come_from_the_yaml(self, tmp_path: Path) -> None:
        name = f"rated_{uuid.uuid4().hex}"
        assert reliability_from_name(name).value == "C"
        (tmp_path / "a.yaml").write_text(yaml.safe_dump({
            "name": name, "category": "x", "reliability": "A", "source_type": "primary",
            "tool": {"url": "https://e.com"}}), encoding="utf-8")
        SourceRegistry(tmp_path).load()
        assert reliability_from_name(name.upper()).value == "A"
        assert source_type_from_name(name).value == "primary"

    def test_undeclared_sources_keep_the_curated_rating(self) -> None:
        SourceRegistry(SOURCES_DIR).load()
        assert reliability_from_name("rdap_domain").value == "A"
        assert source_type_from_name("rdap_domain").value == "primary"
        assert (reliability_from_name("kali_dnsrecon").value, source_type_from_name("kali_dnsrecon").value) == (
            "B", "primary")


class TestShippedTools:
    """S7: what the Python parsers kept and dropped, now read from the YAML."""

    CASES = {
        "kali_sherlock": ("[*] Checking\n[+] GitHub: https://github.com/x\n[-] no", ["GitHub: https://github.com/x"]),
        "kali_holehe": ("[+] github.com\n[-] x.com", ["github.com"]),
        "kali_sublist3r": ("banner text\na.example.com\n-bad.com", ["a.example.com"]),
        "kali_dnsrecon": ("[*] std\n  A example.com 192.0.2.1\n\tMX mail.example.com", [
            "A example.com 192.0.2.1", "MX mail.example.com"]),
        "kali_dnsenum": ("www.example.com. 192.0.2.1\nexample.com. 60 IN NS ns1.example.com.\nnoise", [
            "www.example.com. 192.0.2.1", "example.com. 60 IN NS ns1.example.com."]),
        "kali_fierce": ("NS: x\nFound: a.example.com. (192.0.2.1)", ["Found: a.example.com. (192.0.2.1)"]),
        "kali_theharvester": ("*** \na@example.com\nwww.example.com\nnot this", ["a@example.com", "www.example.com"]),
        "kali_whatweb": ("ERROR x\nhttp://example.com [200 OK]", ["http://example.com [200 OK]"]),
        "kali_phoneinfoga": ("Results for local\nCountry: US\nURL: https://google.com", ["Country: US"]),
        "kali_maigret": ('{"GitHub": {"url_user": "https://github.com/x"}, "B": {}}', [
            {"site": "GitHub", "url": "https://github.com/x"}]),
    }

    @pytest.mark.parametrize("name", sorted(CASES))
    def test_s7_realistic_output(self, name: str) -> None:
        reg = SourceRegistry(SOURCES_DIR)
        reg.load()
        source = {s["name"]: s for s in reg.catalog()}[name]
        output, expected = self.CASES[name]
        assert parser_for(source)(output) == expected

    def test_every_tool_declares_its_rating(self) -> None:
        reg = SourceRegistry(SOURCES_DIR)
        reg.load()
        for source in reg.catalog():
            if source["kind"] == "system_app":
                assert source["parse"] and source["reliability"] and source["source_type"], source["name"]
