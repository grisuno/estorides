# `estorides_core.source_trial`

> Source: [estorides_core/source_trial.py:1](../../estorides_core/source_trial.py#L1) | language `py` | coverage 80.0% | [API index](../index.md)

estorides_core.source_trial =========================== Run one source, saved or not, and show what it gives.

Same contact and scope rules as a run. See ``spec/source_trial.md``.

## Contents

- **Classes:** [`Trial`](#trial)
- **Functions:** [`read_sample`](#read_sample), [`try_source`](#try_source)
- **Constants:** [`TRIAL_SECONDS`](#trial_seconds)

## Call Graph

Solid arrows stay in this module, dashed arrows leave it.

```mermaid
flowchart LR
    n_estorides_core_source_trial_py__read_sample(["read_sample"])
    n_estorides_core_source_trial_py__Trial(["Trial"])
    n_estorides_core_source_trial_py__try_source(["try_source"])
    n_estorides_core_declarative_parser_py__parser_for["declarative_parser.parser_for"]
    n_estorides_core_system_app_sources_py__is_system_app["system_app_sources.is_system_app"]
    n_estorides_core_config_py__contact_level["config.contact_level"]
    n_estorides_core_config_py__effective_proxies["config.effective_proxies"]
    n_estorides_core_contact_gate_py__ContactGrant_ceiling_for["contact_gate.ContactGrant.ceiling_for"]
    n_estorides_core_entity_extraction_py__detect_query_type["entity_extraction.detect_query_type"]
    n_estorides_core_orchestrator_py__accepts["orchestrator.accepts"]
    n_estorides_core_tool_runner_py__ToolLimits["tool_runner.ToolLimits"]
    n_estorides_core_source_trial_py__read_sample --> n_estorides_core_source_trial_py__Trial
    n_estorides_core_source_trial_py__try_source --> n_estorides_core_source_trial_py__Trial
    n_estorides_core_source_trial_py__read_sample -.-> n_estorides_core_declarative_parser_py__parser_for
    n_estorides_core_source_trial_py__read_sample -.-> n_estorides_core_system_app_sources_py__is_system_app
    n_estorides_core_source_trial_py__try_source -.-> n_estorides_core_config_py__contact_level
    n_estorides_core_source_trial_py__try_source -.-> n_estorides_core_config_py__effective_proxies
    n_estorides_core_source_trial_py__try_source -.-> n_estorides_core_contact_gate_py__ContactGrant_ceiling_for
    n_estorides_core_source_trial_py__try_source -.-> n_estorides_core_entity_extraction_py__detect_query_type
    n_estorides_core_source_trial_py__try_source -.-> n_estorides_core_orchestrator_py__accepts
    n_estorides_core_source_trial_py__try_source -.-> n_estorides_core_system_app_sources_py__is_system_app
    n_estorides_core_source_trial_py__try_source -.-> n_estorides_core_tool_runner_py__ToolLimits
```

## Classes

<a id="trial"></a>

### `Trial`

`class` `dataclass` | [estorides_core/source_trial.py:38](../../estorides_core/source_trial.py#L38)

Decorators: `@dataclass(frozen=True)`

```python
class Trial
```

What a person needs to see to know whether the source works.

**Attributes**

| Name | Type | Default | Description |
|---|---|---|---|
| [`ok`](#trial-ok) | `bool` |  |  |
| [`error`](#trial-error) | `str \| None` | `None` |  |
| [`message`](#trial-message) | `str` | `''` |  |
| [`output`](#trial-output) | `str` | `''` |  |
| [`records`](#trial-records) | `list[Any]` | `field(default_factory=list)` |  |
| [`record_count`](#trial-record_count) | `int` | `0` |  |
| [`entities`](#trial-entities) | `list[dict[str, str]]` | `field(default_factory=list)` |  |
| [`links`](#trial-links) | `list[dict[str, str]]` | `field(default_factory=list)` |  |
| [`seconds`](#trial-seconds) | `float` | `0.0` |  |

**Members**

| Member | Kind | Summary |
|---|---|---|
| [`to_dict`](#trial-to_dict) | method |  |

<a id="trial-to_dict"></a>

#### `Trial.to_dict`

`method` | [estorides_core/source_trial.py:51](../../estorides_core/source_trial.py#L51)

```python
def to_dict(self) -> dict[str, Any]
```

**Returns:** `dict[str, Any]`

---

## Functions

<a id="read_sample"></a>

### `read_sample`

`function` | [estorides_core/source_trial.py:75](../../estorides_core/source_trial.py#L75)

```python
def read_sample(source: Source, text: str) -> Trial
```

Read pasted output the way the source would.

Runs nothing.

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `source` | `Source` |  |  |
| `text` | `str` |  |  |

**Returns:** `Trial`

*Calls:* [`parser_for`](estorides_core.declarative_parser.py.md#parser_for), [`Trial`](#trial), [`is_system_app`](estorides_core.system_app_sources.py.md#is_system_app)

*Called by:* [`api_sources_preview`](estorides_web_sources.py.md#api_sources_preview)

---

<a id="try_source"></a>

### `try_source`

`function` `async` | [estorides_core/source_trial.py:90](../../estorides_core/source_trial.py#L90)

```python
async def try_source(fetcher: _Fetcher, source: Source, query: str, grant: ContactGrant) -> Trial
```

Run the source against a target the person is allowed to contact.

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `fetcher` | `_Fetcher` |  |  |
| `source` | `Source` |  |  |
| `query` | `str` |  |  |
| `grant` | `ContactGrant` |  |  |

**Returns:** `Trial`

*Calls:* [`contact_level`](estorides_core.config.py.md#contact_level), [`effective_proxies`](estorides_core.config.py.md#effective_proxies), [`ContactGrant.ceiling_for`](estorides_core.contact_gate.py.md#contactgrant-ceiling_for), [`detect_query_type`](estorides_core.entity_extraction.py.md#detect_query_type), [`accepts`](estorides_core.orchestrator.py.md#accepts), [`Trial`](#trial), [`is_system_app`](estorides_core.system_app_sources.py.md#is_system_app), [`ToolLimits`](estorides_core.tool_runner.py.md#toollimits)

*Called by:* [`cmd_test`](estorides_cli_sources.py.md#cmd_test), [`api_sources_test`](estorides_web_sources.py.md#api_sources_test)

---

## Constants

<a id="trial_seconds"></a>

### `TRIAL_SECONDS`

`constant` | [estorides_core/source_trial.py:26](../../estorides_core/source_trial.py#L26)

```python
TRIAL_SECONDS = 60.0
```

---
