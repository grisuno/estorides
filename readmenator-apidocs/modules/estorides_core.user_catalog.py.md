# `estorides_core.user_catalog`

> Source: [estorides_core/user_catalog.py:1](../../estorides_core/user_catalog.py#L1) | language `py` | coverage 87.5% | [API index](../index.md)

estorides_core.user_catalog =========================== Reading and writing the operator's own YAML folders.

The shipped catalog is read-only; what a person creates or changes lives in
``~/.config/estorides`` and wins over it. See ``spec/user_catalog.md``.

## Contents

- **Classes:** [`YamlFolder`](#yamlfolder)
- **Functions:** [`yaml_paths`](#yaml_paths), [`parse_yaml_documents`](#parse_yaml_documents), [`read_yaml_documents`](#read_yaml_documents)

## Call Graph

Solid arrows stay in this module, dashed arrows leave it.

```mermaid
flowchart LR
    n_estorides_core_user_catalog_py__read_yaml_documents(["read_yaml_documents"])
    n_estorides_core_user_catalog_py__parse_yaml_documents(["parse_yaml_documents"])
    n_estorides_core_user_catalog_py__YamlFolder_put(["YamlFolder.put"])
    n_estorides_core_source_schema_py__SourceInvalid___init__["source_schema.SourceInvalid.__init__"]
    n_estorides_core_source_schema_py__SourceIssue["source_schema.SourceIssue"]
    n_estorides_core_user_catalog_py__read_yaml_documents --> n_estorides_core_user_catalog_py__parse_yaml_documents
    n_estorides_core_user_catalog_py__YamlFolder_put --> n_estorides_core_user_catalog_py__read_yaml_documents
    n_estorides_core_user_catalog_py__parse_yaml_documents -.-> n_estorides_core_source_schema_py__SourceInvalid___init__
    n_estorides_core_user_catalog_py__parse_yaml_documents -.-> n_estorides_core_source_schema_py__SourceIssue
    n_estorides_core_user_catalog_py__read_yaml_documents -.-> n_estorides_core_source_schema_py__SourceInvalid___init__
    n_estorides_core_user_catalog_py__read_yaml_documents -.-> n_estorides_core_source_schema_py__SourceIssue
```

## Classes

<a id="yamlfolder"></a>

### `YamlFolder`

`class` | [estorides_core/user_catalog.py:74](../../estorides_core/user_catalog.py#L74)

```python
class YamlFolder
```

Named entries kept as YAML, one file each; hand-made layouts are respected.

**Members**

| Member | Kind | Summary |
|---|---|---|
| [`__init__`](#yamlfolder-__init__) | constructor |  |
| [`put`](#yamlfolder-put) | method | Write [`data`](estorides_core.pivot_engine.py.md#pivotevent-data) as ``<name>.yaml``, wherever the entry was before. |
| [`remove`](#yamlfolder-remove) | method | Remove the entry; other entries of the same file survive. |

<a id="yamlfolder-__init__"></a>

#### `YamlFolder.__init__`

`constructor` | [estorides_core/user_catalog.py:77](../../estorides_core/user_catalog.py#L77)

```python
def __init__(self, path: Path) -> None
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `path` | `Path` |  |  |

*Called by:* [`SourceRegistry.__init__`](estorides_core.source_loader.py.md#sourceregistry-__init__), [`trust`](estorides_core.tool_trust.py.md#trust)

<a id="yamlfolder-put"></a>

#### `YamlFolder.put`

`method` | [estorides_core/user_catalog.py:80](../../estorides_core/user_catalog.py#L80)

```python
def put(self, name: str, data: dict[str, Any]) -> Path
```

Write [`data`](estorides_core.pivot_engine.py.md#pivotevent-data) as ``<name>.yaml``, wherever the entry was before.

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `name` | `str` |  |  |
| `data` | `dict[str, Any]` |  |  |

**Returns:** `Path`

**Raises**

- `ValueError`: (raised in the body, not documented)

*Calls:* [`read_yaml_documents`](#read_yaml_documents)

*Called by:* [`SourceRegistry.save`](estorides_core.source_loader.py.md#sourceregistry-save), [`trust`](estorides_core.tool_trust.py.md#trust)

<a id="yamlfolder-remove"></a>

#### `YamlFolder.remove`

`method` | [estorides_core/user_catalog.py:92](../../estorides_core/user_catalog.py#L92)

```python
def remove(self, name: str) -> bool
```

Remove the entry; other entries of the same file survive.

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `name` | `str` |  |  |

**Returns:** `bool`

*Called by:* [`SourceRegistry.remove`](estorides_core.source_loader.py.md#sourceregistry-remove), [`SourceRegistry.save`](estorides_core.source_loader.py.md#sourceregistry-save)

---

## Functions

<a id="yaml_paths"></a>

### `yaml_paths`

`function` | [estorides_core/user_catalog.py:30](../../estorides_core/user_catalog.py#L30)

```python
def yaml_paths(folder: Path) -> list[Path]
```

Every YAML below `folder`, in a stable order.

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `folder` | `Path` |  |  |

**Returns:** `list[Path]`

*Called by:* [`load_profiles`](estorides_core.profiles.py.md#load_profiles)

---

<a id="parse_yaml_documents"></a>

### `parse_yaml_documents`

`function` | [estorides_core/user_catalog.py:35](../../estorides_core/user_catalog.py#L35)

```python
def parse_yaml_documents(text: str) -> list[Any]
```

Every document, with lists flattened; SourceInvalid when it is not YAML.

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `text` | `str` |  |  |

**Returns:** `list[Any]`

**Raises**

- [`SourceInvalid`](estorides_core.source_schema.py.md#sourceinvalid): (raised in the body, not documented)

*Calls:* [`SourceInvalid.__init__`](estorides_core.source_schema.py.md#sourceinvalid-__init__), [`SourceIssue`](estorides_core.source_schema.py.md#sourceissue)

*Called by:* [`read_yaml_documents`](#read_yaml_documents)

---

<a id="read_yaml_documents"></a>

### `read_yaml_documents`

`function` | [estorides_core/user_catalog.py:50](../../estorides_core/user_catalog.py#L50)

```python
def read_yaml_documents(path: Path) -> list[Any]
```

[`parse_yaml_documents`](#parse_yaml_documents) over a file.

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `path` | `Path` |  |  |

**Returns:** `list[Any]`

**Raises**

- [`SourceInvalid`](estorides_core.source_schema.py.md#sourceinvalid): (raised in the body, not documented)

*Calls:* [`SourceInvalid.__init__`](estorides_core.source_schema.py.md#sourceinvalid-__init__), [`SourceIssue`](estorides_core.source_schema.py.md#sourceissue), [`parse_yaml_documents`](#parse_yaml_documents)

*Called by:* [`cmd_validate`](estorides_cli_sources.py.md#cmd_validate), [`load_profiles`](estorides_core.profiles.py.md#load_profiles), [`YamlFolder.put`](#yamlfolder-put)

---
