"""
estorides_core.declarative_parser
=================================
Reads tool and API output as described by a ``parse:`` block in YAML.

Operator patterns against hostile output: every regex shares a time budget,
XML goes through defusedxml, and reading never raises. See
``spec/declarative_parser.md``.
"""
from __future__ import annotations

import csv
import json
import logging
import time
from collections.abc import Callable, Iterable, Iterator
from functools import partial
from itertools import islice
from typing import Any, Literal
from xml.etree.ElementTree import Element  # nosec B405 - types; parsing is defusedxml's

import regex
from defusedxml import DefusedXmlException
from defusedxml.ElementTree import fromstring
from pydantic import BaseModel, ConfigDict, Field, ValidationInfo, field_validator
from pydantic_core import PydanticCustomError

from .parsers import get_parser

log = logging.getLogger("estorides.declarative_parser")

__all__ = ["ParseSpec", "parse", "parser_for"]

BUDGET_S = 2.0
MAX_PATTERN = 500
MAX_LINE = 4096
MAX_RECORDS = 5000

# What ElementTree raises for a bad path (some, only once there is data) and,
# as a SyntaxError, for text that is not XML.
_XPATH_ERRORS = (SyntaxError, TypeError, KeyError, IndexError, ValueError)

Format = Literal["lines", "regex", "json", "jsonl", "csv", "xml"]
_USES: dict[str, frozenset[str]] = {
    "match": frozenset({"lines", "regex"}),
    "strip": frozenset({"lines"}),
    "each": frozenset({"json", "jsonl", "xml"}),
    "fields": frozenset({"json", "jsonl", "csv", "xml"}),
    "require": frozenset({"regex", "json", "jsonl", "csv", "xml"}),
    "delimiter": frozenset({"csv"}),
    "header": frozenset({"csv"}),
}


def _bad(problem: str, fix: str) -> PydanticCustomError:
    return PydanticCustomError("estorides", "{problem}", {"problem": problem, "fix": fix})


def _split_attribute(path: str) -> tuple[str, str | None]:
    """``service/@name`` -> (``service``, ``name``)."""
    head, sep, attribute = path.rpartition("@")
    return (head.rstrip("/") or ".", attribute) if sep and "]" not in attribute else (path, None)


def _check_xpath(path: str) -> None:
    try:
        Element("x").findall(_split_attribute(path)[0])
    except _XPATH_ERRORS as exc:
        raise _bad(f"{path[:60]!r} is not a path ElementTree understands",
                   "Write for example: .//host/address") from exc


class ParseSpec(BaseModel):
    """The ``parse:`` block. Checks everything that can fail before running."""

    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)

    format: Format
    match: str | None = Field(default=None, max_length=MAX_PATTERN, validate_default=True,
                              description="Regular expression a line must contain.")
    strip: list[str] = Field(default_factory=list, max_length=16,
                             description="Texts removed from the start of each line.")
    each: str | None = Field(default=None, max_length=MAX_PATTERN, description="Where each record is.")
    fields: dict[str, str] = Field(default_factory=dict, max_length=64,
                                   description="Result name: where its value is.")
    require: list[str] = Field(default_factory=list, max_length=64,
                               description="Drop records without these fields.")
    delimiter: str = Field(default=",", min_length=1, max_length=1)
    header: bool = True

    @field_validator("*", mode="after")
    @classmethod
    def _belongs_to_the_format(cls, value: Any, info: ValidationInfo) -> Any:
        fmt = info.data.get("format")
        formats = _USES.get(str(info.field_name))
        if fmt and formats and fmt not in formats and value not in (None, [], {}, ",", True):
            raise _bad(f"is not used by the format {fmt}", "Remove this line.")
        return value

    @field_validator("match")
    @classmethod
    def _pattern(cls, value: str | None, info: ValidationInfo) -> str | None:
        if value is not None:
            try:
                groups = regex.compile(value).groupindex
            except regex.error as exc:
                raise _bad(f"is not a valid regular expression: {exc}",
                           "Put \\ before characters like [ ( + . to use them as text.") from exc
        if info.data.get("format") == "regex" and (value is None or not groups):
            raise _bad("has no named group", "Write for example: (?P<email>\\S+@\\S+)")
        return value

    @field_validator("each")
    @classmethod
    def _each_path(cls, value: str | None, info: ValidationInfo) -> str | None:
        if value is not None and info.data.get("format") == "xml":
            _check_xpath(value)
        return value

    @field_validator("fields")
    @classmethod
    def _field_paths(cls, value: dict[str, str], info: ValidationInfo) -> dict[str, str]:
        if info.data.get("format") == "xml":
            for path in value.values():
                _check_xpath(path)
        return value


# ---------------------------------------------------------------- readers ----
def _text(payload: Any) -> str:
    if isinstance(payload, dict) and isinstance(payload.get("raw_text"), str):
        return str(payload["raw_text"])
    return payload if isinstance(payload, str) else ""


def _searches(pattern: str, lines: Iterable[str], *, every: bool) -> Iterator[tuple[str, Any]]:
    """(line, match) pairs until the output or the time budget ends."""
    compiled = regex.compile(pattern)
    deadline = time.monotonic() + BUDGET_S
    for line in lines:
        left = deadline - time.monotonic()
        try:
            if left <= 0:
                raise TimeoutError
            if every:
                yield from ((line, m) for m in compiled.finditer(line, timeout=left))
            elif found := compiled.search(line, timeout=left):
                yield line, found
        except TimeoutError:
            log.warning("pattern %r ran out of time; the rest of the output is ignored", pattern)
            return


def _lines(payload: Any) -> Iterator[str]:
    return (line.strip()[:MAX_LINE] for line in _text(payload).splitlines() if line.strip())


def _read_lines(spec: ParseSpec, payload: Any) -> Iterator[str]:
    lines = _lines(payload)
    if spec.match is not None:
        lines = (line for line, _ in _searches(spec.match, lines, every=False))
    for line in lines:
        for prefix in spec.strip:
            if line.startswith(prefix):
                line = line[len(prefix):].strip()
        yield line


def _read_regex(spec: ParseSpec, payload: Any) -> Iterator[dict[str, Any]]:
    for _, found in _searches(str(spec.match), _lines(payload), every=True):
        yield {name: value for name, value in found.groupdict().items() if value}


def _load_json(text: str) -> Any:
    """JSON from a tool, also when log lines come before it. None if there is none."""
    try:
        return json.loads(text)
    except ValueError:
        pass
    starts = [i for i in (text.find("{"), text.find("[")) if i >= 0]
    if not starts:
        return None
    try:
        return json.JSONDecoder().raw_decode(text[min(starts):])[0]
    except ValueError:
        return None


def _walk(node: Any, path: str, key: str = "") -> Iterator[tuple[str, Any]]:
    """(key, value) of everything a dotted path reaches."""
    if not path:
        yield key, node
        return
    step, _, rest = path.partition(".")
    if step == "$key":
        yield from _walk(key, rest, key)
    elif step == "*":
        items = node.items() if isinstance(node, dict) else enumerate(node) if isinstance(node, list) else ()
        for name, item in items:
            yield from _walk(item, rest, str(name))
    elif isinstance(node, dict) and step in node:
        yield from _walk(node[step], rest, step)
    elif isinstance(node, list) and step.isdecimal() and int(step) < len(node):
        yield from _walk(node[int(step)], rest, step)


def _one_or_many(values: list[Any]) -> Any:
    found = [v for v in values if v not in (None, "", [], {})]
    return found[0] if len(found) == 1 else found or None


def _json_records(spec: ParseSpec, data: Any) -> Iterator[Any]:
    path = spec.each if spec.each is not None else "*" if isinstance(data, list) else ""
    for key, node in _walk(data, path):
        if spec.fields:
            yield {name: _one_or_many([v for _, v in _walk(node, where, key)])
                   for name, where in spec.fields.items()}
        else:
            yield node


def _read_json(spec: ParseSpec, payload: Any) -> Iterator[Any]:
    text = _text(payload)
    return _json_records(spec, _load_json(text) if text else payload)


def _read_jsonl(spec: ParseSpec, payload: Any) -> Iterator[Any]:
    for line in _text(payload).splitlines():
        data = _load_json(line)
        if data is not None:
            yield from _json_records(spec, data)


def _read_csv(spec: ParseSpec, payload: Any) -> Iterator[dict[str, Any]]:
    rows = ([cell.strip() for cell in row]
            for row in csv.reader(_text(payload).splitlines(), delimiter=spec.delimiter))
    names = next(rows, []) if spec.header else None
    for row in rows:
        labels = names if names is not None else [str(i) for i in range(len(row))]
        record = dict(zip(labels, row, strict=False))
        yield {n: record.get(c) for n, c in spec.fields.items()} if spec.fields else record


def _xml_values(node: Element, path: str) -> list[str]:
    where, attribute = _split_attribute(path)
    nodes = [node] if where == "." else node.findall(where)
    return [(n.get(attribute) if attribute else "".join(n.itertext()).strip()) or "" for n in nodes]


def _read_xml(spec: ParseSpec, payload: Any) -> Iterator[dict[str, Any]]:
    root = fromstring(_text(payload).strip())
    for node in root.findall(spec.each) if spec.each else [root]:
        if spec.fields:
            yield {name: _one_or_many(list(_xml_values(node, where))) for name, where in spec.fields.items()}
        else:
            yield {**node.attrib, "text": "".join(node.itertext()).strip()}


_READERS: dict[str, Callable[[ParseSpec, Any], Iterator[Any]]] = {
    "lines": _read_lines, "regex": _read_regex, "json": _read_json,
    "jsonl": _read_jsonl, "csv": _read_csv, "xml": _read_xml,
}


def _is_complete(record: Any, require: list[str]) -> bool:
    return not require or (isinstance(record, dict) and all(record.get(f) for f in require))


def _is_empty(record: Any) -> bool:
    values = record.values() if isinstance(record, dict) else [record]
    return all(v in (None, "", [], {}) for v in values)


# ------------------------------------------------------------- public API ----
def parse(spec: ParseSpec, payload: Any) -> list[Any]:
    """Records found in `payload`; whatever was read if it breaks midway."""
    records: list[Any] = []
    try:
        for record in islice(_READERS[spec.format](spec, payload), MAX_RECORDS):
            if not _is_empty(record) and _is_complete(record, spec.require):
                records.append(
                    {k: v for k, v in record.items() if v not in (None, "")} if isinstance(record, dict) else record)
    except (ValueError, RecursionError, csv.Error, DefusedXmlException, *_XPATH_ERRORS) as exc:
        log.info("output is not %s: %s", spec.format, type(exc).__name__)
    return records


def parser_for(source: dict[str, Any]) -> Callable[[Any], Any]:
    """The reader a source declares: its ``parse:`` block, or a named parser."""
    block = source.get("parse")
    if block:
        return partial(parse, ParseSpec.model_validate(block))
    return get_parser(str(source.get("parser") or "raw_text"))
