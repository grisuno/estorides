# `estorides_core.tool_doctor`

> Source: [estorides_core/tool_doctor.py:1](../../estorides_core/tool_doctor.py#L1) | language `py` | coverage 100.0% | [API index](../index.md)

estorides_core.tool_doctor ========================== Which local programs are ready, which can be installed, and which sources depend on each.

See ``spec/kali_pack.md``.

## Contents

- **Classes:** [`ToolStatus`](#toolstatus)
- **Functions:** [`tool_help`](#tool_help), [`doctor`](#doctor)

## Call Graph

Solid arrows stay in this module, dashed arrows leave it.

```mermaid
flowchart LR
    n_estorides_core_tool_doctor_py__doctor(["doctor"])
    n_estorides_core_tool_doctor_py__ToolStatus(["ToolStatus"])
    n_estorides_core_tool_catalog_py__tools["tool_catalog.tools"]
    n_estorides_core_tool_install_py__recipe_available["tool_install.recipe_available"]
    n_estorides_core_tool_install_py__tool_available["tool_install.tool_available"]
    n_estorides_core_tool_doctor_py__doctor --> n_estorides_core_tool_doctor_py__ToolStatus
    n_estorides_core_tool_doctor_py__doctor -.-> n_estorides_core_tool_catalog_py__tools
    n_estorides_core_tool_doctor_py__doctor -.-> n_estorides_core_tool_install_py__recipe_available
    n_estorides_core_tool_doctor_py__doctor -.-> n_estorides_core_tool_install_py__tool_available
```

## Classes

<a id="toolstatus"></a>

### `ToolStatus`

`class` `dataclass` | [estorides_core/tool_doctor.py:34](../../estorides_core/tool_doctor.py#L34)

Decorators: `@dataclass(frozen=True)`

```python
class ToolStatus
```

State of one program on this machine.

**Attributes**

| Name | Type | Default | Description |
|---|---|---|---|
| [`name`](#toolstatus-name) | `str` |  |  |
| [`available`](#toolstatus-available) | `bool` |  |  |
| [`recipe`](#toolstatus-recipe) | `bool` |  |  |
| [`installable`](#toolstatus-installable) | `bool` |  |  |
| [`sources`](#toolstatus-sources) | `list[str]` | `field(default_factory=list)` |  |
| [`version`](#toolstatus-version) | `str \| None` | `None` |  |
| [`unknown_options`](#toolstatus-unknown_options) | `dict[str, list[str]]` | `field(default_factory=dict)` |  |

---

## Functions

<a id="tool_help"></a>

### `tool_help`

`function` | [estorides_core/tool_doctor.py:68](../../estorides_core/tool_doctor.py#L68)

```python
def tool_help(binary: str, *, _run: Callable[..., Any] = run_tool) -> str
```

The program's own help; some answer to `--help`, some only to `-h`.

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `binary` | `str` |  |  |
| `_run` | `Callable[..., Any]` | `run_tool` |  |

**Returns:** `str`

*Called by:* [`api_tool_help`](estorides_web_tools.py.md#api_tool_help)

---

<a id="doctor"></a>

### `doctor`

`function` | [estorides_core/tool_doctor.py:100](../../estorides_core/tool_doctor.py#L100)

```python
def doctor(sources: Iterable[dict[str, Any]], *, check: bool = False, _run: Callable[..., Any] = run_tool) -> dict[str, Any]
```

Report on every program of the catalog or used by a source.

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `sources` | `Iterable[dict[str, Any]]` |  |  |
| `check` | `bool` | `False` |  |
| `_run` | `Callable[..., Any]` | `run_tool` |  |

**Returns:** `dict[str, Any]`

*Calls:* [`tools`](estorides_core.tool_catalog.py.md#tools), [`ToolStatus`](#toolstatus), [`recipe_available`](estorides_core.tool_install.py.md#recipe_available), [`tool_available`](estorides_core.tool_install.py.md#tool_available)

*Called by:* [`cmd_tool_doctor`](estorides_cli_catalog.py.md#cmd_tool_doctor), [`api_tools_doctor`](estorides_web_tools.py.md#api_tools_doctor)

---
