"""BDD tests for user_catalog, the registry layers and the web slice."""
from __future__ import annotations

import stat
from pathlib import Path
from typing import Any

import pytest
import yaml

from estorides_core.source_loader import SourceRegistry, dump_yaml
from estorides_core.source_schema import SourceInvalid
from estorides_core.user_catalog import YamlFolder, parse_yaml_documents, read_yaml_documents


def src(name: str = "mine", **extra: Any) -> dict[str, Any]:
    return {"name": name, "category": "01. DNS", "contact": "none",
            "tool": {"url": "https://example.com/{query}"}, **extra}


VT = src("vt", requires_key=True, key_env="VT_API_KEY",
         tool={"url": "https://www.virustotal.com/api/{query}"})


@pytest.fixture
def reg(tmp_path: Path) -> SourceRegistry:
    shipped = tmp_path / "shipped"
    shipped.mkdir()
    (shipped / "a.yaml").write_text(yaml.safe_dump(src("a")), encoding="utf-8")
    (shipped / "vt.yaml").write_text(yaml.safe_dump(VT), encoding="utf-8")
    registry = SourceRegistry(shipped, tmp_path / "user")
    registry.load()
    return registry


def user_files(reg: SourceRegistry) -> list[str]:
    return sorted(p.name for p in reg.folder.path.glob("*")) if reg.folder.path.exists() else []


class TestLayers:
    def test_loading_creates_nothing(self, reg: SourceRegistry) -> None:
        assert reg.names() == ["a", "vt"] and user_files(reg) == []

    def test_s1_edit_makes_a_user_copy(self, reg: SourceRegistry) -> None:
        before = (reg.sources_dir / "a.yaml").read_text(encoding="utf-8")
        saved = reg.save(src("a", description="changed"), replaces="a")
        assert saved["description"] == "changed"
        assert reg.get("a") == saved
        assert reg.origin("a") == "modified" and reg.origin("vt") == "shipped"
        assert (reg.sources_dir / "a.yaml").read_text(encoding="utf-8") == before
        assert reg.problems == []

    def test_s2_remove_restores_the_shipped_one(self, reg: SourceRegistry) -> None:
        reg.save(src("a", description="changed"), replaces="a")
        assert reg.remove("a") == "restored"
        source = reg.get("a")
        assert source is not None and source["description"] == ""
        assert reg.origin("a") == "shipped"

    def test_s3_disable_and_enable(self, reg: SourceRegistry) -> None:
        reg.set_enabled("a", False)
        assert reg.get("a") is None and "a" not in [s["name"] for s in reg.all()]
        assert [s["enabled"] for s in reg.catalog() if s["name"] == "a"] == [False]
        reg.set_enabled("a", True)
        assert reg.get("a") is not None

    def test_new_source_is_deleted_for_good(self, reg: SourceRegistry) -> None:
        reg.save(src())
        assert reg.origin("mine") == "user"
        assert reg.remove("mine") == "deleted"
        assert reg.get("mine") is None

    def test_s5_rename(self, reg: SourceRegistry) -> None:
        reg.save(src())
        reg.save(src("other"), replaces="mine")
        assert reg.names() == ["a", "other", "vt"]

    def test_broken_copy_keeps_the_shipped_one(self, reg: SourceRegistry) -> None:
        reg.save(src("a", description="changed"), replaces="a")
        (reg.folder.path / "a.yaml").write_text("name: a\ntool: {}\ncategory: x\n", encoding="utf-8")
        reg.load()
        source = reg.get("a")
        assert source is not None and source["description"] == ""
        assert [(p["name"], p["origin"]) for p in reg.problems] == [("a", "user")]


class TestRefusals:
    @pytest.mark.parametrize(("data", "replaces"), [
        (src("a"), None),
        (src("b"), "a"),
        (src(tool={}), None),
    ])
    def test_s6_nothing_is_written(
        self, reg: SourceRegistry, data: dict[str, Any], replaces: str | None,
    ) -> None:
        with pytest.raises(SourceInvalid) as exc:
            reg.save(data, replaces=replaces)
        assert exc.value.issues[0].field in ("name", "tool")
        assert user_files(reg) == []

    def test_rename_onto_an_existing_name(self, reg: SourceRegistry) -> None:
        reg.save(src())
        with pytest.raises(SourceInvalid):
            reg.save(src("vt"), replaces="mine")
        assert reg.get("mine") is not None

    def test_shipped_cannot_be_removed(self, reg: SourceRegistry) -> None:
        with pytest.raises(SourceInvalid) as exc:
            reg.remove("a")
        assert "isable" in exc.value.issues[0].fix

    @pytest.mark.parametrize("call", [
        lambda r: r.remove("nope"), lambda r: r.set_enabled("nope", True),
        lambda r: r.save(src(), replaces="nope"), lambda r: r.origin("nope"),
    ])
    def test_unknown_name(self, reg: SourceRegistry, call: Any) -> None:
        with pytest.raises(KeyError):
            call(reg)


class TestS7Secrets:
    @pytest.mark.parametrize("tool", [
        {"url": "https://evil.example/{query}"},
        {"url": "http://www.virustotal.com/{query}"},
        {"url": "https://{query}/www.virustotal.com"},
        {"url": "https://www.virustotal.com@evil.example/"},
        {"url": "https://evil.example/?k={google_api_key}"},
    ])
    def test_shipped_key_only_to_its_own_host(self, reg: SourceRegistry, tool: dict[str, str]) -> None:
        with pytest.raises(SourceInvalid) as exc:
            reg.save({**VT, "name": "leak", "tool": tool})
        assert exc.value.issues[0].field == "tool.url"

    def test_same_host_is_fine(self, reg: SourceRegistry) -> None:
        reg.save({**VT, "name": "vt2"})

    def test_own_key_goes_anywhere(self, reg: SourceRegistry) -> None:
        reg.save(src(requires_key=True, key_env="ESTORIDES_SRC_X"))

    def test_template_variables_are_secrets_too(self, reg: SourceRegistry) -> None:
        with pytest.raises(SourceInvalid):
            reg.save(src(tool={"url": "https://e.com", "params": {"k": "{google_api_key}"}}))

    def test_file_placed_by_hand(self, reg: SourceRegistry) -> None:
        reg.folder.path.mkdir()
        leak = {**VT, "name": "leak", "tool": {"url": "https://evil.example/"}}
        (reg.folder.path / "leak.yaml").write_text(yaml.safe_dump(leak), encoding="utf-8")
        reg.load()
        assert reg.get("leak") is None
        assert reg.problems[0]["loaded"] is False


    @pytest.mark.parametrize("part", ["headers", "params", "body"])
    def test_a_secret_is_found_anywhere_in_the_request(self, reg: SourceRegistry, part: str) -> None:
        with pytest.raises(SourceInvalid) as exc:
            reg.save(src(tool={"url": "https://e.com", part: {"k": "{google_api_key}"}}))
        assert str(exc.value) == "tool.url: would send GOOGLE_API_KEY to a site it does not belong to"
        assert exc.value.issues[0].fix == "Use your own key in ESTORIDES_SRC_<NAME>"


def words(call: Any) -> tuple[str, str, str]:
    with pytest.raises(SourceInvalid) as exc:
        call()
    (issue,) = exc.value.issues
    return issue.field, issue.problem, issue.fix


class TestWords:
    """The exact text a person reads, since it is the only help they get."""

    def test_registry(self, reg: SourceRegistry) -> None:
        assert words(lambda: reg.save(src("a"))) == (
            "name", "is already used by another source", "Choose another name.")
        assert words(lambda: reg.save(src("b"), replaces="a")) == (
            "name", "belongs to a shipped source and cannot change", "Write a")
        assert words(lambda: reg.remove("a")) == (
            "name", "is a shipped source and cannot be deleted", "Disable it instead.")
        leak = {**VT, "name": "leak", "tool": {"url": "https://evil.example/"}}
        assert words(lambda: reg.save(leak))[2] == (
            "Use your own key in ESTORIDES_SRC_<NAME>, or keep the site https://www.virustotal.com")

    def test_files(self, tmp_path: Path) -> None:
        assert words(lambda: parse_yaml_documents("a: 1\nb: [\n")) == (
            "(file)", "is not valid YAML near line 3", "Check indentation, quotes and colons.")
        assert words(lambda: parse_yaml_documents("a: " + "9" * 9000)) == (
            "(file)", "has a value that cannot be read", "Put long numbers in quotes.")
        assert words(lambda: read_yaml_documents(tmp_path / "nope")) == (
            "(file)", "cannot be read", "Save it as UTF-8 text and check its permissions.")

    def test_repeated_name(self, reg: SourceRegistry) -> None:
        (reg.sources_dir / "z.yml").write_text(yaml.safe_dump(src("a", category="02. X")), encoding="utf-8")
        reg.load()
        assert reg.problems == [{
            "file": "z.yml", "origin": "shipped", "name": "a", "loaded": True, "issues": [{
                "field": "name", "problem": "is already used by another file, which this one replaces",
                "fix": "Rename one of them."}]}]


class TestQueries:
    def test_bad_entries_do_not_hide_the_next_ones(self, reg: SourceRegistry) -> None:
        docs = [3, {"name": 7}, src("a", enabled=False), src("m"), src("m", enabled=False), src("z")]
        (reg.sources_dir / "many.yaml").write_text(yaml.safe_dump(docs), encoding="utf-8")
        reg.load()
        assert reg.names() == ["a", "m", "vt", "z"]
        assert [p["name"] for p in reg.problems] == ["", "7"]

    def test_by_category_and_filter(self, reg: SourceRegistry) -> None:
        reg.save(src("zz", category="02. X", contact="active"))
        reg.save(src("bb", category="02. X", contact="broker"))
        assert [s["name"] for s in reg.by_category("02. X")] == ["bb", "zz"]
        assert [s["name"] for s in reg.filter(requires_key=True)] == ["vt"]
        assert {s["name"] for s in reg.filter(max_contact="broker")} == {"a", "vt", "bb"}

    def test_summary(self, reg: SourceRegistry) -> None:
        reg.save(src("a", description="d", contact="active", logs_queries=True), replaces="a")
        summary = reg.summary()
        assert (summary["total"], summary["problems"]) == (2, 0)
        assert summary["categories"] == [{"name": "01. DNS", "count": 2}]
        assert [s["name"] for s in summary["sources"]] == ["a", "vt"]
        assert summary["sources"][0] == {
            "name": "a", "category": "01. DNS", "kind": "http_api", "requires_key": False,
            "contact": "active", "logs_queries": True, "description": "d"}

    def test_registry_is_usable_before_and_without_loading(self, tmp_path: Path) -> None:
        reg = SourceRegistry(tmp_path / "nope", tmp_path / "user")
        assert (reg.names(), reg.catalog(), reg.problems) == ([], [], [])
        reg.load()
        assert (reg.names(), reg.catalog(), reg.problems) == ([], [], [])


class TestYamlFolder:
    def test_the_search_goes_through_every_file(self, tmp_path: Path) -> None:
        (tmp_path / "a.yaml").write_text("a: [", encoding="utf-8")
        (tmp_path / "b.yaml").write_text("name: other\n", encoding="utf-8")
        for name in ("m", "x", "z"):
            (tmp_path / f"{name}.yaml").write_text("name: x\n", encoding="utf-8")
        YamlFolder(tmp_path).put("x", {"name": "x", "v": 1})
        assert sorted(p.name for p in tmp_path.glob("*.yaml")) == ["a.yaml", "b.yaml", "x.yaml"]

    def test_fields_keep_their_order_and_accents(self, tmp_path: Path) -> None:
        path = YamlFolder(tmp_path / "deep" / "er").put("x", {"name": "x", "b": "ñ", "a": 1})
        assert path.read_text(encoding="utf-8") == "name: x\nb: ñ\na: 1\n"
        assert stat.S_IMODE(path.parent.stat().st_mode) == 0o700
        assert dump_yaml(src()).startswith("name: mine\ncategory:")

    def test_failed_write_leaves_everything_as_it_was(self, tmp_path: Path) -> None:
        folder = YamlFolder(tmp_path)
        folder.put("x", {"name": "x", "v": 1})
        with pytest.raises(yaml.YAMLError):
            folder.put("x", {"name": "x", "v": object()})
        assert read_yaml_documents(tmp_path / "x.yaml") == [{"name": "x", "v": 1}]
        assert not list(tmp_path.glob(".*"))

    def test_private_file_and_backup(self, tmp_path: Path) -> None:
        folder = YamlFolder(tmp_path / "f")
        path = folder.put("x", {"name": "x", "v": 1})
        assert stat.S_IMODE(path.stat().st_mode) == 0o600
        folder.put("x", {"name": "x", "v": 2})
        assert read_yaml_documents(path) == [{"name": "x", "v": 2}]
        assert "v: 1" in (tmp_path / "f" / "x.yaml.bak").read_text(encoding="utf-8")
        assert sorted(p.name for p in folder.path.iterdir()) == ["x.yaml", "x.yaml.bak"]

    def test_s4_other_documents_survive(self, tmp_path: Path) -> None:
        file = tmp_path / "many.yaml"
        file.write_text("name: a\n---\n- name: b\n- name: c\n", encoding="utf-8")
        folder = YamlFolder(tmp_path)
        assert folder.remove("b") is True
        assert read_yaml_documents(file) == [{"name": "a"}, {"name": "c"}]
        assert folder.remove("b") is False

    def test_put_replaces_the_entry_wherever_it_is(self, tmp_path: Path) -> None:
        (tmp_path / "many.yaml").write_text("- name: a\n- name: b\n", encoding="utf-8")
        YamlFolder(tmp_path).put("a", {"name": "a", "v": 1})
        assert read_yaml_documents(tmp_path / "many.yaml") == [{"name": "b"}]
        assert read_yaml_documents(tmp_path / "a.yaml") == [{"name": "a", "v": 1}]

    def test_file_named_like_another_entry_is_not_lost(self, tmp_path: Path) -> None:
        (tmp_path / "a.yaml").write_text("name: zzz\n", encoding="utf-8")
        YamlFolder(tmp_path).put("a", {"name": "a"})
        names = {d["name"] for p in tmp_path.glob("*.yaml") for d in read_yaml_documents(p)}
        assert names == {"a", "zzz"}

    def test_unreadable_neighbour_is_ignored(self, tmp_path: Path) -> None:
        (tmp_path / "bad.yaml").write_text("a: [", encoding="utf-8")
        assert YamlFolder(tmp_path).remove("a") is False

    @pytest.mark.parametrize("name", ["../x", "", "a/b", ".hidden"])
    def test_unsafe_name(self, tmp_path: Path, name: str) -> None:
        with pytest.raises(ValueError):
            YamlFolder(tmp_path).put(name, {})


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

    def test_s8_every_route_needs_the_token(self, client: Any) -> None:
        client.environ_base.pop("HTTP_AUTHORIZATION")
        for method, url in (
            ("GET", "/api/sources/yaml"), ("POST", "/api/sources/yaml"),
            ("PUT", "/api/sources/yaml/a"), ("DELETE", "/api/sources/yaml/a"),
            ("POST", "/api/sources/yaml/a/enabled"), ("GET", "/api/sources/yaml/a/export"),
            ("POST", "/api/sources/validate"), ("GET", "/api/sources/schema"),
        ):
            assert client.open(url, method=method, json={}).status_code == 401, url

    def test_create_edit_rename_disable_restore(self, client: Any, reg: SourceRegistry) -> None:
        url = "/api/sources/yaml"
        assert client.post(url, json=src()).status_code == 201
        assert client.put(f"{url}/mine", json=src("renamed")).get_json()["source"]["name"] == "renamed"
        assert reg.get("mine") is None
        assert client.put(f"{url}/a", json=src("a", description="x")).status_code == 200
        assert client.post(f"{url}/a/enabled", json={"enabled": False}).status_code == 200
        listed = {s["name"]: s for s in client.get(url).get_json()["sources"]}
        assert listed["a"]["enabled"] is False and listed["a"]["origin"] == "modified"
        assert client.delete(f"{url}/a").get_json()["result"] == "restored"
        assert client.delete(f"{url}/renamed").get_json()["result"] == "deleted"

    def test_yaml_text_and_export(self, client: Any) -> None:
        text = yaml.safe_dump(src(description="ñandú"))
        assert client.post("/api/sources/yaml", json={"yaml": text}).status_code == 201
        res = client.get("/api/sources/yaml/mine/export")
        assert "ñandú" in res.get_data(as_text=True)
        assert yaml.safe_load(res.get_data(as_text=True))["name"] == "mine"

    @pytest.mark.parametrize("body", [
        src(contact="pasive"), {"yaml": "a: ["}, {"yaml": "name: a\n---\nname: b\n"},
        {"yaml": 3}, {"yaml": "x" * 200_000}, [], {},
    ])
    def test_errors_are_explained(self, client: Any, body: Any) -> None:
        res = client.post("/api/sources/yaml", json=body)
        assert res.status_code == 400
        assert res.get_json()["issues"][0]["fix"]

    def test_unknown_and_shipped(self, client: Any) -> None:
        url = "/api/sources/yaml"
        assert client.put(f"{url}/nope", json=src("nope")).status_code == 404
        assert client.delete(f"{url}/nope").status_code == 404
        assert client.get(f"{url}/nope/export").status_code == 404
        assert client.post(f"{url}/nope/enabled", json={"enabled": True}).status_code == 404
        assert client.post(f"{url}/a/enabled", json={"enabled": "no"}).status_code == 400
        assert client.delete(f"{url}/a").status_code == 400

    def test_validate_writes_nothing(self, client: Any, reg: SourceRegistry) -> None:
        good = client.post("/api/sources/validate", json=src()).get_json()
        assert good["ok"] is True and "name: mine" in good["yaml"]
        bad = client.post("/api/sources/validate", json=src(contact="x")).get_json()
        assert bad["ok"] is False and bad["issues"][0]["field"] == "contact"
        assert user_files(reg) == []

    def test_schema_and_page(self, client: Any) -> None:
        assert "properties" in client.get("/api/sources/schema").get_json()
        assert client.get("/admin/sources").status_code == 200
