"""Property tests for user_catalog (spec/user_catalog.md)."""
from __future__ import annotations

import tempfile
from pathlib import Path

from hypothesis import given, settings
from hypothesis import strategies as st

from estorides_core.source_schema import SourceInvalid
from estorides_core.user_catalog import YamlFolder, parse_yaml_documents, read_yaml_documents, yaml_paths

_NAMES = st.sampled_from(["a", "b", "c", "d"])


@given(text=st.text(max_size=80) | st.text(alphabet="a:-[]{}&*!|> \n'\"#0x_", max_size=60))
@settings(max_examples=1000, deadline=None)
def test_any_text_is_parsed_or_explained(text: str) -> None:
    try:
        assert isinstance(parse_yaml_documents(text), list)
    except SourceInvalid as exc:
        assert exc.issues[0].fix


@given(layout=st.lists(st.lists(_NAMES, min_size=1, max_size=4), max_size=3),
       steps=st.lists(st.tuples(st.sampled_from(["put", "remove"]), _NAMES), max_size=5))
@settings(max_examples=1000, deadline=None)
def test_folder_behaves_like_a_dict(layout: list[list[str]], steps: list[tuple[str, str]]) -> None:
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        for i, names in enumerate(layout):
            (base / f"{'abc'[i]}.yaml").write_text("".join(f"- name: {n}\n" for n in names), encoding="utf-8")
        expected = {n for names in layout for n in names}
        folder = YamlFolder(base)
        for action, name in steps:
            if action == "put":
                folder.put(name, {"name": name})
                expected.add(name)
            else:
                assert folder.remove(name) is (name in expected)
                expected.discard(name)
        assert {d["name"] for p in yaml_paths(base) for d in read_yaml_documents(p)} == expected
