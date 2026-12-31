# `estorides_web_sources`

> Source: [estorides_web_sources.py:1](../../estorides_web_sources.py#L1) | language `py` | coverage 58.3% | [API index](../index.md)

estorides_web_sources ===================== Source catalog slice: the manager page and the CRUD over the operator's YAMLs.

Imported lazily by `[`create_app`](estorides_web.py.md#create_app)`, like `[`estorides_web_tools`](estorides_web_tools.py.md)`. The registry
does the work; here live only HTTP codes, auth and the audit trail. See
``spec/user_catalog.md``.

## Contents

- **Functions:** [`admin_sources`](#admin_sources), [`api_sources_yaml_list`](#api_sources_yaml_list), [`api_sources_yaml_create`](#api_sources_yaml_create), [`api_sources_yaml_update`](#api_sources_yaml_update), [`api_sources_yaml_delete`](#api_sources_yaml_delete), [`api_sources_yaml_enabled`](#api_sources_yaml_enabled), [`api_sources_yaml_export`](#api_sources_yaml_export), [`api_sources_validate`](#api_sources_validate), [`api_sources_preview`](#api_sources_preview), [`api_sources_test`](#api_sources_test), [`api_sources_schema`](#api_sources_schema)
- **Constants:** [`MAX_YAML_CHARS`](#max_yaml_chars), [`MAX_SAMPLE_CHARS`](#max_sample_chars)

## Call Graph

Solid arrows stay in this module, dashed arrows leave it.

```mermaid
flowchart LR
    n_estorides_web_sources_py__api_sources_yaml_enabled(["api_sources_yaml_enabled"])
    n_estorides_core_source_schema_py__SourceInvalid___init__["source_schema.SourceInvalid.__init__"]
    n_estorides_core_source_schema_py__SourceIssue["source_schema.SourceIssue"]
    n_estorides_web_sources_py__api_sources_yaml_export(["api_sources_yaml_export"])
    n_estorides_core_source_loader_py__dump_yaml["source_loader.dump_yaml"]
    n_estorides_web_sources_py__api_sources_validate(["api_sources_validate"])
    n_estorides_core_source_schema_py__compact_source["source_schema.compact_source"]
    n_estorides_web_sources_py__api_sources_preview(["api_sources_preview"])
    n_estorides_core_source_trial_py__read_sample["source_trial.read_sample"]
    n_estorides_web_sources_py__api_sources_test(["api_sources_test"])
    n_estorides_core_contact_gate_py__grant_from_request["contact_gate.grant_from_request"]
    n_estorides_core_lan_web_py__guard["lan_web.guard"]
    n_estorides_core_lan_web_py__is_lan_request["lan_web.is_lan_request"]
    n_estorides_core_source_trial_py__try_source["source_trial.try_source"]
    n_estorides_core_validation_py__validate_query["validation.validate_query"]
    n_estorides_web_sources_py__api_sources_schema(["api_sources_schema"])
    n_estorides_core_source_schema_py__source_json_schema["source_schema.source_json_schema"]
    n_estorides_web_sources_py__api_sources_yaml_enabled -.-> n_estorides_core_source_schema_py__SourceInvalid___init__
    n_estorides_web_sources_py__api_sources_yaml_enabled -.-> n_estorides_core_source_schema_py__SourceIssue
    n_estorides_web_sources_py__api_sources_yaml_export -.-> n_estorides_core_source_loader_py__dump_yaml
    n_estorides_web_sources_py__api_sources_validate -.-> n_estorides_core_source_loader_py__dump_yaml
    n_estorides_web_sources_py__api_sources_validate -.-> n_estorides_core_source_schema_py__compact_source
    n_estorides_web_sources_py__api_sources_preview -.-> n_estorides_core_source_trial_py__read_sample
    n_estorides_web_sources_py__api_sources_test -.-> n_estorides_core_contact_gate_py__grant_from_request
    n_estorides_web_sources_py__api_sources_test -.-> n_estorides_core_lan_web_py__guard
    n_estorides_web_sources_py__api_sources_test -.-> n_estorides_core_lan_web_py__is_lan_request
    n_estorides_web_sources_py__api_sources_test -.-> n_estorides_core_source_trial_py__try_source
    n_estorides_web_sources_py__api_sources_test -.-> n_estorides_core_validation_py__validate_query
    n_estorides_web_sources_py__api_sources_schema -.-> n_estorides_core_source_schema_py__source_json_schema
```

## Functions

<a id="admin_sources"></a>

### `admin_sources`

`function` | [estorides_web_sources.py:80](../../estorides_web_sources.py#L80)

Decorators: `@sources_bp.route('/admin/sources')`, `@require_auth`

```python
def admin_sources() -> Any
```

Render the source manager page.

**Returns:** `Any`

---

<a id="api_sources_yaml_list"></a>

### `api_sources_yaml_list`

`function` | [estorides_web_sources.py:92](../../estorides_web_sources.py#L92)

Decorators: `@sources_bp.route('/api/sources/yaml', methods=['GET'])`, `@_rate_limit_decorator(event='api_sources_yaml_list')`, `@require_auth`

```python
def api_sources_yaml_list() -> Any
```

Every source, disabled ones included, and the files with problems.

**Returns:** `Any`

---

<a id="api_sources_yaml_create"></a>

### `api_sources_yaml_create`

`function` | [estorides_web_sources.py:102](../../estorides_web_sources.py#L102)

Decorators: `@sources_bp.route('/api/sources/yaml', methods=['POST'])`, `@_rate_limit_decorator(event='api_sources_yaml_create')`, `@require_auth`

```python
def api_sources_yaml_create() -> Any
```

**Returns:** `Any`

---

<a id="api_sources_yaml_update"></a>

### `api_sources_yaml_update`

`function` | [estorides_web_sources.py:111](../../estorides_web_sources.py#L111)

Decorators: `@sources_bp.route('/api/sources/yaml/<name>', methods=['PUT'])`, `@_rate_limit_decorator(event='api_sources_yaml_update')`, `@require_auth`

```python
def api_sources_yaml_update(name: str) -> Any
```

Replace a source; a different `name` in the body renames it.

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `name` | `str` |  |  |

**Returns:** `Any`

---

<a id="api_sources_yaml_delete"></a>

### `api_sources_yaml_delete`

`function` | [estorides_web_sources.py:121](../../estorides_web_sources.py#L121)

Decorators: `@sources_bp.route('/api/sources/yaml/<name>', methods=['DELETE'])`, `@_rate_limit_decorator(event='api_sources_yaml_delete')`, `@require_auth`

```python
def api_sources_yaml_delete(name: str) -> Any
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `name` | `str` |  |  |

**Returns:** `Any`

---

<a id="api_sources_yaml_enabled"></a>

### `api_sources_yaml_enabled`

`function` | [estorides_web_sources.py:130](../../estorides_web_sources.py#L130)

Decorators: `@sources_bp.route('/api/sources/yaml/<name>/enabled', methods=['POST'])`, `@_rate_limit_decorator(event='api_sources_yaml_enabled')`, `@require_auth`

```python
def api_sources_yaml_enabled(name: str) -> Any
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `name` | `str` |  |  |

**Returns:** `Any`

**Raises**

- [`SourceInvalid`](estorides_core.source_schema.py.md#sourceinvalid): (raised in the body, not documented)

*Calls:* [`SourceInvalid.__init__`](estorides_core.source_schema.py.md#sourceinvalid-__init__), [`SourceIssue`](estorides_core.source_schema.py.md#sourceissue)

---

<a id="api_sources_yaml_export"></a>

### `api_sources_yaml_export`

`function` | [estorides_web_sources.py:143](../../estorides_web_sources.py#L143)

Decorators: `@sources_bp.route('/api/sources/yaml/<name>/export')`, `@_rate_limit_decorator(event='api_sources_yaml_export')`, `@require_auth`

```python
def api_sources_yaml_export(name: str) -> Any
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `name` | `str` |  |  |

**Returns:** `Any`

*Calls:* [`dump_yaml`](estorides_core.source_loader.py.md#dump_yaml)

---

<a id="api_sources_validate"></a>

### `api_sources_validate`

`function` | [estorides_web_sources.py:152](../../estorides_web_sources.py#L152)

Decorators: `@sources_bp.route('/api/sources/validate', methods=['POST'])`, `@_rate_limit_decorator(event='api_sources_validate')`, `@require_auth`

```python
def api_sources_validate() -> Any
```

Explain the problems of a source, or show the YAML it would become.

**Returns:** `Any`

*Calls:* [`dump_yaml`](estorides_core.source_loader.py.md#dump_yaml), [`compact_source`](estorides_core.source_schema.py.md#compact_source)

---

<a id="api_sources_preview"></a>

### `api_sources_preview`

`function` | [estorides_web_sources.py:186](../../estorides_web_sources.py#L186)

Decorators: `@sources_bp.route('/api/sources/preview', methods=['POST'])`, `@_rate_limit_decorator(event='api_sources_preview')`, `@require_auth`

```python
def api_sources_preview() -> Any
```

Read pasted output with a source.

Runs nothing.

**Returns:** `Any`

*Calls:* [`read_sample`](estorides_core.source_trial.py.md#read_sample)

---

<a id="api_sources_test"></a>

### `api_sources_test`

`function` | [estorides_web_sources.py:195](../../estorides_web_sources.py#L195)

Decorators: `@sources_bp.route('/api/sources/test', methods=['POST'])`, `@_rate_limit_decorator(event='api_sources_test')`, `@require_auth`

```python
def api_sources_test() -> Any
```

Run a source once, saved or not, under the same gates as a run.

**Returns:** `Any`

*Calls:* [`grant_from_request`](estorides_core.contact_gate.py.md#grant_from_request), [`guard`](estorides_core.lan_web.py.md#guard), [`is_lan_request`](estorides_core.lan_web.py.md#is_lan_request), [`try_source`](estorides_core.source_trial.py.md#try_source), [`validate_query`](estorides_core.validation.py.md#validate_query)

---

<a id="api_sources_schema"></a>

### `api_sources_schema`

`function` | [estorides_web_sources.py:216](../../estorides_web_sources.py#L216)

Decorators: `@sources_bp.route('/api/sources/schema')`, `@_rate_limit_decorator(event='api_sources_schema')`, `@require_auth`

```python
def api_sources_schema() -> Any
```

**Returns:** `Any`

*Calls:* [`source_json_schema`](estorides_core.source_schema.py.md#source_json_schema)

---

## Constants

<a id="max_yaml_chars"></a>

### `MAX_YAML_CHARS`

`constant` | [estorides_web_sources.py:35](../../estorides_web_sources.py#L35)

```python
MAX_YAML_CHARS = 65536
```

---

<a id="max_sample_chars"></a>

### `MAX_SAMPLE_CHARS`

`constant` | [estorides_web_sources.py:36](../../estorides_web_sources.py#L36)

```python
MAX_SAMPLE_CHARS = 1000000
```

---
