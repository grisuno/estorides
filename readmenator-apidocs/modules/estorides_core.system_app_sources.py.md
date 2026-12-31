# `estorides_core.system_app_sources`

> Source: [estorides_core/system_app_sources.py:1](../../estorides_core/system_app_sources.py#L1) | language `py` | coverage 88.9% | [API index](../index.md)

estorides_core.system_app_sources ================================= Kali OSINT CLI tools as first-class sources (`kind: system_app`).

A system_app source is a YAML-declared local binary executed through the
existing [`estorides_core.tool_runner`](estorides_core.tool_runner.py.md) sandbox (allowlist, no shell,
injection blocking, timeouts, output caps) whose output is parsed and fed
into the **same** aggregation pipeline as HTTP sources: observations →
entity extraction → fusion → reliability scoring → recon tiers.

The YAML schema differs from HTTP sources (`tool.binary` + `tool.args`
instead of `tool.url` + `tool.params`) — one registry, two origin kinds,
zero special-casing downstream.

Public surface:

    KIND_SYSTEM_APP        "system_app" origin kind constant
    SystemAppResult        frozen dataclass, JSON-serialisable
    is_system_app          kind/binary predicate
    tool_available         shutil.which wrapper (monkeypatchable)
    render_args            {query}/{outdir} template substitution, pure
    parse_tool_output      parser dispatch with never-raise contract
    execute                full run: sandbox + parse + audit metadata

## Contents

- **Classes:** [`SystemAppResult`](#systemappresult)
- **Exceptions:** [`OptionInjectionError`](#optioninjectionerror)
- **Functions:** [`is_system_app`](#is_system_app), [`tool_available`](#tool_available), [`render_args`](#render_args), [`parse_tool_output`](#parse_tool_output), [`execute`](#execute)
- **Constants:** [`KIND_SYSTEM_APP`](#kind_system_app), [`KIND_HTTP_API`](#kind_http_api)

## Type Diagram

```mermaid
classDiagram
    direction LR
    class OptionInjectionError
    <<exception>> OptionInjectionError
    class SystemAppResult
    SystemAppResult : str source_name
    SystemAppResult : str tool_name
    SystemAppResult : bool success
    SystemAppResult : int exit_code
    SystemAppResult : str stdout
    SystemAppResult : str stderr
    SystemAppResult : float duration_s
    SystemAppResult : Any parsed
    SystemAppResult : str answer
    SystemAppResult : str raw_output_sha1
    SystemAppResult : bool truncated
    SystemAppResult : str  None error_code
    SystemAppResult : str  None error_message
    SystemAppResult : to_dict()
```

## Call Graph

Solid arrows stay in this module, dashed arrows leave it.

```mermaid
flowchart LR
    n_estorides_core_system_app_sources_py__render_args(["render_args"])
    n_estorides_core_system_app_sources_py__OptionInjectionError(["OptionInjectionError"])
    n_estorides_core_system_app_sources_py__execute(["execute"])
    n_estorides_core_system_app_sources_py__SystemAppResult(["SystemAppResult"])
    n_estorides_core_system_app_sources_py__parse_tool_output(["parse_tool_output"])
    n_estorides_core_system_app_sources_py__tool_available(["tool_available"])
    n_estorides_core_declarative_parser_py__parser_for["declarative_parser.parser_for"]
    n_estorides_core_tool_catalog_py__find_tool["tool_catalog.find_tool"]
    n_static_js_graph_force_js__fail["graph_force.fail"]
    n_estorides_core_system_app_sources_py__render_args --> n_estorides_core_system_app_sources_py__OptionInjectionError
    n_estorides_core_system_app_sources_py__execute --> n_estorides_core_system_app_sources_py__SystemAppResult
    n_estorides_core_system_app_sources_py__execute --> n_estorides_core_system_app_sources_py__parse_tool_output
    n_estorides_core_system_app_sources_py__execute --> n_estorides_core_system_app_sources_py__render_args
    n_estorides_core_system_app_sources_py__execute --> n_estorides_core_system_app_sources_py__tool_available
    n_estorides_core_system_app_sources_py__execute -.-> n_estorides_core_declarative_parser_py__parser_for
    n_estorides_core_system_app_sources_py__execute -.-> n_estorides_core_tool_catalog_py__find_tool
    n_estorides_core_system_app_sources_py__execute -.-> n_static_js_graph_force_js__fail
```

## Classes

<a id="systemappresult"></a>

### `SystemAppResult`

`class` `dataclass` | [estorides_core/system_app_sources.py:61](../../estorides_core/system_app_sources.py#L61)

Decorators: `@dataclass(frozen=True)`

```python
class SystemAppResult
```

Normalised outcome of one system_app tool invocation.

Mirrors the contract in ``spec/system_app_sources.md``: failures are
values, never exceptions.

**Attributes**

| Name | Type | Default | Description |
|---|---|---|---|
| [`source_name`](#systemappresult-source_name) | `str` |  |  |
| [`tool_name`](#systemappresult-tool_name) | `str` |  |  |
| [`success`](#systemappresult-success) | `bool` |  |  |
| [`exit_code`](#systemappresult-exit_code) | `int` |  |  |
| [`stdout`](#systemappresult-stdout) | `str` |  |  |
| [`stderr`](#systemappresult-stderr) | `str` |  |  |
| [`duration_s`](#systemappresult-duration_s) | `float` |  |  |
| [`parsed`](#systemappresult-parsed) | `Any` | `None` |  |
| [`answer`](#systemappresult-answer) | `str` | `''` |  |
| [`raw_output_sha1`](#systemappresult-raw_output_sha1) | `str` | `''` |  |
| [`truncated`](#systemappresult-truncated) | `bool` | `False` |  |
| [`error_code`](#systemappresult-error_code) | `str \| None` | `None` |  |
| [`error_message`](#systemappresult-error_message) | `str \| None` | `None` |  |

**Members**

| Member | Kind | Summary |
|---|---|---|
| [`to_dict`](#systemappresult-to_dict) | method |  |

<a id="systemappresult-to_dict"></a>

#### `SystemAppResult.to_dict`

`method` | [estorides_core/system_app_sources.py:82](../../estorides_core/system_app_sources.py#L82)

```python
def to_dict(self) -> dict[str, Any]
```

**Returns:** `dict[str, Any]`

---

## Exceptions

<a id="optioninjectionerror"></a>

### `OptionInjectionError`

`exception` | [estorides_core/system_app_sources.py:55](../../estorides_core/system_app_sources.py#L55)

```python
class OptionInjectionError(ValueError)
```

Bases: `ValueError`

The query would be read by the tool as a command-line option.

---

## Functions

<a id="is_system_app"></a>

### `is_system_app`

`function` | [estorides_core/system_app_sources.py:87](../../estorides_core/system_app_sources.py#L87)

```python
def is_system_app(source: Any) -> bool
```

True when a source dict is a system_app (or has a binary tool).

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `source` | `Any` |  |  |

**Returns:** `bool`

*Called by:* [`Orchestrator.fetch_one`](estorides_core.orchestrator.py.md#orchestrator-fetch_one), [`Orchestrator.run`](estorides_core.orchestrator.py.md#orchestrator-run), [`read_sample`](estorides_core.source_trial.py.md#read_sample), [`try_source`](estorides_core.source_trial.py.md#try_source)

---

<a id="tool_available"></a>

### `tool_available`

`function` | [estorides_core/system_app_sources.py:97](../../estorides_core/system_app_sources.py#L97)

```python
def tool_available(binary: str) -> bool
```

Resolve a binary on the filesystem (shutil.which).

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `binary` | `str` |  |  |

**Returns:** `bool`

*Called by:* [`execute`](#execute)

---

<a id="render_args"></a>

### `render_args`

`function` | [estorides_core/system_app_sources.py:102](../../estorides_core/system_app_sources.py#L102)

```python
def render_args(args: list[Any], query: str, outdir: str) -> list[str]
```

Substitute ``{query}``/``{outdir}`` placeholders in an args template.

Unknown placeholders are left verbatim (same contract as the HTTP
``_safe_format``). Non-string template elements are programmer error
and raise ``ValueError`` — a silently stringified int is a typo that
must be caught at source-authoring time, not at exec time.

A query starting with ``-`` raises [`OptionInjectionError`](#optioninjectionerror): no
selector looks like that, and the tool would obey it as a flag.

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `args` | `list[Any]` |  |  |
| `query` | `str` |  |  |
| `outdir` | `str` |  |  |

**Returns:** `list[str]`

**Raises**

- [`OptionInjectionError`](#optioninjectionerror): (raised in the body, not documented)
- `ValueError`: (raised in the body, not documented)

*Calls:* [`OptionInjectionError`](#optioninjectionerror)

*Called by:* [`execute`](#execute)

---

<a id="parse_tool_output"></a>

### `parse_tool_output`

`function` | [estorides_core/system_app_sources.py:151](../../estorides_core/system_app_sources.py#L151)

```python
def parse_tool_output(source_name: str, parser: Callable[[Any], Any], data: Any, *, fallback_text: str = '') -> list[Any]
```

Parse tool output with the declared parser; never raises.

A parser that returns a non-list is wrapped; an empty/None parse falls
back to the generic entity scanner over the raw text so a tool with a
broken/unknown parser still yields entities.

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `source_name` | `str` |  |  |
| `parser` | `Callable[[Any], Any]` |  |  |
| `data` | `Any` |  |  |
| `fallback_text` | `str` | `''` |  |

**Returns:** `list[Any]`

*Called by:* [`execute`](#execute)

---

<a id="execute"></a>

### `execute`

`function` | [estorides_core/system_app_sources.py:181](../../estorides_core/system_app_sources.py#L181)

```python
def execute(source: dict[str, Any], query: str, *, timeout: int | None = None, max_output_bytes: int = TOOL_MAX_OUTPUT_BYTES, _runner: Callable[..., Any] = run_tool) -> SystemAppResult
```

Execute one system_app source through the tool_runner sandbox.

Failures (missing binary, not allowlisted, wrong platform, injection,
timeout, crash) are `[`SystemAppResult`](#systemappresult)` values — never exceptions.
``{outdir}`` renders into a fresh private TemporaryDirectory that is
removed after parsing.

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `source` | `dict[str, Any]` |  |  |
| `query` | `str` |  |  |
| `timeout` | `int \| None` | `None` |  |
| `max_output_bytes` | `int` | `TOOL_MAX_OUTPUT_BYTES` |  |
| `_runner` | `Callable[..., Any]` | `run_tool` |  |

**Returns:** `SystemAppResult`

*Calls:* [`parser_for`](estorides_core.declarative_parser.py.md#parser_for), [`SystemAppResult`](#systemappresult), [`parse_tool_output`](#parse_tool_output), [`render_args`](#render_args), [`tool_available`](#tool_available), [`find_tool`](estorides_core.tool_catalog.py.md#find_tool), [`fail`](static.js.graph_force.js.md#fail)

---

## Constants

<a id="kind_system_app"></a>

### `KIND_SYSTEM_APP`

`constant` | [estorides_core/system_app_sources.py:46](../../estorides_core/system_app_sources.py#L46)

```python
KIND_SYSTEM_APP: str = 'system_app'
```

---

<a id="kind_http_api"></a>

### `KIND_HTTP_API`

`constant` | [estorides_core/system_app_sources.py:47](../../estorides_core/system_app_sources.py#L47)

```python
KIND_HTTP_API: str = 'http_api'
```

---
