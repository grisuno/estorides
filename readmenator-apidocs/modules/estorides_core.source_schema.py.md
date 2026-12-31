# `estorides_core.source_schema`

> Source: [estorides_core/source_schema.py:1](../../estorides_core/source_schema.py#L1) | language `py` | coverage 85.7% | [API index](../index.md)

estorides_core.source_schema ============================ The one contract for source YAMLs, with errors a non-programmer can act on.

`[`check_source`](#check_source)` is strict (editor, CLI, tests). `[`repair_source`](#repair_source)` is for
files already on disk: harmless mistakes get a safe value, never a more
permissive one, and stay listed. Pure module: no I/O, never raises on YAML
or JSON values. See ``spec/source_schema.md``.

## Contents

- **Classes:** [`SourceIssue`](#sourceissue), [`SourceCheck`](#sourcecheck), [`EntryModel`](#entrymodel)
- **Exceptions:** [`SourceInvalid`](#sourceinvalid)
- **Functions:** [`check_name`](#check_name), [`check_selectors`](#check_selectors), [`explain`](#explain), [`check_source`](#check_source), [`repair_source`](#repair_source), [`compact_source`](#compact_source), [`source_json_schema`](#source_json_schema)
- **Constants:** [`SELECTOR_TYPES`](#selector_types)

## Type Diagram

```mermaid
classDiagram
    direction LR
    class SourceIssue
    SourceIssue : str field
    SourceIssue : str problem
    SourceIssue : str fix
    SourceIssue : to_dict()
    class SourceCheck
    SourceCheck : dict[str, Any]  None source
    SourceCheck : tuple[SourceIssue, ] issues
    class SourceInvalid
    <<exception>> SourceInvalid
    SourceInvalid : __init__()
    class EntryModel
    EntryModel : model_config
```

## Call Graph

Solid arrows stay in this module, dashed arrows leave it.

```mermaid
flowchart LR
    n_estorides_core_source_schema_py__check_source(["check_source"])
    n_estorides_core_source_schema_py__SourceCheck(["SourceCheck"])
    n_estorides_core_source_schema_py__repair_source(["repair_source"])
    n_estorides_core_source_schema_py__check_source --> n_estorides_core_source_schema_py__SourceCheck
    n_estorides_core_source_schema_py__repair_source --> n_estorides_core_source_schema_py__SourceCheck
```

## Classes

<a id="sourceissue"></a>

### `SourceIssue`

`class` `dataclass` | [estorides_core/source_schema.py:80](../../estorides_core/source_schema.py#L80)

Decorators: `@dataclass(frozen=True)`

```python
class SourceIssue
```

One problem, in words: which field, what is wrong, how to fix it.

**Attributes**

| Name | Type | Default | Description |
|---|---|---|---|
| [`field`](#sourceissue-field) | `str` |  |  |
| [`problem`](#sourceissue-problem) | `str` |  |  |
| [`fix`](#sourceissue-fix) | `str` |  |  |

**Members**

| Member | Kind | Summary |
|---|---|---|
| [`to_dict`](#sourceissue-to_dict) | method |  |

<a id="sourceissue-to_dict"></a>

#### `SourceIssue.to_dict`

`method` | [estorides_core/source_schema.py:87](../../estorides_core/source_schema.py#L87)

```python
def to_dict(self) -> dict[str, str]
```

**Returns:** `dict[str, str]`

---

<a id="sourcecheck"></a>

### `SourceCheck`

`class` | [estorides_core/source_schema.py:91](../../estorides_core/source_schema.py#L91)

```python
class SourceCheck(NamedTuple)
```

Bases: `NamedTuple`

[`source`](#sourcecheck-source) is the normalised dict, or None when it cannot be used.

**Attributes**

| Name | Type | Default | Description |
|---|---|---|---|
| [`source`](#sourcecheck-source) | `dict[str, Any] \| None` |  |  |
| [`issues`](#sourcecheck-issues) | `tuple[SourceIssue, ...]` |  |  |

---

<a id="entrymodel"></a>

### `EntryModel`

`class` | [estorides_core/source_schema.py:172](../../estorides_core/source_schema.py#L172)

```python
class EntryModel(BaseModel)
```

Bases: `BaseModel`

Subclasses: [`Profile`](estorides_core.profiles.py.md#profile)

A block of a YAML written by a person: exact types, no unknown fields.

**Attributes**

| Name | Type | Default | Description |
|---|---|---|---|
| [`model_config`](#entrymodel-model_config) |  | `ConfigDict(strict=True, extra='forbid')` |  |

---

## Exceptions

<a id="sourceinvalid"></a>

### `SourceInvalid`

`exception` | [estorides_core/source_schema.py:98](../../estorides_core/source_schema.py#L98)

```python
class SourceInvalid(ValueError)
```

Bases: `ValueError`

Raised by writers; carries the issues for the interface to show.

**Members**

| Member | Kind | Summary |
|---|---|---|
| [`__init__`](#sourceinvalid-__init__) | constructor |  |

<a id="sourceinvalid-__init__"></a>

#### `SourceInvalid.__init__`

`constructor` | [estorides_core/source_schema.py:101](../../estorides_core/source_schema.py#L101)

```python
def __init__(self, issues: Iterable[SourceIssue]) -> None
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `issues` | `Iterable[SourceIssue]` |  |  |

*Called by:* [`SourceRegistry.save`](estorides_core.source_loader.py.md#sourceregistry-save), [`parse_yaml_documents`](estorides_core.user_catalog.py.md#parse_yaml_documents), [`read_yaml_documents`](estorides_core.user_catalog.py.md#read_yaml_documents), [`api_sources_yaml_enabled`](estorides_web_sources.py.md#api_sources_yaml_enabled)

---

## Functions

<a id="check_name"></a>

### `check_name`

`function` | [estorides_core/source_schema.py:154](../../estorides_core/source_schema.py#L154)

```python
def check_name(value: str) -> str
```

Names double as file names, for sources and profiles.

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `value` | `str` |  |  |

**Returns:** `str`

*Called by:* [`cmd_new`](estorides_cli_sources.py.md#cmd_new)

---

<a id="check_selectors"></a>

### `check_selectors`

`function` | [estorides_core/source_schema.py:162](../../estorides_core/source_schema.py#L162)

```python
def check_selectors(value: list[str]) -> list[str]
```

Target types of an `[`applies_to`](estorides_core.profiles.py.md#profile-applies_to)` list.

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `value` | `list[str]` |  |  |

**Returns:** `list[str]`

---

<a id="explain"></a>

### `explain`

`function` | [estorides_core/source_schema.py:416](../../estorides_core/source_schema.py#L416)

```python
def explain(exc: ValidationError, model: type[BaseModel]) -> tuple[SourceIssue, ...]
```

The issues of any other file kind validated with an [`EntryModel`](#entrymodel).

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `exc` | `ValidationError` |  |  |
| `model` | `type[BaseModel]` |  |  |

**Returns:** `tuple[SourceIssue, ...]`

---

<a id="check_source"></a>

### `check_source`

`function` | [estorides_core/source_schema.py:422](../../estorides_core/source_schema.py#L422)

```python
def check_source(raw: object) -> SourceCheck
```

Validate strictly.

[`source`](#sourcecheck-source) is set only when there are no issues.

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `raw` | `object` |  |  |

**Returns:** `SourceCheck`

*Calls:* [`SourceCheck`](#sourcecheck)

*Called by:* [`SourceRegistry.check`](estorides_core.source_loader.py.md#sourceregistry-check)

---

<a id="repair_source"></a>

### `repair_source`

`function` | [estorides_core/source_schema.py:443](../../estorides_core/source_schema.py#L443)

```python
def repair_source(raw: object) -> SourceCheck
```

Like [`check_source`](#check_source), but known harmless mistakes get a safe value.

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `raw` | `object` |  |  |

**Returns:** `SourceCheck`

*Calls:* [`SourceCheck`](#sourcecheck)

---

<a id="compact_source"></a>

### `compact_source`

`function` | [estorides_core/source_schema.py:472](../../estorides_core/source_schema.py#L472)

```python
def compact_source(source: dict[str, Any]) -> dict[str, Any]
```

The YAML a person would write: no field that just repeats a default.

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `source` | `dict[str, Any]` |  |  |

**Returns:** `dict[str, Any]`

*Called by:* [`SourceRegistry.save`](estorides_core.source_loader.py.md#sourceregistry-save), [`dump_yaml`](estorides_core.source_loader.py.md#dump_yaml), [`api_sources_validate`](estorides_web_sources.py.md#api_sources_validate)

---

<a id="source_json_schema"></a>

### `source_json_schema`

`function` | [estorides_core/source_schema.py:481](../../estorides_core/source_schema.py#L481)

```python
def source_json_schema() -> dict[str, Any]
```

JSON Schema, for autocompletion in editors.

**Returns:** `dict[str, Any]`

*Called by:* [`api_sources_schema`](estorides_web_sources.py.md#api_sources_schema)

---

## Constants

<a id="selector_types"></a>

### `SELECTOR_TYPES`

`constant` | [estorides_core/source_schema.py:63](../../estorides_core/source_schema.py#L63)

```python
SELECTOR_TYPES: frozenset[str]
```

---
