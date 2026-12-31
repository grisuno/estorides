# `estorides_core.source_loader`

> Source: [estorides_core/source_loader.py:1](../../estorides_core/source_loader.py#L1) | language `py` | coverage 65.0% | [API index](../index.md)

estorides_core.source_loader ============================ Loads all YAML sources, normalises the schema, and provides a registry the rest of the engine can iterate over.

## Contents

- **Classes:** [`Source`](#source), [`SourceRegistry`](#sourceregistry)
- **Functions:** [`dump_yaml`](#dump_yaml)

## Type Diagram

```mermaid
classDiagram
    direction LR
    class Source
    Source : __init__()
    class SourceRegistry
    SourceRegistry : __init__()
    SourceRegistry : load()
    SourceRegistry : get()
    SourceRegistry : all()
    SourceRegistry : catalog()
    SourceRegistry : by_category()
    SourceRegistry : categories()
    SourceRegistry : names()
    SourceRegistry : filter()
    SourceRegistry : origin()
    SourceRegistry : check()
    SourceRegistry : save()
    SourceRegistry : set_enabled()
    SourceRegistry : remove()
    SourceRegistry : summary()
```

## Call Graph

Solid arrows stay in this module, dashed arrows leave it.

```mermaid
flowchart LR
    n_estorides_core_source_loader_py__SourceRegistry_save(["SourceRegistry.save"])
    n_estorides_core_source_loader_py__Source___init__(["Source.__init__"])
    n_estorides_core_source_loader_py__SourceRegistry_check(["SourceRegistry.check"])
    n_estorides_core_source_loader_py__SourceRegistry_load(["SourceRegistry.load"])
    n_estorides_core_source_loader_py__SourceRegistry_origin(["SourceRegistry.origin"])
    n_estorides_core_source_loader_py__SourceRegistry_set_enabled(["SourceRegistry.set_enabled"])
    n_estorides_core_source_loader_py__SourceRegistry_remove(["SourceRegistry.remove"])
    n_estorides_core_source_loader_py__dump_yaml(["dump_yaml"])
    n_estorides_core_source_schema_py__compact_source["source_schema.compact_source"]
    n_estorides_core_source_loader_py__SourceRegistry___init__(["SourceRegistry.__init__"])
    n_estorides_core_user_catalog_py__YamlFolder___init__["user_catalog.YamlFolder.__init__"]
    n_estorides_core_source_loader_py__SourceRegistry_filter(["SourceRegistry.filter"])
    n_estorides_core_config_py__contact_level["config.contact_level"]
    n_estorides_core_source_schema_py__SourceCheck["source_schema.SourceCheck"]
    n_estorides_core_source_schema_py__check_source["source_schema.check_source"]
    n_estorides_core_source_schema_py__SourceInvalid___init__["source_schema.SourceInvalid.__init__"]
    n_estorides_core_user_catalog_py__YamlFolder_put["user_catalog.YamlFolder.put"]
    n_estorides_core_user_catalog_py__YamlFolder_remove["user_catalog.YamlFolder.remove"]
    n_estorides_core_source_loader_py__SourceRegistry_save --> n_estorides_core_source_loader_py__Source___init__
    n_estorides_core_source_loader_py__SourceRegistry_save --> n_estorides_core_source_loader_py__SourceRegistry_check
    n_estorides_core_source_loader_py__SourceRegistry_save --> n_estorides_core_source_loader_py__SourceRegistry_load
    n_estorides_core_source_loader_py__SourceRegistry_save --> n_estorides_core_source_loader_py__SourceRegistry_origin
    n_estorides_core_source_loader_py__SourceRegistry_set_enabled --> n_estorides_core_source_loader_py__SourceRegistry_save
    n_estorides_core_source_loader_py__SourceRegistry_remove --> n_estorides_core_source_loader_py__SourceRegistry_load
    n_estorides_core_source_loader_py__SourceRegistry_remove --> n_estorides_core_source_loader_py__SourceRegistry_origin
    n_estorides_core_source_loader_py__dump_yaml -.-> n_estorides_core_source_schema_py__compact_source
    n_estorides_core_source_loader_py__SourceRegistry___init__ -.-> n_estorides_core_user_catalog_py__YamlFolder___init__
    n_estorides_core_source_loader_py__SourceRegistry_filter -.-> n_estorides_core_config_py__contact_level
    n_estorides_core_source_loader_py__SourceRegistry_check -.-> n_estorides_core_source_schema_py__SourceCheck
    n_estorides_core_source_loader_py__SourceRegistry_check -.-> n_estorides_core_source_schema_py__check_source
    n_estorides_core_source_loader_py__SourceRegistry_save -.-> n_estorides_core_source_schema_py__SourceInvalid___init__
    n_estorides_core_source_loader_py__SourceRegistry_save -.-> n_estorides_core_source_schema_py__compact_source
    n_estorides_core_source_loader_py__SourceRegistry_save -.-> n_estorides_core_user_catalog_py__YamlFolder_put
    n_estorides_core_source_loader_py__SourceRegistry_save -.-> n_estorides_core_user_catalog_py__YamlFolder_remove
    n_estorides_core_source_loader_py__SourceRegistry_remove -.-> n_estorides_core_user_catalog_py__YamlFolder_remove
```

## Classes

<a id="source"></a>

### `Source`

`class` | [estorides_core/source_loader.py:41](../../estorides_core/source_loader.py#L41)

```python
class Source(dict[str, Any])
```

Bases: `dict[str, Any]`

A source is a YAML-defined OSINT data provider.

Stored as a dict for JSON-serialisation convenience, but exposes
attribute access for ergonomic call sites.

**Members**

| Member | Kind | Summary |
|---|---|---|
| [`__init__`](#source-__init__) | constructor |  |

<a id="source-__init__"></a>

#### `Source.__init__`

`constructor` | [estorides_core/source_loader.py:47](../../estorides_core/source_loader.py#L47)

```python
def __init__(self, data: dict[str, Any]) -> None
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `data` | `dict[str, Any]` |  |  |

*Called by:* [`SourceRegistry.save`](#sourceregistry-save)

---

<a id="sourceregistry"></a>

### `SourceRegistry`

`class` | [estorides_core/source_loader.py:145](../../estorides_core/source_loader.py#L145)

```python
class SourceRegistry
```

The shipped catalog with the operator's own sources on top.

Without `user_dir` there is a single, writable layer (tests, tools).

**Members**

| Member | Kind | Summary |
|---|---|---|
| [`__init__`](#sourceregistry-__init__) | constructor |  |
| [`load`](#sourceregistry-load) | method | Read both layers, then swap them in: a run never sees half a catalog. |
| [`get`](#sourceregistry-get) | method |  |
| [`all`](#sourceregistry-all) | method |  |
| [`catalog`](#sourceregistry-catalog) | method | Every usable source, disabled ones included, sorted by name. |
| [`by_category`](#sourceregistry-by_category) | method |  |
| [`categories`](#sourceregistry-categories) | method |  |
| [`names`](#sourceregistry-names) | method |  |
| [`filter`](#sourceregistry-filter) | method | Return sources matching the given predicates. |
| [`origin`](#sourceregistry-origin) | method | `shipped`, `user`, or `modified` (a user copy of a shipped one). |
| [`check`](#sourceregistry-check) | method | Everything a save would refuse about [`data`](estorides_core.pivot_engine.py.md#pivotevent-data) itself. |
| [`save`](#sourceregistry-save) | method | Validate and store a source, then reload. |
| [`set_enabled`](#sourceregistry-set_enabled) | method | Turn a source on or off; a shipped one gets a user copy. |
| [`remove`](#sourceregistry-remove) | method | Delete a user source, or drop its changes when it is a shipped one. |
| [`summary`](#sourceregistry-summary) | method | Compact summary used by /api/status. |

<a id="sourceregistry-__init__"></a>

#### `SourceRegistry.__init__`

`constructor` | [estorides_core/source_loader.py:151](../../estorides_core/source_loader.py#L151)

```python
def __init__(self, sources_dir: Path, user_dir: Path | None = None) -> None
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `sources_dir` | `Path` |  |  |
| `user_dir` | `Path \| None` | `None` |  |

*Calls:* [`YamlFolder.__init__`](estorides_core.user_catalog.py.md#yamlfolder-__init__)

*Called by:* [`Orchestrator.__init__`](estorides_core.orchestrator.py.md#orchestrator-__init__)

<a id="sourceregistry-load"></a>

#### `SourceRegistry.load`

`method` | [estorides_core/source_loader.py:162](../../estorides_core/source_loader.py#L162)

```python
def load(self) -> None
```

Read both layers, then swap them in: a run never sees half a catalog.

*Called by:* [`SourceRegistry.remove`](#sourceregistry-remove), [`SourceRegistry.save`](#sourceregistry-save)

<a id="sourceregistry-get"></a>

#### `SourceRegistry.get`

`method` | [estorides_core/source_loader.py:214](../../estorides_core/source_loader.py#L214)

```python
def get(self, name: str) -> Source | None
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `name` | `str` |  |  |

**Returns:** `Source | None`

<a id="sourceregistry-all"></a>

#### `SourceRegistry.all`

`method` | [estorides_core/source_loader.py:217](../../estorides_core/source_loader.py#L217)

```python
def all(self) -> list[Source]
```

**Returns:** `list[Source]`

<a id="sourceregistry-catalog"></a>

#### `SourceRegistry.catalog`

`method` | [estorides_core/source_loader.py:220](../../estorides_core/source_loader.py#L220)

```python
def catalog(self) -> list[Source]
```

Every usable source, disabled ones included, sorted by name.

**Returns:** `list[Source]`

<a id="sourceregistry-by_category"></a>

#### `SourceRegistry.by_category`

`method` | [estorides_core/source_loader.py:225](../../estorides_core/source_loader.py#L225)

```python
def by_category(self, category: str) -> list[Source]
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `category` | `str` |  |  |

**Returns:** `list[Source]`

<a id="sourceregistry-categories"></a>

#### `SourceRegistry.categories`

`method` | [estorides_core/source_loader.py:228](../../estorides_core/source_loader.py#L228)

```python
def categories(self) -> list[str]
```

**Returns:** `list[str]`

<a id="sourceregistry-names"></a>

#### `SourceRegistry.names`

`method` | [estorides_core/source_loader.py:231](../../estorides_core/source_loader.py#L231)

```python
def names(self) -> list[str]
```

**Returns:** `list[str]`

<a id="sourceregistry-filter"></a>

#### `SourceRegistry.filter`

`method` | [estorides_core/source_loader.py:234](../../estorides_core/source_loader.py#L234)

```python
def filter(self, *, requires_key: bool | None = None, max_contact: str | None = None) -> list[Source]
```

Return sources matching the given predicates.

`max_contact` keeps only sources whose contact class is at or below
the given ceiling (e.g. "none" for a passive-only run, "broker" to
also allow third-party probes). Sources with an unknown contact
class are treated as the most exposing and thus excluded by any
ceiling below `active`.

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `requires_key` | `bool \| None` | `None` |  |
| `max_contact` | `str \| None` | `None` |  |

**Returns:** `list[Source]`

*Calls:* [`contact_level`](estorides_core.config.py.md#contact_level)

<a id="sourceregistry-origin"></a>

#### `SourceRegistry.origin`

`method` | [estorides_core/source_loader.py:255](../../estorides_core/source_loader.py#L255)

```python
def origin(self, name: str) -> str
```

`shipped`, `user`, or `modified` (a user copy of a shipped one).

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `name` | `str` |  |  |

**Returns:** `str`

**Raises**

- `KeyError`: (raised in the body, not documented)

*Called by:* [`SourceRegistry.remove`](#sourceregistry-remove), [`SourceRegistry.save`](#sourceregistry-save)

<a id="sourceregistry-check"></a>

#### `SourceRegistry.check`

`method` | [estorides_core/source_loader.py:264](../../estorides_core/source_loader.py#L264)

```python
def check(self, data: object, *, web: bool = False) -> SourceCheck
```

Everything a save would refuse about [`data`](estorides_core.pivot_engine.py.md#pivotevent-data) itself.

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `data` | `object` |  |  |
| `web` | `bool` | `False` |  |

**Returns:** `SourceCheck`

*Calls:* [`SourceCheck`](estorides_core.source_schema.py.md#sourcecheck), [`check_source`](estorides_core.source_schema.py.md#check_source)

*Called by:* [`SourceRegistry.save`](#sourceregistry-save)

<a id="sourceregistry-save"></a>

#### `SourceRegistry.save`

`method` | [estorides_core/source_loader.py:273](../../estorides_core/source_loader.py#L273)

```python
def save(self, data: object, *, replaces: str | None = None, web: bool = False) -> Source
```

Validate and store a source, then reload.

SourceInvalid if refused.

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `data` | `object` |  |  |
| `replaces` | `str \| None` | `None` |  |
| `web` | `bool` | `False` |  |

**Returns:** `Source`

**Raises**

- [`SourceInvalid`](estorides_core.source_schema.py.md#sourceinvalid): (raised in the body, not documented)

*Calls:* [`Source.__init__`](#source-__init__), [`SourceRegistry.check`](#sourceregistry-check), [`SourceRegistry.load`](#sourceregistry-load), [`SourceRegistry.origin`](#sourceregistry-origin), [`SourceInvalid.__init__`](estorides_core.source_schema.py.md#sourceinvalid-__init__), [`compact_source`](estorides_core.source_schema.py.md#compact_source), [`YamlFolder.put`](estorides_core.user_catalog.py.md#yamlfolder-put), [`YamlFolder.remove`](estorides_core.user_catalog.py.md#yamlfolder-remove)

*Called by:* [`SourceRegistry.set_enabled`](#sourceregistry-set_enabled)

<a id="sourceregistry-set_enabled"></a>

#### `SourceRegistry.set_enabled`

`method` | [estorides_core/source_loader.py:293](../../estorides_core/source_loader.py#L293)

```python
def set_enabled(self, name: str, enabled: bool) -> Source
```

Turn a source on or off; a shipped one gets a user copy.

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `name` | `str` |  |  |
| `enabled` | `bool` |  |  |

**Returns:** `Source`

*Calls:* [`SourceRegistry.save`](#sourceregistry-save)

<a id="sourceregistry-remove"></a>

#### `SourceRegistry.remove`

`method` | [estorides_core/source_loader.py:298](../../estorides_core/source_loader.py#L298)

```python
def remove(self, name: str) -> str
```

Delete a user source, or drop its changes when it is a shipped one.

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `name` | `str` |  |  |

**Returns:** `str`

*Calls:* [`SourceRegistry.load`](#sourceregistry-load), [`SourceRegistry.origin`](#sourceregistry-origin), [`YamlFolder.remove`](estorides_core.user_catalog.py.md#yamlfolder-remove)

<a id="sourceregistry-summary"></a>

#### `SourceRegistry.summary`

`method` | [estorides_core/source_loader.py:309](../../estorides_core/source_loader.py#L309)

```python
def summary(self) -> dict[str, Any]
```

Compact summary used by /api/status.

**Returns:** `dict[str, Any]`

---

## Functions

<a id="dump_yaml"></a>

### `dump_yaml`

`function` | [estorides_core/source_loader.py:57](../../estorides_core/source_loader.py#L57)

```python
def dump_yaml(source: dict[str, Any]) -> str
```

Serialise a normalised source the way a person would write it.

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `source` | `dict[str, Any]` |  |  |

**Returns:** `str`

*Calls:* [`compact_source`](estorides_core.source_schema.py.md#compact_source)

*Called by:* [`api_sources_validate`](estorides_web_sources.py.md#api_sources_validate), [`api_sources_yaml_export`](estorides_web_sources.py.md#api_sources_yaml_export)

---
