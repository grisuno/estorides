# `estorides_core.tool_runner`

> Source: [estorides_core/tool_runner.py:1](../../estorides_core/tool_runner.py#L1) | language `py` | coverage 30.8% | [API index](../index.md)

estorides_core.tool_runner ========================== Sandboxed execution of local CLI tools (``spec/tool_runner.md``).

Argument lists only, allowlisted binaries, minimal environment, no stdin,
output capped while reading, and the whole process group is killed when the
tool ends, times out or reaches the cap. POSIX only.

## Contents

- **Classes:** [`ToolResult`](#toolresult), [`ToolErrorResult`](#toolerrorresult), [`ToolLimits`](#toollimits), [`ToolStopped`](#toolstopped)
- **Exceptions:** [`ToolError`](#toolerror), [`ToolNotAllowedError`](#toolnotallowederror), [`ToolInjectionError`](#toolinjectionerror), [`ToolNotFoundError`](#toolnotfounderror), [`ToolTimeoutError`](#tooltimeouterror)
- **Functions:** [`run_tool`](#run_tool)
- **Constants:** [`SHELL_METACHAR_RE`](#shell_metachar_re)

## Type Diagram

```mermaid
classDiagram
    direction LR
    class ToolError
    <<exception>> ToolError
    class ToolNotAllowedError
    <<exception>> ToolNotAllowedError
    class ToolInjectionError
    <<exception>> ToolInjectionError
    class ToolNotFoundError
    <<exception>> ToolNotFoundError
    class ToolTimeoutError
    <<exception>> ToolTimeoutError
    class ToolResult
    ToolResult : str tool_name
    ToolResult : int exit_code
    ToolResult : str stdout
    ToolResult : str stderr
    ToolResult : float duration_s
    ToolResult : list[dict[str, Any]] parsed_entities
    ToolResult : float confidence
    ToolResult : str raw_output_sha1
    ToolResult : bool truncated
    ToolResult : str  None error_code
    ToolResult : str  None error_message
    ToolResult : to_dict()
    class ToolErrorResult
    ToolErrorResult : str tool_name
    ToolErrorResult : str error_code
    ToolErrorResult : str message
    ToolErrorResult : int  None exit_code
    ToolErrorResult : float duration_s
    ToolErrorResult : to_dict()
    class ToolLimits
    ToolLimits : float  None wait_s
    ToolLimits : Callable[[], bool] should_stop
    class ToolStopped
    ToolError <|-- ToolNotAllowedError
    ToolError <|-- ToolInjectionError
    ToolError <|-- ToolNotFoundError
    ToolError <|-- ToolTimeoutError
```

## Call Graph

Solid arrows stay in this module, dashed arrows leave it.

```mermaid
flowchart LR
    n_estorides_core_tool_runner_py__run_tool(["run_tool"])
    n_estorides_core_tool_runner_py__ToolErrorResult(["ToolErrorResult"])
    n_estorides_core_tool_runner_py__ToolResult(["ToolResult"])
    n_static_js_graph_force_js__fail["graph_force.fail"]
    n_estorides_core_tool_runner_py__run_tool --> n_estorides_core_tool_runner_py__ToolErrorResult
    n_estorides_core_tool_runner_py__run_tool --> n_estorides_core_tool_runner_py__ToolResult
    n_estorides_core_tool_runner_py__run_tool -.-> n_static_js_graph_force_js__fail
```

## Classes

<a id="toolresult"></a>

### `ToolResult`

`class` `dataclass` | [estorides_core/tool_runner.py:64](../../estorides_core/tool_runner.py#L64)

Decorators: `@dataclass(frozen=True)`

```python
class ToolResult
```

**Attributes**

| Name | Type | Default | Description |
|---|---|---|---|
| [`tool_name`](#toolresult-tool_name) | `str` |  |  |
| [`exit_code`](#toolresult-exit_code) | `int` |  |  |
| [`stdout`](#toolresult-stdout) | `str` |  |  |
| [`stderr`](#toolresult-stderr) | `str` |  |  |
| [`duration_s`](#toolresult-duration_s) | `float` |  |  |
| [`parsed_entities`](#toolresult-parsed_entities) | `list[dict[str, Any]]` |  |  |
| [`confidence`](#toolresult-confidence) | `float` |  |  |
| [`raw_output_sha1`](#toolresult-raw_output_sha1) | `str` |  |  |
| [`truncated`](#toolresult-truncated) | `bool` | `False` |  |
| [`error_code`](#toolresult-error_code) | `str \| None` | `None` |  |
| [`error_message`](#toolresult-error_message) | `str \| None` | `None` |  |

**Members**

| Member | Kind | Summary |
|---|---|---|
| [`to_dict`](#toolresult-to_dict) | method |  |

<a id="toolresult-to_dict"></a>

#### `ToolResult.to_dict`

`method` | [estorides_core/tool_runner.py:77](../../estorides_core/tool_runner.py#L77)

```python
def to_dict(self) -> dict[str, Any]
```

**Returns:** `dict[str, Any]`

---

<a id="toolerrorresult"></a>

### `ToolErrorResult`

`class` `dataclass` | [estorides_core/tool_runner.py:82](../../estorides_core/tool_runner.py#L82)

Decorators: `@dataclass(frozen=True)`

```python
class ToolErrorResult
```

**Attributes**

| Name | Type | Default | Description |
|---|---|---|---|
| [`tool_name`](#toolerrorresult-tool_name) | `str` |  |  |
| [`error_code`](#toolerrorresult-error_code) | `str` |  |  |
| [`message`](#toolerrorresult-message) | `str` |  |  |
| [`exit_code`](#toolerrorresult-exit_code) | `int \| None` |  |  |
| [`duration_s`](#toolerrorresult-duration_s) | `float` |  |  |

**Members**

| Member | Kind | Summary |
|---|---|---|
| [`to_dict`](#toolerrorresult-to_dict) | method |  |

<a id="toolerrorresult-to_dict"></a>

#### `ToolErrorResult.to_dict`

`method` | [estorides_core/tool_runner.py:89](../../estorides_core/tool_runner.py#L89)

```python
def to_dict(self) -> dict[str, Any]
```

**Returns:** `dict[str, Any]`

---

<a id="toollimits"></a>

### `ToolLimits`

`class` `dataclass` | [estorides_core/tool_runner.py:207](../../estorides_core/tool_runner.py#L207)

Decorators: `@dataclass(frozen=True)`

```python
class ToolLimits
```

How long a run waits for its tools, and whether it was stopped.

Without [`wait_s`](#toollimits-wait_s) the run does not wait: tools finish on their own time.

**Attributes**

| Name | Type | Default | Description |
|---|---|---|---|
| [`wait_s`](#toollimits-wait_s) | `float \| None` | `None` |  |
| [`should_stop`](#toollimits-should_stop) | `Callable[[], bool]` | `_never` |  |

---

<a id="toolstopped"></a>

### `ToolStopped`

`class` | [estorides_core/tool_runner.py:216](../../estorides_core/tool_runner.py#L216)

```python
class ToolStopped(subprocess.TimeoutExpired)
```

Bases: `subprocess.TimeoutExpired`

The run was stopped while the tool was working.

---

## Exceptions

<a id="toolerror"></a>

### `ToolError`

`exception` | [estorides_core/tool_runner.py:43](../../estorides_core/tool_runner.py#L43)

```python
class ToolError(Exception)
```

Bases: `Exception`

Subclasses: [`ToolInjectionError`](#toolinjectionerror), [`ToolNotAllowedError`](#toolnotallowederror), [`ToolNotFoundError`](#toolnotfounderror), [`ToolTimeoutError`](#tooltimeouterror)

---

<a id="toolnotallowederror"></a>

### `ToolNotAllowedError`

`exception` | [estorides_core/tool_runner.py:47](../../estorides_core/tool_runner.py#L47)

```python
class ToolNotAllowedError(ToolError)
```

Bases: [`ToolError`](#toolerror)

---

<a id="toolinjectionerror"></a>

### `ToolInjectionError`

`exception` | [estorides_core/tool_runner.py:51](../../estorides_core/tool_runner.py#L51)

```python
class ToolInjectionError(ToolError)
```

Bases: [`ToolError`](#toolerror)

---

<a id="toolnotfounderror"></a>

### `ToolNotFoundError`

`exception` | [estorides_core/tool_runner.py:55](../../estorides_core/tool_runner.py#L55)

```python
class ToolNotFoundError(ToolError)
```

Bases: [`ToolError`](#toolerror)

---

<a id="tooltimeouterror"></a>

### `ToolTimeoutError`

`exception` | [estorides_core/tool_runner.py:59](../../estorides_core/tool_runner.py#L59)

```python
class ToolTimeoutError(ToolError)
```

Bases: [`ToolError`](#toolerror)

---

## Functions

<a id="run_tool"></a>

### `run_tool`

`function` | [estorides_core/tool_runner.py:288](../../estorides_core/tool_runner.py#L288)

```python
def run_tool(tool_name: str, args: list[str], target: str = '', timeout: int | None = None, max_output_bytes: int = TOOL_MAX_OUTPUT_BYTES, cwd: str | None = None, should_stop: Callable[[], bool] = _never) -> ToolResult | ToolErrorResult
```

Run an allowlisted tool.

Failures are values, never exceptions.

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `tool_name` | `str` |  |  |
| `args` | `list[str]` |  |  |
| `target` | `str` | `''` |  |
| `timeout` | `int \| None` | `None` |  |
| `max_output_bytes` | `int` | `TOOL_MAX_OUTPUT_BYTES` |  |
| `cwd` | `str \| None` | `None` |  |
| `should_stop` | `Callable[[], bool]` | `_never` |  |

**Returns:** `ToolResult | ToolErrorResult`

*Calls:* [`ToolErrorResult`](#toolerrorresult), [`ToolResult`](#toolresult), [`fail`](static.js.graph_force.js.md#fail)

---

## Constants

<a id="shell_metachar_re"></a>

### `SHELL_METACHAR_RE`

`constant` | [estorides_core/tool_runner.py:33](../../estorides_core/tool_runner.py#L33)

```python
SHELL_METACHAR_RE = re.compile('[;|`$()\\n\\r]')
```

---
