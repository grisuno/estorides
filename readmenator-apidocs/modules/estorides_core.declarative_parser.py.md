# `estorides_core.declarative_parser`

> Source: [estorides_core/declarative_parser.py:1](../../estorides_core/declarative_parser.py#L1) | language `py` | coverage 100.0% | [API index](../index.md)

estorides_core.declarative_parser ================================= Reads tool and API output as described by a ``parse:`` block in YAML.

Operator patterns against hostile output: every regex shares a time budget,
XML goes through defusedxml, and reading never raises. See
``spec/declarative_parser.md``.

## Contents

- **Classes:** [`ParseSpec`](#parsespec)
- **Functions:** [`parse`](#parse), [`parser_for`](#parser_for)

## Type Diagram

```mermaid
classDiagram
    direction LR
    class ParseSpec
    ParseSpec : model_config
    ParseSpec : Format format
    ParseSpec : str  None match
    ParseSpec : list[str] strip
    ParseSpec : str  None each
    ParseSpec : dict[str, str] fields
    ParseSpec : list[str] require
    ParseSpec : str delimiter
    ParseSpec : bool header
```

## Call Graph

Solid arrows stay in this module, dashed arrows leave it.

```mermaid
flowchart LR
    n_estorides_core_declarative_parser_py__parser_for(["parser_for"])
    n_estorides_core_parsers_py__get_parser["parsers.get_parser"]
    n_estorides_core_declarative_parser_py__parser_for -.-> n_estorides_core_parsers_py__get_parser
```

## Classes

<a id="parsespec"></a>

### `ParseSpec`

`class` | [estorides_core/declarative_parser.py:73](../../estorides_core/declarative_parser.py#L73)

```python
class ParseSpec(BaseModel)
```

Bases: `BaseModel`

The ``parse:`` block.

Checks everything that can fail before running.

**Attributes**

| Name | Type | Default | Description |
|---|---|---|---|
| [`model_config`](#parsespec-model_config) |  | `ConfigDict(strict=True, extra='forbid', frozen=True)` |  |
| [`format`](#parsespec-format) | `Format` |  |  |
| [`match`](#parsespec-match) | `str \| None` | `Field(default=None, max_length=MAX_PATTERN, validate_default=True, description='Regular expression a line must contain.')` |  |
| [`strip`](#parsespec-strip) | `list[str]` | `Field(default_factory=list, max_length=16, description='Texts removed from the start of each line.')` |  |
| [`each`](#parsespec-each) | `str \| None` | `Field(default=None, max_length=MAX_PATTERN, description='Where each record is.')` |  |
| [`fields`](#parsespec-fields) | `dict[str, str]` | `Field(default_factory=dict, max_length=64, description='Result name: where its value is.')` |  |
| [`require`](#parsespec-require) | `list[str]` | `Field(default_factory=list, max_length=64, description='Drop records without these fields.')` |  |
| [`delimiter`](#parsespec-delimiter) | `str` | `Field(default=',', min_length=1, max_length=1)` |  |
| [`header`](#parsespec-header) | `bool` | `True` |  |

---

## Functions

<a id="parse"></a>

### `parse`

`function` | [estorides_core/declarative_parser.py:275](../../estorides_core/declarative_parser.py#L275)

```python
def parse(spec: ParseSpec, payload: Any) -> list[Any]
```

Records found in `payload`; whatever was read if it breaks midway.

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `spec` | `ParseSpec` |  |  |
| `payload` | `Any` |  |  |

**Returns:** `list[Any]`

---

<a id="parser_for"></a>

### `parser_for`

`function` | [estorides_core/declarative_parser.py:288](../../estorides_core/declarative_parser.py#L288)

```python
def parser_for(source: dict[str, Any]) -> Callable[[Any], Any]
```

The reader a source declares: its ``parse:`` block, or a named parser.

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `source` | `dict[str, Any]` |  |  |

**Returns:** `Callable[[Any], Any]`

*Calls:* [`get_parser`](estorides_core.parsers.py.md#get_parser)

*Called by:* [`read_sample`](estorides_core.source_trial.py.md#read_sample), [`execute`](estorides_core.system_app_sources.py.md#execute)

---
