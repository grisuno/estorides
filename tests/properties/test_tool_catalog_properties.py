"""Property tests for tool_catalog (spec/tool_catalog.md)."""
from __future__ import annotations

from hypothesis import given, settings
from hypothesis import strategies as st

from estorides_core.tool_catalog import ToolSpec

_SPEC = ToolSpec(name="thing", forbidden_args=["--os-shell", "-z", "-input-cmd"])
_WORD = st.text(alphabet="abcXYZ019_-", max_size=6)


@given(arg=st.text(max_size=40))
@settings(max_examples=1000, deadline=None)
def test_any_text_gets_an_answer(arg: str) -> None:
    reason = _SPEC.refused_arg([arg])
    assert reason is None or repr(arg) in reason


@given(before=st.sampled_from(["", "-o", "--out=", "@", "x=", "a,", "{outdir}/../.."]),
       path=st.lists(st.text(alphabet="abc.", min_size=1, max_size=5), min_size=1, max_size=4))
@settings(max_examples=1000, deadline=None)
def test_absolute_paths_never_pass(before: str, path: list[str]) -> None:
    assert _SPEC.refused_arg([before + "/" + "/".join(path)]) is not None


@given(cut=st.integers(1, 8), value=_WORD)
@settings(max_examples=1000, deadline=None)
def test_abbreviations_never_pass(cut: int, value: str) -> None:
    assert _SPEC.refused_arg([f"--{'os-shell'[:cut]}={value}"]) is not None
    assert _SPEC.refused_arg([f"-{'input-cmd'[:cut + 1]}", value]) is not None


@given(before=st.text(alphabet="abcdefg", max_size=4), after=st.text(alphabet="abc/ ", max_size=5))
@settings(max_examples=1000, deadline=None)
def test_grouped_letters_never_pass(before: str, after: str) -> None:
    assert _SPEC.refused_arg([f"-{before}z{after}"]) is not None
