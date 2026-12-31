# `estorides_core.tool_catalog`

> Source: [estorides_core/tool_catalog.py:1](../../estorides_core/tool_catalog.py#L1) | language `py` | coverage 100.0% | [API index](../index.md)

estorides_core.tool_catalog =========================== Which local programs a source may run, how exposing each one is, and which options are off limits.

One YAML per tool, see ``spec/tool_catalog.md``.

Shipped tools live in ``tool_recipes/``; the operator's in
``~/.config/estorides/tools/``, written by ``estorides tool trust``. Broken
files are skipped, and an operator file never loosens a shipped tool.

## Contents

- **Classes:** [`ToolSpec`](#toolspec)
- **Functions:** [`is_general_purpose`](#is_general_purpose), [`read_tools`](#read_tools), [`tools`](#tools), [`find_tool`](#find_tool)
- **Constants:** [`BINARY_RE`](#binary_re)

## Type Diagram

```mermaid
classDiagram
    direction LR
    class ToolSpec
    ToolSpec : model_config
    ToolSpec : str name
    ToolSpec : str binary
    ToolSpec : str description
    ToolSpec : str min_contact
    ToolSpec : list[str] active_args
    ToolSpec : list[str] forbidden_args
    ToolSpec : bool web_authorable
    ToolSpec : list[str] version_args
    ToolSpec : contact_floor()
    ToolSpec : refused_arg()
```

## Call Graph

Solid arrows stay in this module, dashed arrows leave it.

```mermaid
flowchart LR
    n_estorides_core_tool_catalog_py__find_tool(["find_tool"])
    n_estorides_core_tool_catalog_py__tools(["tools"])
    n_estorides_core_tool_catalog_py__find_tool --> n_estorides_core_tool_catalog_py__tools
```

## Classes

<a id="toolspec"></a>

### `ToolSpec`

`class` | [estorides_core/tool_catalog.py:98](../../estorides_core/tool_catalog.py#L98)

```python
class ToolSpec(BaseModel)
```

Bases: `BaseModel`

Limits of one program.

Installation fields belong to `tool_install`.

**Attributes**

| Name | Type | Default | Description |
|---|---|---|---|
| [`model_config`](#toolspec-model_config) |  | `ConfigDict(frozen=True, strict=True, extra='ignore')` |  |
| [`name`](#toolspec-name) | `str` | `Field(pattern='^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$')` |  |
| [`binary`](#toolspec-binary) | `str` | `Field(default='', pattern=f'^{BINARY_RE.pattern}$')` |  |
| [`description`](#toolspec-description) | `str` | `Field(default='', max_length=500)` |  |
| [`min_contact`](#toolspec-min_contact) | `str` | `CONTACT_ACTIVE` |  |
| [`active_args`](#toolspec-active_args) | `list[str]` | `Field(default_factory=list)` |  |
| [`forbidden_args`](#toolspec-forbidden_args) | `list[str]` | `Field(default_factory=list)` |  |
| [`web_authorable`](#toolspec-web_authorable) | `bool` | `False` |  |
| [`version_args`](#toolspec-version_args) | `list[str]` | `Field(default_factory=lambda: ['--version'])` |  |

**Members**

| Member | Kind | Summary |
|---|---|---|
| [`contact_floor`](#toolspec-contact_floor) | method | The least exposing class that tells the truth for these arguments. |
| [`refused_arg`](#toolspec-refused_arg) | method | Why this argument template is refused, or None when it is fine. |

<a id="toolspec-contact_floor"></a>

#### `ToolSpec.contact_floor`

`method` | [estorides_core/tool_catalog.py:125](../../estorides_core/tool_catalog.py#L125)

```python
def contact_floor(self, args: Iterable[str]) -> str
```

The least exposing class that tells the truth for these arguments.

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `args` | `Iterable[str]` |  |  |

**Returns:** `str`

<a id="toolspec-refused_arg"></a>

#### `ToolSpec.refused_arg`

`method` | [estorides_core/tool_catalog.py:131](../../estorides_core/tool_catalog.py#L131)

```python
def refused_arg(self, args: Iterable[str]) -> str | None
```

Why this argument template is refused, or None when it is fine.

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `args` | `Iterable[str]` |  |  |

**Returns:** `str | None`

---

## Functions

<a id="is_general_purpose"></a>

### `is_general_purpose`

`function` | [estorides_core/tool_catalog.py:69](../../estorides_core/tool_catalog.py#L69)

```python
def is_general_purpose(name: str) -> bool
```

True for shells, interpreters, elevators and file tools, any version.

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `name` | `str` |  |  |

**Returns:** `bool`

*Called by:* [`trust`](estorides_core.tool_trust.py.md#trust)

---

<a id="read_tools"></a>

### `read_tools`

`function` | [estorides_core/tool_catalog.py:144](../../estorides_core/tool_catalog.py#L144)

```python
def read_tools(folder: Path) -> dict[str, ToolSpec]
```

Every valid tool file of a folder, by binary.

Broken ones are logged.

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `folder` | `Path` |  |  |

**Returns:** `dict[str, ToolSpec]`

---

<a id="tools"></a>

### `tools`

`function` | [estorides_core/tool_catalog.py:178](../../estorides_core/tool_catalog.py#L178)

```python
def tools() -> dict[str, ToolSpec]
```

Every allowed program by binary name; files are re-read when they change.

**Returns:** `dict[str, ToolSpec]`

*Called by:* [`cmd_tool_list`](estorides_cli_catalog.py.md#cmd_tool_list), [`find_tool`](#find_tool), [`doctor`](estorides_core.tool_doctor.py.md#doctor), [`api_tools_catalog`](estorides_web_tools.py.md#api_tools_catalog)

---

<a id="find_tool"></a>

### `find_tool`

`function` | [estorides_core/tool_catalog.py:184](../../estorides_core/tool_catalog.py#L184)

```python
def find_tool(binary: str) -> ToolSpec | None
```

The limits of a program, or None when it is not allowed.

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `binary` | `str` |  |  |

**Returns:** `ToolSpec | None`

*Calls:* [`tools`](#tools)

*Called by:* [`cmd_new`](estorides_cli_sources.py.md#cmd_new), [`execute`](estorides_core.system_app_sources.py.md#execute), [`install_tool`](estorides_core.tool_install.py.md#install_tool), [`trust`](estorides_core.tool_trust.py.md#trust), [`api_tool_help`](estorides_web_tools.py.md#api_tool_help)

---

## Constants

<a id="binary_re"></a>

### `BINARY_RE`

`constant` | [estorides_core/tool_catalog.py:36](../../estorides_core/tool_catalog.py#L36)

```python
BINARY_RE = re.compile('[A-Za-z0-9][A-Za-z0-9._+-]{0,63}')
```

---
