"""What the guide, the skill and the README promise must be true."""
from __future__ import annotations

import re
from pathlib import Path

import pytest
import yaml

from estorides_core.config import SOURCES_DIR
from estorides_core.profiles import load_profiles
from estorides_core.source_loader import SourceRegistry

ROOT = Path(__file__).resolve().parents[1]
GUIDE = (ROOT / "docs" / "crear_tu_fuente.md").read_text(encoding="utf-8")
BLOCKS = [yaml.safe_load(text) for text in re.findall(r"```yaml\n(.*?)```", GUIDE, re.S)]
SOURCES = [block for block in BLOCKS if "tool" in block]
TEMPLATES = sorted((ROOT / ".claude/skills/estorides-source-author/templates").glob("*.yaml"))


@pytest.fixture
def registry(tmp_path: Path) -> SourceRegistry:
    reg = SourceRegistry(SOURCES_DIR, tmp_path / "user")
    reg.load()
    return reg


def test_five_examples_can_be_saved_from_the_page(registry: SourceRegistry) -> None:
    assert len(SOURCES) == 5
    for source in SOURCES:
        assert registry.save(source, web=True)["name"] == source["name"]


def test_the_profile_example_works_with_them(registry: SourceRegistry, tmp_path: Path) -> None:
    for source in SOURCES:
        registry.save(source, web=True)
    profile, = (block for block in BLOCKS if "tool" not in block)
    (tmp_path / "p").mkdir()
    (tmp_path / "p" / "x.yaml").write_text(yaml.safe_dump(profile), encoding="utf-8")
    found = load_profiles(registry, tmp_path / "none", tmp_path / "p")
    assert list(found.profiles) == ["mi_revision"] and found.problems == []


@pytest.mark.skipif(not TEMPLATES, reason="the skill is not part of this checkout")
def test_skill_templates(registry: SourceRegistry) -> None:
    for path in TEMPLATES:
        assert registry.check(yaml.safe_load(path.read_text(encoding="utf-8"))).issues == (), path.name


def test_readme_counts(registry: SourceRegistry) -> None:
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    total = len(registry.catalog())
    folders = [path for path in SOURCES_DIR.iterdir() if path.is_dir()]
    assert f"## {total} sources, {len(folders)} categories" in readme
    assert re.search(r"\b99\+? (free|sources|YAML)", readme) is None
    for folder in folders:
        count = sum(1 for doc in registry.catalog() if doc["category"][:2] == folder.name[:2])
        assert re.search(rf"^{folder.name[:2]}\. .*\({count}\)", readme, re.M), (folder.name, count)


def test_no_one_is_told_to_trust_a_shell(registry: SourceRegistry) -> None:
    for binary, advice in (("bash", "never a tool"), ("my_program", "estorides tool trust my_program")):
        issue, = registry.check({**SOURCES[0], "tool": {"binary": binary, "args": ["{query}"]}}).issues
        assert advice in issue.fix
