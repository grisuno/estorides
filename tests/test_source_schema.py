"""BDD tests for estorides_core.source_schema (spec/source_schema.md)."""
from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
import yaml

from estorides_core.config import SOURCES_DIR
from estorides_core.entity_extraction import _QUERY_TYPE_PATTERNS, detect_query_type
from estorides_core.orchestrator import _QUERY_TYPE_EXPANSION
from estorides_core.source_loader import SourceRegistry
from estorides_core.source_schema import (
    SELECTOR_TYPES,
    SourceInvalid,
    check_source,
    compact_source,
    repair_source,
    source_json_schema,
)


def http(**extra: Any) -> dict[str, Any]:
    return {"name": "my_source", "category": "01. DNS",
            "tool": {"url": "https://example.com/{query}"}, **extra}


def tool(**extra: Any) -> dict[str, Any]:
    return {"name": "my_tool", "category": "20. Tools",
            "tool": {"binary": "sherlock", "args": ["{query}"], **extra}}


def fields(raw: object) -> list[str]:
    return [i.field for i in check_source(raw).issues]


class TestValid:
    def test_s1_minimal_http_source(self) -> None:
        check = check_source(http())
        assert check.issues == ()
        assert check.source == {
            "name": "my_source", "description": "", "category": "01. DNS", "os": "any",
            "kind": "http_api", "enabled": True, "requires_key": False, "key_env": None,
            "contact": "none", "logs_queries": False, "parser": "raw_text",
            "parse": None, "on_request": False, "reliability": None, "source_type": None,
            "entity_hints": [], "applies_to": ["any"], "pagination": {},
            "tool": {"url": "https://example.com/{query}", "method": "GET"},
        }

    def test_s2_minimal_system_tool(self) -> None:
        check = check_source(tool())
        assert check.source is not None
        assert check.source["kind"] == "system_app"
        assert check.source["tool"] == {
            "binary": "sherlock", "args": ["{query}"], "timeout": 300}

    def test_comma_separated_lists_are_accepted(self) -> None:
        check = check_source(http(applies_to="domain, ipv4", entity_hints="email"))
        assert check.source is not None
        assert check.source["applies_to"] == ["domain", "ipv4"]
        assert check.source["entity_hints"] == ["email"]

    def test_blank_fields_mean_not_set(self) -> None:
        raw = http(description=None, tool={"url": "https://e.com", "params": None})
        assert check_source(raw).source is not None

    def test_pagination_keeps_only_what_was_written(self) -> None:
        check = check_source(http(pagination={"strategy": "page", "page_size": 20}))
        assert check.source is not None
        assert check.source["pagination"] == {"strategy": "page", "page_size": 20}

    def test_json_schema_describes_the_fields(self) -> None:
        schema = source_json_schema()
        assert {"name", "tool", "contact", "applies_to"} <= set(schema["properties"])
        assert schema["properties"]["tool"]["description"]
        assert schema["additionalProperties"] is False


    def test_compact_form_drops_defaults_and_round_trips(self) -> None:
        source = check_source({**tool(), "description": "d", "contact": "active"}).source
        assert source is not None
        compact = compact_source(source)
        assert compact == {
            "name": "my_tool", "category": "20. Tools", "kind": "system_app", "enabled": True,
            "contact": "active", "applies_to": ["any"], "description": "d", "tool": source["tool"]}
        http_source = check_source(http()).source
        assert http_source is not None
        assert {"kind", "contact"} <= set(compact_source(http_source))
        assert check_source(compact).source == source

    def test_every_detected_type_can_be_declared(self) -> None:
        types = {name for name, _ in _QUERY_TYPE_PATTERNS} | {
            detect_query_type(q) for q in ("a b", "a.com", "bob", "+34600000000", "00:11:22:33:44:55")}
        for key, values in _QUERY_TYPE_EXPANSION.items():
            types |= {key} | values
        assert types <= SELECTOR_TYPES


class TestProblems:
    def test_s3_typo_in_a_field_name(self) -> None:
        check = check_source(http(conatct="none"))
        assert check.source is None
        (issue,) = check.issues
        assert issue.field == "conatct"
        assert "contact" in issue.fix
        assert set(issue.to_dict()) == {"field", "problem", "fix"}

    @pytest.mark.parametrize(("raw", "field"), [
        (http(name=""), "name"),
        (http(name="Has Space"), "name"),
        (http(name="../x"), "name"),
        (http(contact="pasive"), "contact"),
        (http(parser="no_such_parser"), "parser"),
        (http(os="beos"), "os"),
        (http(applies_to=["domian"]), "applies_to"),
        (http(applies_to=[]), "applies_to"),
        (http(applies_to=7), "applies_to"),
        (http(requires_key=True), "key_env"),
        (http(key_env="AWS_SECRET_ACCESS_KEY"), "key_env"),
        (http(enabled="yes"), "enabled"),
        (http(kind="system_app"), "kind"),
        (http(tool={"url": "ftp://example.com/{query}"}), "tool.url"),
        (http(tool={"url": "https://{bucket}.example.com"}), "tool.url"),
        (http(tool={"url": "https://e.com", "params": {"q": "{qurey}"}}), "tool.params.q"),
        (http(tool={"url": "https://e.com", "method": "PATCH"}), "tool.method"),
        (http(tool={"url": "https://e.com/{lat}"}), "applies_to"),
        (http(tool={"url": "https://e.com", "params": {"x": "{lon}"}}, applies_to=["coordinates", "ipv4"]), "applies_to"),
        (tool(report_args=["list"]), "tool.report_args"),
        (tool(report_args=["{query}", "a;b"]), "tool.report_args"),
        (tool(report_args=["{query}", "{x}"]), "tool.report_args"),
        (http(tool={"url": "https://e.com", "binary": "nmap"}), "tool"),
        (http(tool={}), "tool"),
        (http(tool=None), "tool"),
        (http(pagination={"strategy": "guess"}), "pagination.strategy"),
        (http(reliability="Z"), "reliability"),
        (http(source_type="best"), "source_type"),
        (http(parse={"format": "yaml"}), "parse.format"),
        (http(parse={"format": "lines", "macth": "x"}), "parse.macth"),
        (http(parse={"format": "lines"}, parser="text_lines"), "parse"),
        (tool(args=["{query}", 42]), "tool.args"),
        (tool(args="{query}"), "tool.args"),
        (tool(args=["-d", "example.com"]), "tool.args"),
        (tool(args=["{query}", "a;b"]), "tool.args"),
        (tool(binary="/bin/sh"), "tool.binary"),
        (tool(output_file="/etc/passwd"), "tool.output_file"),
        (tool(output_file="{outdir}/../x"), "tool.output_file"),
        (tool(timeout=0), "tool.timeout"),
        (tool(timeout=99999), "tool.timeout"),
        (tool(method="GET"), "tool"),
    ])
    def test_each_mistake_names_its_field(self, raw: dict[str, Any], field: str) -> None:
        check = check_source(raw)
        assert check.source is None
        assert [i.field for i in check.issues] == [field]
        assert all(i.problem and i.fix for i in check.issues)

    @pytest.mark.parametrize(("raw", "problem", "fix"), [
        (http(contact="actve"), "unknown value 'actve'", "Did you mean 'active'?"),
        (http(contact="?"), "unknown value '?'", "Use one of: active, broker, none"),
        (http(parser="???"), "unknown value '???'", "See the list of known names."),
        (http(contct="none"), "is not a known field", "Did you mean 'contact'?"),
        (http(pagination={"strategy": "page", "max_page": 2}), "is not a known field",
         "Did you mean 'max_pages'?"),
        (http(tool={"url": "https://e.com", "parms": {}}), "is not a known field",
         "Did you mean 'params'?"),
        (http(tool={"url": "https://e.com/{qurey}"}), "unknown placeholder '{qurey}'",
         "Use one of: {api_key}, {google_api_key}, {lat}, {lon}, {query}, {twitch_access_token}, "
         "{twitch_client_id}, {twitter_bearer_token}"),
        (http(tool={"url": "https://e.com", "params": {"q": {}}}), "must be text or a number",
         "Write a single value, in quotes if it is text."),
        (http(pagination={"max_pages": 0}), "is not valid",
         "Input should be greater than or equal to 1"),
        (http(**{"a b" * 40: 1}), "is not a known field", None),
    ])
    def test_the_words_the_user_reads(self, raw: dict[str, Any], problem: str, fix: str | None) -> None:
        (issue,) = check_source(raw).issues
        assert issue.problem == problem
        assert len(issue.field) < 70
        if fix is not None:
            assert issue.fix == fix

    def test_an_odd_key_is_reported_on_the_file(self) -> None:
        issues = check_source({**http(), 3: "x"}).issues
        assert [(i.field, i.problem) for i in issues] == [("(file)", "is not valid")]

    def test_the_exception_carries_every_problem(self) -> None:
        error = SourceInvalid(check_source({"category": "x"}).issues)
        assert str(error) == "name: is missing; tool: is missing"

    @pytest.mark.parametrize("raw", [None, 3, "text", [], [1]])
    def test_not_a_mapping(self, raw: object) -> None:
        assert fields(raw) == ["(file)"]

    def test_missing_name_and_tool_are_both_reported(self) -> None:
        assert fields({"description": "x"}) == ["name", "category", "tool"]

    def test_hostile_value_is_capped(self) -> None:
        (issue,) = check_source(http(contact="A" * 5000 + "\x1b[31m")).issues
        assert len(issue.problem) < 200
        assert "\x1b" not in issue.problem


class TestRepair:
    def test_a_valid_source_is_untouched(self) -> None:
        assert repair_source(http()) == check_source(http())

    @pytest.mark.parametrize(("raw", "path", "value"), [
        (http(contact="pasive"), ("contact",), "active"),
        (http(parser="no_such_parser"), ("parser",), "raw_text"),
        (http(kind="weasel"), ("kind",), "http_api"),
        (tool(args=["{query}", 42]), ("tool", "args"), []),
        (http(reliability="Z"), ("reliability",), None),
        (http(parse={"format": "yaml"}), ("parse",), None),
    ])
    def test_s4_safe_values(self, raw: dict[str, Any], path: tuple[str, ...], value: object) -> None:
        check = repair_source(raw)
        node: Any = check.source
        for key in path:
            node = node[key]
        assert node == value
        assert len(check.issues) == 1 and check.issues[0].field.startswith(".".join(path))

    def test_unknown_field_is_dropped(self) -> None:
        check = repair_source(http(timeuot=3, tool={"url": "https://e.com", "colour": "red"}))
        assert check.source is not None
        assert check.source["contact"] == "none"
        assert "timeuot" not in check.source and "colour" not in check.source["tool"]
        assert len(check.issues) == 2

    def test_misspelt_contact_fails_closed(self) -> None:
        check = repair_source(http(conatct="active"))
        assert check.source is not None and check.source["contact"] == "active"

    def test_missing_category_gets_a_default(self) -> None:
        raw = http()
        del raw["category"]
        check = repair_source(raw)
        assert check.source is not None and check.source["category"] == "00. Misc"

    def test_output_file_outside_is_dropped(self) -> None:
        check = repair_source(tool(output_file="/etc/passwd"))
        assert check.source is not None and "output_file" not in check.source["tool"]

    def test_input_is_not_modified(self) -> None:
        raw = tool(args=[1])
        repair_source(raw)
        assert raw["tool"]["args"] == [1]

    @pytest.mark.parametrize("raw", [
        http(name=""), http(tool={}), http(requires_key=True), http(applies_to=["domian"]), None,
    ])
    def test_the_rest_is_rejected(self, raw: object) -> None:
        check = repair_source(raw)
        assert check.source is None and check.issues


class TestShippedCatalog:
    def test_s5_every_yaml_is_clean(self) -> None:
        reg = SourceRegistry(SOURCES_DIR)
        reg.load()
        assert reg.problems == []
        assert len(reg.catalog()) == len(list(SOURCES_DIR.rglob("*.yaml")))


class TestRegistry:
    def _write(self, base: Path, name: str, raw: object) -> None:
        (base / f"{name}.yaml").write_text(yaml.safe_dump(raw), encoding="utf-8")

    def test_s6_broken_files_are_listed(self, tmp_path: Path) -> None:
        self._write(tmp_path, "good", http())
        self._write(tmp_path, "typo", http(name="typo", contact="pasive"))
        self._write(tmp_path, "bad", http(name="bad", tool={}))
        (tmp_path / "syntax.yaml").write_text("a: [", encoding="utf-8")
        reg = SourceRegistry(tmp_path)
        reg.load()
        assert reg.names() == ["my_source", "typo"]
        found = {(p["file"], p["name"], p["loaded"]) for p in reg.problems}
        assert found == {("typo.yaml", "typo", True), ("bad.yaml", "bad", False),
                         ("syntax.yaml", "", False)}
        assert all(p["issues"][0]["fix"] for p in reg.problems)

    @pytest.mark.parametrize("text", [b"a: &a [*a]", b"a: " + b"9" * 9000, b"a: \xff", b"[" * 5000])
    def test_hostile_files_do_not_abort_the_load(self, tmp_path: Path, text: bytes) -> None:
        (tmp_path / "evil.yaml").write_bytes(text)
        self._write(tmp_path, "good", http())
        reg = SourceRegistry(tmp_path)
        reg.load()
        assert reg.names() == ["my_source"]
        assert [p["file"] for p in reg.problems] == ["evil.yaml"]

    def test_syntax_error_points_at_the_line(self, tmp_path: Path) -> None:
        (tmp_path / "a.yaml").write_text("name: x\ntool: [\n", encoding="utf-8")
        reg = SourceRegistry(tmp_path)
        reg.load()
        assert "line" in reg.problems[0]["issues"][0]["problem"]

    def test_repeated_name_is_reported(self, tmp_path: Path) -> None:
        self._write(tmp_path, "a", http(category="01. A"))
        self._write(tmp_path, "b", http(category="02. B"))
        reg = SourceRegistry(tmp_path)
        reg.load()
        assert reg.categories() == ["02. B"]
        assert [(p["file"], p["issues"][0]["field"]) for p in reg.problems] == [("b.yaml", "name")]

    def test_s7_disabled_source_stays_visible(self, tmp_path: Path) -> None:
        self._write(tmp_path, "off", http(enabled=False))
        reg = SourceRegistry(tmp_path)
        reg.load()
        assert reg.all() == [] and reg.get("my_source") is None
        assert [(s["name"], s["enabled"]) for s in reg.catalog()] == [("my_source", False)]

    def test_enabled_wins_over_a_disabled_duplicate(self, tmp_path: Path) -> None:
        self._write(tmp_path, "a", http())
        self._write(tmp_path, "b", http(enabled=False))
        reg = SourceRegistry(tmp_path)
        reg.load()
        assert reg.names() == ["my_source"]
        assert [s["enabled"] for s in reg.catalog()] == [True]
