# `estorides_core.pivot_engine`

> Source: [estorides_core/pivot_engine.py:1](../../estorides_core/pivot_engine.py#L1) | language `py` | coverage 75.0% | [API index](../index.md)

estorides_core.pivot_engine =========================== Recursive, asynchronous cross-search engine — the Palantir-style core.

Given a seed selector (a domain, IP, email, ASN, wallet), the engine runs
the full OSINT fan-out, harvests the selectors that surface, scores them,
and re-queries the highest-value ones, hop by hop, until a bounded budget
is spent. Every hop appends to a single case so the cross-search reads as
one coherent investigation.

The design is deliberately decoupled (SOLID):

  * [`EntityRunner`](#entityrunner)  — an abstraction over "run one target, give me the
    observations and entities". Satisfied by the existing Orchestrator.
  * [`EventSink`](#eventsink)     — an abstraction over "publish a progress event". The
    SSE layer, a test list, or a log adapter all satisfy it. The engine
    knows nothing about HTTP.
  * [`PivotPolicyConfig`](estorides_core.config.py.md#pivotpolicyconfig) (in config) — decides which selectors pivot and
    how leads are scored. Swapping the policy swaps the behaviour without
    touching the engine (open/closed).
  * [`PivotConfig`](estorides_core.config.py.md#pivotconfig) (in config) — every bound and default. No literal in
    this module is a tunable number.

The frontier is a max-heap by lead score, so a high-signal selector (an
email, a wallet) expands before low-signal shared infrastructure at the
same depth. Confidence decays with depth and is carried on every emitted
entity so a downstream consumer can rank or prune.

## Contents

- **Classes:** [`PivotEvent`](#pivotevent), [`ListEventSink`](#listeventsink), [`BufferedEventSink`](#bufferedeventsink), [`PivotBudget`](#pivotbudget), [`PivotLead`](#pivotlead), [`PivotResult`](#pivotresult), [`PivotEngine`](#pivotengine)
- **Protocols:** [`EventSink`](#eventsink), [`EntityRunner`](#entityrunner)

## Type Diagram

```mermaid
classDiagram
    direction LR
    class PivotEvent
    PivotEvent : str type
    PivotEvent : dict[str, Any] data
    class EventSink
    <<protocol>> EventSink
    EventSink : emit()
    class ListEventSink
    ListEventSink : __init__()
    ListEventSink : emit()
    class BufferedEventSink
    BufferedEventSink : __init__()
    BufferedEventSink : emit()
    class EntityRunner
    <<protocol>> EntityRunner
    EntityRunner : run()
    class PivotBudget
    PivotBudget : int max_depth
    PivotBudget : int max_steps
    PivotBudget : int max_entities
    PivotBudget : float deadline_seconds
    PivotBudget : float started_monotonic
    PivotBudget : int steps_done
    PivotBudget : int entities_seen
    PivotBudget : time_left()
    PivotBudget : exhausted()
    class PivotLead
    PivotLead : str entity_type
    PivotLead : str value
    PivotLead : int depth
    PivotLead : float score
    PivotLead : str parent_type
    PivotLead : str parent_value
    class PivotResult
    PivotResult : str status
    PivotResult : int steps_done
    PivotResult : int entities_seen
    PivotResult : str  None stop_reason
    PivotResult : str  None error
    class PivotEngine
    PivotEngine : __init__()
    PivotEngine : run()
```

## Call Graph

Solid arrows stay in this module, dashed arrows leave it.

```mermaid
flowchart LR
    n_estorides_core_pivot_engine_py__PivotBudget_exhausted(["PivotBudget.exhausted"])
    n_estorides_core_pivot_engine_py__PivotBudget_time_left(["PivotBudget.time_left"])
    n_estorides_core_pivot_engine_py__PivotEngine_run(["PivotEngine.run"])
    n_estorides_core_pivot_engine_py__PivotBudget(["PivotBudget"])
    n_estorides_core_pivot_engine_py__PivotLead(["PivotLead"])
    n_estorides_core_pivot_engine_py__PivotResult(["PivotResult"])
    n_estorides_core_pivot_engine_py__PivotEngine___init__(["PivotEngine.__init__"])
    n_estorides_core_config_py__PivotConfig_clamp_deadline["config.PivotConfig.clamp_deadline"]
    n_estorides_core_config_py__PivotConfig_clamp_depth["config.PivotConfig.clamp_depth"]
    n_estorides_core_config_py__PivotConfig_clamp_entities["config.PivotConfig.clamp_entities"]
    n_estorides_core_config_py__PivotConfig_clamp_parallel["config.PivotConfig.clamp_parallel"]
    n_estorides_core_config_py__PivotConfig_clamp_steps["config.PivotConfig.clamp_steps"]
    n_estorides_core_contact_gate_py__ContactGrant["contact_gate.ContactGrant"]
    n_estorides_core_pivot_engine_py__PivotBudget_exhausted --> n_estorides_core_pivot_engine_py__PivotBudget_time_left
    n_estorides_core_pivot_engine_py__PivotEngine_run --> n_estorides_core_pivot_engine_py__PivotBudget
    n_estorides_core_pivot_engine_py__PivotEngine_run --> n_estorides_core_pivot_engine_py__PivotBudget_exhausted
    n_estorides_core_pivot_engine_py__PivotEngine_run --> n_estorides_core_pivot_engine_py__PivotLead
    n_estorides_core_pivot_engine_py__PivotEngine_run --> n_estorides_core_pivot_engine_py__PivotResult
    n_estorides_core_pivot_engine_py__PivotEngine___init__ -.-> n_estorides_core_config_py__PivotConfig_clamp_deadline
    n_estorides_core_pivot_engine_py__PivotEngine___init__ -.-> n_estorides_core_config_py__PivotConfig_clamp_depth
    n_estorides_core_pivot_engine_py__PivotEngine___init__ -.-> n_estorides_core_config_py__PivotConfig_clamp_entities
    n_estorides_core_pivot_engine_py__PivotEngine___init__ -.-> n_estorides_core_config_py__PivotConfig_clamp_parallel
    n_estorides_core_pivot_engine_py__PivotEngine___init__ -.-> n_estorides_core_config_py__PivotConfig_clamp_steps
    n_estorides_core_pivot_engine_py__PivotEngine___init__ -.-> n_estorides_core_contact_gate_py__ContactGrant
```

## Classes

<a id="pivotevent"></a>

### `PivotEvent`

`class` `dataclass` | [estorides_core/pivot_engine.py:49](../../estorides_core/pivot_engine.py#L49)

Decorators: `@dataclass(frozen=True)`

```python
class PivotEvent
```

A single, transport-neutral progress event.

[`type`](#pivotevent-type) is a stable vocabulary token; [`data`](#pivotevent-data) is a JSON-serialisable
payload. Sinks translate these to their own wire format.

**Attributes**

| Name | Type | Default | Description |
|---|---|---|---|
| [`type`](#pivotevent-type) | `str` |  |  |
| [`data`](#pivotevent-data) | `dict[str, Any]` |  |  |

---

<a id="listeventsink"></a>

### `ListEventSink`

`class` | [estorides_core/pivot_engine.py:69](../../estorides_core/pivot_engine.py#L69)

```python
class ListEventSink
```

In-memory sink.

Useful for tests and synchronous embedding.

**Members**

| Member | Kind | Summary |
|---|---|---|
| [`__init__`](#listeventsink-__init__) | constructor |  |
| [`emit`](#listeventsink-emit) | method |  |

<a id="listeventsink-__init__"></a>

#### `ListEventSink.__init__`

`constructor` | [estorides_core/pivot_engine.py:72](../../estorides_core/pivot_engine.py#L72)

```python
def __init__(self) -> None
```

<a id="listeventsink-emit"></a>

#### `ListEventSink.emit`

`method` | [estorides_core/pivot_engine.py:75](../../estorides_core/pivot_engine.py#L75)

```python
def emit(self, event: PivotEvent) -> None
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `event` | `PivotEvent` |  |  |

---

<a id="bufferedeventsink"></a>

### `BufferedEventSink`

`class` | [estorides_core/pivot_engine.py:79](../../estorides_core/pivot_engine.py#L79)

```python
class BufferedEventSink
```

Bounded sink that flattens events to JSON-ready dicts for SSE drain.

Each stored item is `{"type": ..., "ts": ..., **data}`. When the buffer
exceeds `capacity` the oldest items are dropped and a `heartbeat` marker
records how many were lost, so a slow client degrades gracefully instead
of stalling the producer. The terminal `finished`/`fatal` event also
flips `done` so a poller knows when to stop without parsing payloads.

**Members**

| Member | Kind | Summary |
|---|---|---|
| [`__init__`](#bufferedeventsink-__init__) | constructor |  |
| [`emit`](#bufferedeventsink-emit) | method |  |

<a id="bufferedeventsink-__init__"></a>

#### `BufferedEventSink.__init__`

`constructor` | [estorides_core/pivot_engine.py:89](../../estorides_core/pivot_engine.py#L89)

```python
def __init__(self, capacity: int) -> None
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `capacity` | `int` |  |  |

<a id="bufferedeventsink-emit"></a>

#### `BufferedEventSink.emit`

`method` | [estorides_core/pivot_engine.py:96](../../estorides_core/pivot_engine.py#L96)

```python
def emit(self, event: PivotEvent) -> None
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `event` | `PivotEvent` |  |  |

---

<a id="pivotbudget"></a>

### `PivotBudget`

`class` `dataclass` | [estorides_core/pivot_engine.py:145](../../estorides_core/pivot_engine.py#L145)

Decorators: `@dataclass`

```python
class PivotBudget
```

Mutable accounting for one cross-search.

Holds the three hard ceilings (steps, entities, wall-clock) and the
monotonic clock the deadline is measured against. [`exhausted`](#pivotbudget-exhausted) returns
a human reason string the moment any ceiling is hit, else None.

**Attributes**

| Name | Type | Default | Description |
|---|---|---|---|
| [`max_depth`](#pivotbudget-max_depth) | `int` |  |  |
| [`max_steps`](#pivotbudget-max_steps) | `int` |  |  |
| [`max_entities`](#pivotbudget-max_entities) | `int` |  |  |
| [`deadline_seconds`](#pivotbudget-deadline_seconds) | `float` |  |  |
| [`started_monotonic`](#pivotbudget-started_monotonic) | `float` |  |  |
| [`steps_done`](#pivotbudget-steps_done) | `int` | `0` |  |
| [`entities_seen`](#pivotbudget-entities_seen) | `int` | `0` |  |

**Members**

| Member | Kind | Summary |
|---|---|---|
| [`time_left`](#pivotbudget-time_left) | method | Seconds remaining before the global wall-clock deadline. |
| [`exhausted`](#pivotbudget-exhausted) | method | Reason the run must stop, or None while budget remains. |

<a id="pivotbudget-time_left"></a>

#### `PivotBudget.time_left`

`method` | [estorides_core/pivot_engine.py:161](../../estorides_core/pivot_engine.py#L161)

```python
def time_left(self) -> float
```

Seconds remaining before the global wall-clock deadline.

**Returns:** `float`

*Called by:* [`PivotBudget.exhausted`](#pivotbudget-exhausted)

<a id="pivotbudget-exhausted"></a>

#### `PivotBudget.exhausted`

`method` | [estorides_core/pivot_engine.py:165](../../estorides_core/pivot_engine.py#L165)

```python
def exhausted(self) -> str | None
```

Reason the run must stop, or None while budget remains.

**Returns:** `str | None`

*Calls:* [`PivotBudget.time_left`](#pivotbudget-time_left)

*Called by:* [`PivotEngine.run`](#pivotengine-run)

---

<a id="pivotlead"></a>

### `PivotLead`

`class` `dataclass` | [estorides_core/pivot_engine.py:178](../../estorides_core/pivot_engine.py#L178)

Decorators: `@dataclass(frozen=True)`

```python
class PivotLead
```

A target waiting in the frontier.

**Attributes**

| Name | Type | Default | Description |
|---|---|---|---|
| [`entity_type`](#pivotlead-entity_type) | `str` |  |  |
| [`value`](#pivotlead-value) | `str` |  |  |
| [`depth`](#pivotlead-depth) | `int` |  |  |
| [`score`](#pivotlead-score) | `float` |  |  |
| [`parent_type`](#pivotlead-parent_type) | `str` |  |  |
| [`parent_value`](#pivotlead-parent_value) | `str` |  |  |

---

<a id="pivotresult"></a>

### `PivotResult`

`class` `dataclass` | [estorides_core/pivot_engine.py:190](../../estorides_core/pivot_engine.py#L190)

Decorators: `@dataclass`

```python
class PivotResult
```

Terminal summary of a completed cross-search.

**Attributes**

| Name | Type | Default | Description |
|---|---|---|---|
| [`status`](#pivotresult-status) | `str` |  |  |
| [`steps_done`](#pivotresult-steps_done) | `int` |  |  |
| [`entities_seen`](#pivotresult-entities_seen) | `int` |  |  |
| [`stop_reason`](#pivotresult-stop_reason) | `str \| None` | `None` |  |
| [`error`](#pivotresult-error) | `str \| None` | `None` |  |

---

<a id="pivotengine"></a>

### `PivotEngine`

`class` | [estorides_core/pivot_engine.py:201](../../estorides_core/pivot_engine.py#L201)

```python
class PivotEngine
```

Drives the recursive, scored, asynchronous cross-search.

**Members**

| Member | Kind | Summary |
|---|---|---|
| [`__init__`](#pivotengine-__init__) | constructor | `max_contact` lowers what [`grant`](estorides_core.discoverer.py.md#discoverjob-grant) allows, never raises it. |
| [`run`](#pivotengine-run) | method | Execute the cross-search from `(seed_type, seed_value)`. |

<a id="pivotengine-__init__"></a>

#### `PivotEngine.__init__`

`constructor` | [estorides_core/pivot_engine.py:204](../../estorides_core/pivot_engine.py#L204)

```python
def __init__(self, runner: EntityRunner, sink: EventSink, *, config: PivotConfig = PIVOT, policy: PivotPolicyConfig | None = None, max_depth: int | None = None, max_steps: int | None = None, max_entities: int | None = None, per_target_timeout: float | None = None, deadline_seconds: float | None = None, parallel: int | None = None, breadth_per_step: int | None = None, case_id: str | None = None, should_stop: Callable[[], bool] | None = None, persist: bool = True, passive_only: bool = False, proxy: str | None = None, grant: ContactGrant | None = None, source_names: list[str] | None = None, max_contact: str = CONTACT_ACTIVE, tool_timeout: float | None = None) -> None
```

`max_contact` lowers what [`grant`](estorides_core.discoverer.py.md#discoverjob-grant) allows, never raises it.

With `tool_timeout` each target waits that long for its local tools.

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `runner` | `EntityRunner` |  |  |
| `sink` | `EventSink` |  |  |
| `config` | `PivotConfig` | `PIVOT` |  |
| `policy` | `PivotPolicyConfig \| None` | `None` |  |
| `max_depth` | `int \| None` | `None` |  |
| `max_steps` | `int \| None` | `None` |  |
| `max_entities` | `int \| None` | `None` |  |
| `per_target_timeout` | `float \| None` | `None` |  |
| `deadline_seconds` | `float \| None` | `None` |  |
| `parallel` | `int \| None` | `None` |  |
| `breadth_per_step` | `int \| None` | `None` |  |
| `case_id` | `str \| None` | `None` |  |
| `should_stop` | `Callable[[], bool] \| None` | `None` |  |
| `persist` | `bool` | `True` |  |
| `passive_only` | `bool` | `False` |  |
| `proxy` | `str \| None` | `None` |  |
| `grant` | `ContactGrant \| None` | `None` |  |
| `source_names` | `list[str] \| None` | `None` |  |
| `max_contact` | `str` | `CONTACT_ACTIVE` |  |
| `tool_timeout` | `float \| None` | `None` |  |

*Calls:* [`PivotConfig.clamp_deadline`](estorides_core.config.py.md#pivotconfig-clamp_deadline), [`PivotConfig.clamp_depth`](estorides_core.config.py.md#pivotconfig-clamp_depth), [`PivotConfig.clamp_entities`](estorides_core.config.py.md#pivotconfig-clamp_entities), [`PivotConfig.clamp_parallel`](estorides_core.config.py.md#pivotconfig-clamp_parallel), [`PivotConfig.clamp_steps`](estorides_core.config.py.md#pivotconfig-clamp_steps), [`ContactGrant`](estorides_core.contact_gate.py.md#contactgrant)

*Called by:* [`cmd_pivot`](estorides_cli.py.md#cmd_pivot), [`run_profile`](estorides_cli_catalog.py.md#run_profile), [`create_app`](estorides_web.py.md#create_app)

<a id="pivotengine-run"></a>

#### `PivotEngine.run`

`method` `async` | [estorides_core/pivot_engine.py:280](../../estorides_core/pivot_engine.py#L280)

```python
async def run(self, seed_type: str, seed_value: str) -> PivotResult
```

Execute the cross-search from `(seed_type, seed_value)`.

Returns a [`PivotResult`](#pivotresult). Progress is published incrementally
through the injected sink while the coroutine is in flight.

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `seed_type` | `str` |  |  |
| `seed_value` | `str` |  |  |

**Returns:** `PivotResult`

*Calls:* [`PivotBudget`](#pivotbudget), [`PivotBudget.exhausted`](#pivotbudget-exhausted), [`PivotLead`](#pivotlead), [`PivotResult`](#pivotresult)

*Called by:* [`cmd_pivot`](estorides_cli.py.md#cmd_pivot), [`run_profile`](estorides_cli_catalog.py.md#run_profile), [`create_app`](estorides_web.py.md#create_app)

---

## Protocols

<a id="eventsink"></a>

### `EventSink`

`protocol` | [estorides_core/pivot_engine.py:61](../../estorides_core/pivot_engine.py#L61)

Decorators: `@runtime_checkable`

```python
class EventSink(Protocol)
```

Bases: `Protocol`

Receives engine progress events.

Implementations must not raise.

**Members**

| Member | Kind | Summary |
|---|---|---|
| [`emit`](#eventsink-emit) | method | Publish one event. |

<a id="eventsink-emit"></a>

#### `EventSink.emit`

`method` | [estorides_core/pivot_engine.py:64](../../estorides_core/pivot_engine.py#L64)

```python
def emit(self, event: PivotEvent) -> None
```

Publish one event.

A slow or failing sink must never break a run.

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `event` | `PivotEvent` |  |  |

---

<a id="entityrunner"></a>

### `EntityRunner`

`protocol` | [estorides_core/pivot_engine.py:115](../../estorides_core/pivot_engine.py#L115)

Decorators: `@runtime_checkable`

```python
class EntityRunner(Protocol)
```

Bases: `Protocol`

Runs the OSINT fan-out for a single target.

The engine depends on this narrow port rather than the concrete
Orchestrator, so it can be driven by a stub in tests.

**Members**

| Member | Kind | Summary |
|---|---|---|
| [`run`](#entityrunner-run) | method |  |

<a id="entityrunner-run"></a>

#### `EntityRunner.run`

`method` `async` | [estorides_core/pivot_engine.py:122](../../estorides_core/pivot_engine.py#L122)

```python
async def run(self, query: str, *, parallel: int, timeout: float, deadline: float, on_source_done: Callable[..., None] | None, on_source_result: Callable[..., None] | None, persist: bool, case_id: str | None, passive_only: bool = False, proxy: str | None = None, max_contact: str | None = None, source_names: list[str] | None = None, tool_limits: ToolLimits | None = None, query_type: str | None = None) -> dict[str, Any]
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `query` | `str` |  |  |
| `parallel` | `int` |  |  |
| `timeout` | `float` |  |  |
| `deadline` | `float` |  |  |
| `on_source_done` | `Callable[..., None] \| None` |  |  |
| `on_source_result` | `Callable[..., None] \| None` |  |  |
| `persist` | `bool` |  |  |
| `case_id` | `str \| None` |  |  |
| `passive_only` | `bool` | `False` |  |
| `proxy` | `str \| None` | `None` |  |
| `max_contact` | `str \| None` | `None` |  |
| `source_names` | `list[str] \| None` | `None` |  |
| `tool_limits` | `ToolLimits \| None` | `None` |  |
| `query_type` | `str \| None` | `None` |  |

**Returns:** `dict[str, Any]`

---
