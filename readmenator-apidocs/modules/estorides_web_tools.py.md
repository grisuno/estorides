# `estorides_web_tools`

> Source: [estorides_web_tools.py:1](../../estorides_web_tools.py#L1) | language `py` | coverage 28.6% | [API index](../index.md)

estorides_web_tools =================== Tools vertical slice extracted from the `[`create_app`](estorides_web.py.md#create_app)` God factory.

Owns the install-state registry and the four ``/api/tools*`` routes
with identical URLs, auth, rate-limit events and behaviours. The
factory registers `tools_bp`; no tools view logic stays inline.

Import cycle note: this module is imported lazily inside
`[`create_app`](estorides_web.py.md#create_app)` (call time, after `[`estorides_web`](estorides_web.py.md)` is fully loaded),
so top-level imports of the factory helpers are safe.

## Contents

- **Functions:** [`api_tools_list`](#api_tools_list), [`api_tools_doctor`](#api_tools_doctor), [`api_tools_catalog`](#api_tools_catalog), [`api_tool_help`](#api_tool_help), [`api_tool_install`](#api_tool_install), [`api_tool_install_status`](#api_tool_install_status)
- **Constants:** [`MAX_HELP_CHARS`](#max_help_chars)

## Call Graph

Solid arrows stay in this module, dashed arrows leave it.

```mermaid
flowchart LR
    n_estorides_web_tools_py__api_tools_list(["api_tools_list"])
    n_estorides_core_tool_install_py__list_recipes["tool_install.list_recipes"]
    n_estorides_core_tool_install_py__tool_available["tool_install.tool_available"]
    n_estorides_web_tools_py__api_tools_doctor(["api_tools_doctor"])
    n_estorides_core_tool_doctor_py__doctor["tool_doctor.doctor"]
    n_estorides_web_tools_py__api_tools_catalog(["api_tools_catalog"])
    n_estorides_core_tool_catalog_py__tools["tool_catalog.tools"]
    n_estorides_core_tool_install_py__recipe_available["tool_install.recipe_available"]
    n_estorides_web_tools_py__api_tool_help(["api_tool_help"])
    n_estorides_core_tool_catalog_py__find_tool["tool_catalog.find_tool"]
    n_estorides_core_tool_doctor_py__tool_help["tool_doctor.tool_help"]
    n_estorides_web_tools_py__api_tool_install(["api_tool_install"])
    n_estorides_core_tool_install_py__install_tool["tool_install.install_tool"]
    n_estorides_core_tool_install_py__is_valid_binary["tool_install.is_valid_binary"]
    n_estorides_core_tool_install_py__is_valid_recipe_name["tool_install.is_valid_recipe_name"]
    n_estorides_web_tools_py__api_tools_list -.-> n_estorides_core_tool_install_py__list_recipes
    n_estorides_web_tools_py__api_tools_list -.-> n_estorides_core_tool_install_py__tool_available
    n_estorides_web_tools_py__api_tools_doctor -.-> n_estorides_core_tool_doctor_py__doctor
    n_estorides_web_tools_py__api_tools_catalog -.-> n_estorides_core_tool_catalog_py__tools
    n_estorides_web_tools_py__api_tools_catalog -.-> n_estorides_core_tool_install_py__recipe_available
    n_estorides_web_tools_py__api_tools_catalog -.-> n_estorides_core_tool_install_py__tool_available
    n_estorides_web_tools_py__api_tool_help -.-> n_estorides_core_tool_catalog_py__find_tool
    n_estorides_web_tools_py__api_tool_help -.-> n_estorides_core_tool_doctor_py__tool_help
    n_estorides_web_tools_py__api_tool_help -.-> n_estorides_core_tool_install_py__tool_available
    n_estorides_web_tools_py__api_tool_install -.-> n_estorides_core_tool_install_py__install_tool
    n_estorides_web_tools_py__api_tool_install -.-> n_estorides_core_tool_install_py__is_valid_binary
    n_estorides_web_tools_py__api_tool_install -.-> n_estorides_core_tool_install_py__is_valid_recipe_name
    n_estorides_web_tools_py__api_tool_install -.-> n_estorides_core_tool_install_py__recipe_available
```

## Functions

<a id="api_tools_list"></a>

### `api_tools_list`

`function` | [estorides_web_tools.py:52](../../estorides_web_tools.py#L52)

Decorators: `@tools_bp.route('/api/tools')`, `@_rate_limit_decorator(event='api_tools_list')`, `@require_auth`

```python
def api_tools_list() -> Any
```

**Returns:** `Any`

*Calls:* [`list_recipes`](estorides_core.tool_install.py.md#list_recipes), [`tool_available`](estorides_core.tool_install.py.md#tool_available)

---

<a id="api_tools_doctor"></a>

### `api_tools_doctor`

`function` | [estorides_web_tools.py:71](../../estorides_web_tools.py#L71)

Decorators: `@tools_bp.route('/api/tools/doctor')`, `@_rate_limit_decorator(event='api_tools_doctor')`, `@require_auth`

```python
def api_tools_doctor() -> Any
```

**Returns:** `Any`

*Calls:* [`doctor`](estorides_core.tool_doctor.py.md#doctor)

---

<a id="api_tools_catalog"></a>

### `api_tools_catalog`

`function` | [estorides_web_tools.py:80](../../estorides_web_tools.py#L80)

Decorators: `@tools_bp.route('/api/tools/catalog')`, `@_rate_limit_decorator(event='api_tools_catalog')`, `@require_auth`

```python
def api_tools_catalog() -> Any
```

Programs a source made on the web may use.

**Returns:** `Any`

*Calls:* [`tools`](estorides_core.tool_catalog.py.md#tools), [`recipe_available`](estorides_core.tool_install.py.md#recipe_available), [`tool_available`](estorides_core.tool_install.py.md#tool_available)

---

<a id="api_tool_help"></a>

### `api_tool_help`

`function` | [estorides_web_tools.py:93](../../estorides_web_tools.py#L93)

Decorators: `@tools_bp.route('/api/tools/<name>/help')`, `@_rate_limit_decorator(event='api_tool_help')`, `@require_auth`

```python
def api_tool_help(name: str) -> Any
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `name` | `str` |  |  |

**Returns:** `Any`

*Calls:* [`find_tool`](estorides_core.tool_catalog.py.md#find_tool), [`tool_help`](estorides_core.tool_doctor.py.md#tool_help), [`tool_available`](estorides_core.tool_install.py.md#tool_available)

---

<a id="api_tool_install"></a>

### `api_tool_install`

`function` | [estorides_web_tools.py:103](../../estorides_web_tools.py#L103)

Decorators: `@tools_bp.route('/api/tools/<name>/install', methods=['POST'])`, `@_rate_limit_decorator(event='api_tool_install')`, `@require_auth`

```python
def api_tool_install(name: str) -> Any
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `name` | `str` |  |  |

**Returns:** `Any`

*Calls:* [`install_tool`](estorides_core.tool_install.py.md#install_tool), [`is_valid_binary`](estorides_core.tool_install.py.md#is_valid_binary), [`is_valid_recipe_name`](estorides_core.tool_install.py.md#is_valid_recipe_name), [`recipe_available`](estorides_core.tool_install.py.md#recipe_available)

---

<a id="api_tool_install_status"></a>

### `api_tool_install_status`

`function` | [estorides_web_tools.py:148](../../estorides_web_tools.py#L148)

Decorators: `@tools_bp.route('/api/tools/<name>/install/status')`, `@_rate_limit_decorator(event='api_tool_install_status')`, `@require_auth`

```python
def api_tool_install_status(name: str) -> Any
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `name` | `str` |  |  |

**Returns:** `Any`

---

## Constants

<a id="max_help_chars"></a>

### `MAX_HELP_CHARS`

`constant` | [estorides_web_tools.py:41](../../estorides_web_tools.py#L41)

```python
MAX_HELP_CHARS = 60000
```

---
