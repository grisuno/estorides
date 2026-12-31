# `estorides_core.orchestrator`

> Source: [estorides_core/orchestrator.py:1](../../estorides_core/orchestrator.py#L1) | language `py` | coverage 71.4% | [API index](../index.md)

estorides_core.orchestrator ============================ The main entry point.

Glues together: * source registry  (source_loader) * async http       (async_client) * parsers          (parsers) * entity extract   (entity_extraction) * knowledge graph  (knowledge_graph) * LLM manager      (llm.manager) * dataset export   (exporters)

Public surface:
  orchestrator = Orchestrator()
  await orchestrator.run(query, ...)

## Contents

- **Classes:** [`Orchestrator`](#orchestrator)
- **Functions:** [`pending_system_app_tasks`](#pending_system_app_tasks), [`accepts`](#accepts)
- **Variables:** [`kuzu_backend`](#kuzu_backend), [`case_store`](#case_store), [`intel_resolver`](#intel_resolver)

## Call Graph

Solid arrows stay in this module, dashed arrows leave it.

```mermaid
flowchart LR
    n_estorides_core_orchestrator_py__Orchestrator___init__(["Orchestrator.__init__"])
    n_estorides_core_knowledge_graph_py__KnowledgeGraph___init__["knowledge_graph.KnowledgeGraph.__init__"]
    n_estorides_core_source_loader_py__SourceRegistry___init__["source_loader.SourceRegistry.__init__"]
    n_estorides_llm_manager_py__LLMManager___init__["manager.LLMManager.__init__"]
    n_estorides_core_orchestrator_py__Orchestrator_run(["Orchestrator.run"])
    n_estorides_core_async_client_py__AsyncClient___init__["async_client.AsyncClient.__init__"]
    n_estorides_core_config_py__effective_proxies["config.effective_proxies"]
    n_estorides_core_entity_extraction_py__detect_query_type["entity_extraction.detect_query_type"]
    n_estorides_core_entity_extraction_py__extract_from_json["entity_extraction.extract_from_json"]
    n_estorides_core_entity_extraction_py__extract_structured["entity_extraction.extract_structured"]
    n_estorides_core_entity_extraction_py__merge["entity_extraction.merge"]
    n_estorides_core_event_bus_py__get_bus["event_bus.get_bus"]
    n_estorides_core_mitre_attack_py__all_techniques_for["mitre_attack.all_techniques_for"]
    n_estorides_core_mitre_attack_py__map_observations["mitre_attack.map_observations"]
    n_estorides_core_plate_py__parse_plate["plate.parse_plate"]
    n_estorides_core_recon_fusion_py__ReconFusionEngine___init__["recon_fusion.ReconFusionEngine.__init__"]
    n_estorides_core_recon_fusion_py__ReconFusionEngine_classify["recon_fusion.ReconFusionEngine.classify"]
    n_estorides_core_system_app_sources_py__is_system_app["system_app_sources.is_system_app"]
    n_estorides_core_tool_runner_py__ToolLimits["tool_runner.ToolLimits"]
    n_estorides_core_orchestrator_py__Orchestrator_fetch_one(["Orchestrator.fetch_one"])
    n_estorides_core_orchestrator_py__Orchestrator___init__ -.-> n_estorides_core_knowledge_graph_py__KnowledgeGraph___init__
    n_estorides_core_orchestrator_py__Orchestrator___init__ -.-> n_estorides_core_source_loader_py__SourceRegistry___init__
    n_estorides_core_orchestrator_py__Orchestrator___init__ -.-> n_estorides_llm_manager_py__LLMManager___init__
    n_estorides_core_orchestrator_py__Orchestrator_run -.-> n_estorides_core_async_client_py__AsyncClient___init__
    n_estorides_core_orchestrator_py__Orchestrator_run -.-> n_estorides_core_config_py__effective_proxies
    n_estorides_core_orchestrator_py__Orchestrator_run -.-> n_estorides_core_entity_extraction_py__detect_query_type
    n_estorides_core_orchestrator_py__Orchestrator_run -.-> n_estorides_core_entity_extraction_py__extract_from_json
    n_estorides_core_orchestrator_py__Orchestrator_run -.-> n_estorides_core_entity_extraction_py__extract_structured
    n_estorides_core_orchestrator_py__Orchestrator_run -.-> n_estorides_core_entity_extraction_py__merge
    n_estorides_core_orchestrator_py__Orchestrator_run -.-> n_estorides_core_event_bus_py__get_bus
    n_estorides_core_orchestrator_py__Orchestrator_run -.-> n_estorides_core_mitre_attack_py__all_techniques_for
    n_estorides_core_orchestrator_py__Orchestrator_run -.-> n_estorides_core_mitre_attack_py__map_observations
    n_estorides_core_orchestrator_py__Orchestrator_run -.-> n_estorides_core_plate_py__parse_plate
    n_estorides_core_orchestrator_py__Orchestrator_run -.-> n_estorides_core_recon_fusion_py__ReconFusionEngine___init__
    n_estorides_core_orchestrator_py__Orchestrator_run -.-> n_estorides_core_recon_fusion_py__ReconFusionEngine_classify
    n_estorides_core_orchestrator_py__Orchestrator_run -.-> n_estorides_core_system_app_sources_py__is_system_app
    n_estorides_core_orchestrator_py__Orchestrator_run -.-> n_estorides_core_tool_runner_py__ToolLimits
    n_estorides_core_orchestrator_py__Orchestrator_fetch_one -.-> n_estorides_core_async_client_py__AsyncClient___init__
    n_estorides_core_orchestrator_py__Orchestrator_fetch_one -.-> n_estorides_core_config_py__effective_proxies
    n_estorides_core_orchestrator_py__Orchestrator_fetch_one -.-> n_estorides_core_system_app_sources_py__is_system_app
```

## Classes

<a id="orchestrator"></a>

### `Orchestrator`

`class` | [estorides_core/orchestrator.py:249](../../estorides_core/orchestrator.py#L249)

```python
class Orchestrator
```

**Members**

| Member | Kind | Summary |
|---|---|---|
| [`__init__`](#orchestrator-__init__) | constructor |  |
| [`run`](#orchestrator-run) | method | Run a full intelligence cycle. |
| [`fetch_one`](#orchestrator-fetch_one) | method | Run a single source, not necessarily saved: (parsed, raw, meta). |

<a id="orchestrator-__init__"></a>

#### `Orchestrator.__init__`

`constructor` | [estorides_core/orchestrator.py:250](../../estorides_core/orchestrator.py#L250)

```python
def __init__(self, registry: SourceRegistry | None = None, llm: LLMManager | None = None, kg: KnowledgeGraph | None = None) -> None
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `registry` | `SourceRegistry \| None` | `None` |  |
| `llm` | `LLMManager \| None` | `None` |  |
| `kg` | `KnowledgeGraph \| None` | `None` |  |

*Calls:* [`KnowledgeGraph.__init__`](estorides_core.knowledge_graph.py.md#knowledgegraph-__init__), [`SourceRegistry.__init__`](estorides_core.source_loader.py.md#sourceregistry-__init__), [`LLMManager.__init__`](estorides_llm.manager.py.md#llmmanager-__init__)

*Called by:* [`cmd_pivot`](estorides_cli.py.md#cmd_pivot), [`cmd_run`](estorides_cli.py.md#cmd_run), [`cmd_status`](estorides_cli.py.md#cmd_status), [`run_profile`](estorides_cli_catalog.py.md#run_profile), [`cmd_test`](estorides_cli_sources.py.md#cmd_test), [`create_app`](estorides_web.py.md#create_app)

<a id="orchestrator-run"></a>

#### `Orchestrator.run`

`method` `async` | [estorides_core/orchestrator.py:271](../../estorides_core/orchestrator.py#L271)

```python
async def run(self, query: str, *, source_names: list[str] | None = None, include_paid: bool = False, parallel: int = HTTP_MAX_PARALLEL, timeout: float = HTTP_TIMEOUT, deadline: float = RUN_DEADLINE, on_source_done: Any | None = None, on_source_result: Any | None = None, persist: bool = True, case_id: str | None = None, passive_only: bool = False, proxy: str | None = None, max_contact: str | None = None, tool_limits: ToolLimits | None = None, query_type: str | None = None) -> dict[str, Any]
```

Run a full intelligence cycle.

Returns a structured result.

[`deadline`](estorides_core.profiles.py.md#profile-deadline) is a hard wall-clock cap (seconds) for the whole fanout.
Any source that hasn't responded by then is dropped and reported as
"deadline_exceeded" so the run can never get stuck.

`persist` (default True) writes the run to the persistent case
store and mirrors every entity/edge to the Kùzu graph. Set
False for one-off ad-hoc queries (e.g. tests) where you don't
want the run to bloat the long-term memory.

[`case_id`](estorides_core.discoverer.py.md#discoverjob-case_id), when supplied, makes this run append to an existing
case instead of opening a new one. The recursive pivot engine
uses this so every hop of a cross-search lands in a single case.

`on_source_result`, when supplied, is invoked with the shaped
observation dict the moment each source resolves, before the
fan-out as a whole completes. This is what lets the UI populate
progressively instead of blocking on the slowest source.

[`passive_only`](estorides_core.discoverer.py.md#discoverjob-passive_only) (default False) restricts the fan-out to sources
whose contact class is `none` — the target's own infrastructure is
never touched, not even by a third-party broker probe. Use this for
bug-bounty scoping where a probe attributable to the operator's
recon window must not appear in the target's logs.

`max_contact` caps the contact class of this run (see
`contact_gate`). [`passive_only`](estorides_core.discoverer.py.md#discoverjob-passive_only) always wins over it.

[`proxy`](estorides_core.discoverer.py.md#discoverjob-proxy), when supplied (e.g. `socks5://127.0.0.1:9050` for Tor),
routes every outbound request through it so the queried brokers
never see the operator's real egress IP. Falls back to the
env-configured proxy pool when omitted.

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `query` | `str` |  |  |
| `source_names` | `list[str] \| None` | `None` |  |
| `include_paid` | `bool` | `False` |  |
| `parallel` | `int` | `HTTP_MAX_PARALLEL` |  |
| `timeout` | `float` | `HTTP_TIMEOUT` |  |
| `deadline` | `float` | `RUN_DEADLINE` |  |
| `on_source_done` | `Any \| None` | `None` |  |
| `on_source_result` | `Any \| None` | `None` |  |
| `persist` | `bool` | `True` |  |
| `case_id` | `str \| None` | `None` |  |
| `passive_only` | `bool` | `False` |  |
| `proxy` | `str \| None` | `None` |  |
| `max_contact` | `str \| None` | `None` |  |
| `tool_limits` | `ToolLimits \| None` | `None` |  |
| `query_type` | `str \| None` | `None` |  |

**Returns:** `dict[str, Any]`

*Calls:* [`AsyncClient.__init__`](estorides_core.async_client.py.md#asyncclient-__init__), [`effective_proxies`](estorides_core.config.py.md#effective_proxies), [`detect_query_type`](estorides_core.entity_extraction.py.md#detect_query_type), [`extract_from_json`](estorides_core.entity_extraction.py.md#extract_from_json), [`extract_structured`](estorides_core.entity_extraction.py.md#extract_structured), [`merge`](estorides_core.entity_extraction.py.md#merge), [`get_bus`](estorides_core.event_bus.py.md#get_bus), [`all_techniques_for`](estorides_core.mitre_attack.py.md#all_techniques_for), [`map_observations`](estorides_core.mitre_attack.py.md#map_observations), [`parse_plate`](estorides_core.plate.py.md#parse_plate), [`ReconFusionEngine.__init__`](estorides_core.recon_fusion.py.md#reconfusionengine-__init__), [`ReconFusionEngine.classify`](estorides_core.recon_fusion.py.md#reconfusionengine-classify) and 2 more

*Called by:* [`cmd_run`](estorides_cli.py.md#cmd_run), [`create_app`](estorides_web.py.md#create_app)

<a id="orchestrator-fetch_one"></a>

#### `Orchestrator.fetch_one`

`method` `async` | [estorides_core/orchestrator.py:887](../../estorides_core/orchestrator.py#L887)

```python
async def fetch_one(self, source: Source, query: str, limits: ToolLimits) -> tuple[Any, Any, dict[str, Any]]
```

Run a single source, not necessarily saved: (parsed, raw, meta).

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `source` | `Source` |  |  |
| `query` | `str` |  |  |
| `limits` | `ToolLimits` |  |  |

**Returns:** `tuple[Any, Any, dict[str, Any]]`

*Calls:* [`AsyncClient.__init__`](estorides_core.async_client.py.md#asyncclient-__init__), [`effective_proxies`](estorides_core.config.py.md#effective_proxies), [`is_system_app`](estorides_core.system_app_sources.py.md#is_system_app)

---

## Functions

<a id="pending_system_app_tasks"></a>

### `pending_system_app_tasks`

`function` | [estorides_core/orchestrator.py:83](../../estorides_core/orchestrator.py#L83)

```python
def pending_system_app_tasks() -> int
```

Number of slow CLI-tool runs still in flight (for the stream gate).

**Returns:** `int`

*Called by:* [`create_app`](estorides_web.py.md#create_app)

---

<a id="accepts"></a>

### `accepts`

`function` | [estorides_core/orchestrator.py:223](../../estorides_core/orchestrator.py#L223)

```python
def accepts(source: Source, query_type: str) -> bool
```

True when a source takes this kind of target, aliases included.

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `source` | `Source` |  |  |
| `query_type` | `str` |  |  |

**Returns:** `bool`

*Called by:* [`try_source`](estorides_core.source_trial.py.md#try_source)

---

## Variables

<a id="kuzu_backend"></a>

### `kuzu_backend`

`variable` | [estorides_core/orchestrator.py:90](../../estorides_core/orchestrator.py#L90)

```python
kuzu_backend: Any = None
```

---

<a id="case_store"></a>

### `case_store`

`variable` | [estorides_core/orchestrator.py:91](../../estorides_core/orchestrator.py#L91)

```python
case_store: Any = None
```

---

<a id="intel_resolver"></a>

### `intel_resolver`

`variable` | [estorides_core/orchestrator.py:92](../../estorides_core/orchestrator.py#L92)

```python
intel_resolver: Any = None
```

---
