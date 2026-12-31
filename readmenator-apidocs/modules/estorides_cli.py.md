# `estorides_cli`

> Source: [estorides_cli.py:1](../../estorides_cli.py#L1) | language `py` | coverage 40.7% | [API index](../index.md)

estorides CLI.

Usage:
  estorides "example.com"
  estorides "8.8.8.8" --include-paid
  estorides "user@example.com" --only-sources shodan_internetdb,ipapi_free
  estorides graph --export graphml
  estorides report --query "example.com" --out report.md
  estorides stix --out bundle.json
  estorides serve --port 5050

## Contents

- **Functions:** [`cmd_discover`](#cmd_discover), [`cmd_pivot`](#cmd_pivot), [`ev_pivoted`](#ev_pivoted), [`cmd_run`](#cmd_run), [`cmd_scope`](#cmd_scope), [`cmd_graph_export`](#cmd_graph_export), [`cmd_export_stix`](#cmd_export_stix), [`cmd_export_misp`](#cmd_export_misp), [`cmd_report`](#cmd_report), [`cmd_diff`](#cmd_diff), [`cmd_status`](#cmd_status), [`cmd_fusion`](#cmd_fusion), [`cmd_watch_add`](#cmd_watch_add), [`cmd_watch_list`](#cmd_watch_list), [`cmd_watch_remove`](#cmd_watch_remove), [`cmd_watch_enable`](#cmd_watch_enable), [`cmd_watch_disable`](#cmd_watch_disable), [`cmd_watch_history`](#cmd_watch_history), [`cmd_alerts_test`](#cmd_alerts_test), [`cmd_alerts_channels`](#cmd_alerts_channels), [`cmd_scheduler_start`](#cmd_scheduler_start), [`cmd_scheduler_stop`](#cmd_scheduler_stop), [`cmd_scheduler_status`](#cmd_scheduler_status), [`cmd_serve`](#cmd_serve), [`build_parser`](#build_parser), [`main`](#main)
- **Constants:** [`TOR_DEFAULT_PROXY`](#tor_default_proxy)

## Call Graph

Solid arrows stay in this module, dashed arrows leave it.

```mermaid
flowchart LR
    n_estorides_cli_py__cmd_pivot(["cmd_pivot"])
    n_estorides_cli_py__ev_pivoted(["ev_pivoted"])
    n_estorides_cli_py__build_parser(["build_parser"])
    n_estorides_cli_py__cmd_discover(["cmd_discover"])
    n_estorides_cli_py__cmd_run(["cmd_run"])
    n_estorides_cli_py__main(["main"])
    n_estorides_core_contact_gate_py__grant_for_seed["contact_gate.grant_for_seed"]
    n_estorides_core_discoverer_py__start_discover["discoverer.start_discover"]
    n_estorides_core_entity_extraction_py__detect_query_type["entity_extraction.detect_query_type"]
    n_estorides_core_orchestrator_py__Orchestrator___init__["orchestrator.Orchestrator.__init__"]
    n_estorides_core_pivot_engine_py__PivotEngine___init__["pivot_engine.PivotEngine.__init__"]
    n_estorides_core_pivot_engine_py__PivotEngine_run["pivot_engine.PivotEngine.run"]
    n_estorides_core_validation_py__validate_query["validation.validate_query"]
    n_estorides_cli_catalog_py__run_profile["estorides_cli_catalog.run_profile"]
    n_estorides_core_orchestrator_py__Orchestrator_run["orchestrator.Orchestrator.run"]
    n_estorides_core_tool_runner_py__ToolLimits["tool_runner.ToolLimits"]
    n_estorides_cli_py__cmd_scope(["cmd_scope"])
    n_estorides_core_scope_py__build_report["scope.build_report"]
    n_estorides_core_scope_py__load_assets["scope.load_assets"]
    n_estorides_core_scope_py__load_rules_file["scope.load_rules_file"]
    n_estorides_core_scope_py__write_flat_lists["scope.write_flat_lists"]
    n_estorides_cli_py__cmd_graph_export(["cmd_graph_export"])
    n_estorides_core_knowledge_graph_py__KnowledgeGraph___init__["knowledge_graph.KnowledgeGraph.__init__"]
    n_estorides_core_knowledge_graph_py__KnowledgeGraph_export_graphml["knowledge_graph.KnowledgeGraph.export_graphml"]
    n_estorides_cli_py__cmd_pivot --> n_estorides_cli_py__ev_pivoted
    n_estorides_cli_py__build_parser --> n_estorides_cli_py__cmd_discover
    n_estorides_cli_py__build_parser --> n_estorides_cli_py__cmd_pivot
    n_estorides_cli_py__build_parser --> n_estorides_cli_py__cmd_run
    n_estorides_cli_py__main --> n_estorides_cli_py__build_parser
    n_estorides_cli_py__cmd_discover -.-> n_estorides_core_contact_gate_py__grant_for_seed
    n_estorides_cli_py__cmd_discover -.-> n_estorides_core_discoverer_py__start_discover
    n_estorides_cli_py__cmd_discover -.-> n_estorides_core_entity_extraction_py__detect_query_type
    n_estorides_cli_py__cmd_pivot -.-> n_estorides_core_contact_gate_py__grant_for_seed
    n_estorides_cli_py__cmd_pivot -.-> n_estorides_core_orchestrator_py__Orchestrator___init__
    n_estorides_cli_py__cmd_pivot -.-> n_estorides_core_pivot_engine_py__PivotEngine___init__
    n_estorides_cli_py__cmd_pivot -.-> n_estorides_core_pivot_engine_py__PivotEngine_run
    n_estorides_cli_py__cmd_pivot -.-> n_estorides_core_validation_py__validate_query
    n_estorides_cli_py__cmd_run -.-> n_estorides_cli_catalog_py__run_profile
    n_estorides_cli_py__cmd_run -.-> n_estorides_core_orchestrator_py__Orchestrator___init__
    n_estorides_cli_py__cmd_run -.-> n_estorides_core_orchestrator_py__Orchestrator_run
    n_estorides_cli_py__cmd_run -.-> n_estorides_core_tool_runner_py__ToolLimits
    n_estorides_cli_py__cmd_run -.-> n_estorides_core_validation_py__validate_query
    n_estorides_cli_py__cmd_scope -.-> n_estorides_core_scope_py__build_report
    n_estorides_cli_py__cmd_scope -.-> n_estorides_core_scope_py__load_assets
    n_estorides_cli_py__cmd_scope -.-> n_estorides_core_scope_py__load_rules_file
    n_estorides_cli_py__cmd_scope -.-> n_estorides_core_scope_py__write_flat_lists
    n_estorides_cli_py__cmd_graph_export -.-> n_estorides_core_knowledge_graph_py__KnowledgeGraph___init__
    n_estorides_cli_py__cmd_graph_export -.-> n_estorides_core_knowledge_graph_py__KnowledgeGraph_export_graphml
```

## Functions

<a id="cmd_discover"></a>

### `cmd_discover`

`function` `async` | [estorides_cli.py:102](../../estorides_cli.py#L102)

```python
async def cmd_discover(args: argparse.Namespace) -> int
```

v1.2 — fanout the surface from a seed.

Mirrors the /api/discover/start endpoint but as a CLI subcommand
so an operator can drop a seed in a terminal and walk away.
Streams progress to stdout. The final case is dumped to
--out-json if provided.

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `args` | `argparse.Namespace` |  |  |

**Returns:** `int`

*Calls:* [`grant_for_seed`](estorides_core.contact_gate.py.md#grant_for_seed), [`start_discover`](estorides_core.discoverer.py.md#start_discover), [`detect_query_type`](estorides_core.entity_extraction.py.md#detect_query_type)

*Called by:* [`build_parser`](#build_parser)

---

<a id="cmd_pivot"></a>

### `cmd_pivot`

`function` `async` | [estorides_cli.py:234](../../estorides_cli.py#L234)

```python
async def cmd_pivot(args: argparse.Namespace) -> int
```

Autonomous recursive OSINT loop (plate -> person -> phone/email/web).

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `args` | `argparse.Namespace` |  |  |

**Returns:** `int`

*Calls:* [`ev_pivoted`](#ev_pivoted), [`grant_for_seed`](estorides_core.contact_gate.py.md#grant_for_seed), [`Orchestrator.__init__`](estorides_core.orchestrator.py.md#orchestrator-__init__), [`PivotEngine.__init__`](estorides_core.pivot_engine.py.md#pivotengine-__init__), [`PivotEngine.run`](estorides_core.pivot_engine.py.md#pivotengine-run), [`validate_query`](estorides_core.validation.py.md#validate_query)

*Called by:* [`build_parser`](#build_parser)

---

<a id="ev_pivoted"></a>

### `ev_pivoted`

`function` | [estorides_cli.py:295](../../estorides_cli.py#L295)

```python
def ev_pivoted(events: list[dict[str, Any]], entity: dict[str, Any]) -> bool
```

True when `entity` was also expanded as a pivot lead.

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `events` | `list[dict[str, Any]]` |  |  |
| `entity` | `dict[str, Any]` |  |  |

**Returns:** `bool`

*Called by:* [`cmd_pivot`](#cmd_pivot)

---

<a id="cmd_run"></a>

### `cmd_run`

`function` `async` | [estorides_cli.py:306](../../estorides_cli.py#L306)

```python
async def cmd_run(args: argparse.Namespace) -> int
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `args` | `argparse.Namespace` |  |  |

**Returns:** `int`

*Calls:* [`run_profile`](estorides_cli_catalog.py.md#run_profile), [`Orchestrator.__init__`](estorides_core.orchestrator.py.md#orchestrator-__init__), [`Orchestrator.run`](estorides_core.orchestrator.py.md#orchestrator-run), [`ToolLimits`](estorides_core.tool_runner.py.md#toollimits), [`validate_query`](estorides_core.validation.py.md#validate_query)

*Called by:* [`build_parser`](#build_parser)

---

<a id="cmd_scope"></a>

### `cmd_scope`

`function` | [estorides_cli.py:388](../../estorides_cli.py#L388)

```python
def cmd_scope(args: argparse.Namespace) -> int
```

Classify discovered assets against a program's scope rules.

Reads assets (a `discover --out-json` surface or a flat host list),
applies the in/out-of-scope rules, and emits the in-scope host/IP
lists an operator pipes into the active phase. Out-of-scope assets are
surfaced explicitly so they are never targeted by accident.

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `args` | `argparse.Namespace` |  |  |

**Returns:** `int`

*Calls:* [`build_report`](estorides_core.scope.py.md#build_report), [`load_assets`](estorides_core.scope.py.md#load_assets), [`load_rules_file`](estorides_core.scope.py.md#load_rules_file), [`write_flat_lists`](estorides_core.scope.py.md#write_flat_lists)

---

<a id="cmd_graph_export"></a>

### `cmd_graph_export`

`function` | [estorides_cli.py:434](../../estorides_cli.py#L434)

```python
def cmd_graph_export(args: argparse.Namespace) -> int
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `args` | `argparse.Namespace` |  |  |

**Returns:** `int`

*Calls:* [`KnowledgeGraph.__init__`](estorides_core.knowledge_graph.py.md#knowledgegraph-__init__), [`KnowledgeGraph.export_graphml`](estorides_core.knowledge_graph.py.md#knowledgegraph-export_graphml), [`KnowledgeGraph.export_json`](estorides_core.knowledge_graph.py.md#knowledgegraph-export_json), [`KnowledgeGraph.export_lazyown`](estorides_core.knowledge_graph.py.md#knowledgegraph-export_lazyown), [`KnowledgeGraph.load`](estorides_core.knowledge_graph.py.md#knowledgegraph-load)

---

<a id="cmd_export_stix"></a>

### `cmd_export_stix`

`function` | [estorides_cli.py:462](../../estorides_cli.py#L462)

```python
def cmd_export_stix(args: argparse.Namespace) -> int
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `args` | `argparse.Namespace` |  |  |

**Returns:** `int`

*Calls:* [`KnowledgeGraph.__init__`](estorides_core.knowledge_graph.py.md#knowledgegraph-__init__), [`KnowledgeGraph.load`](estorides_core.knowledge_graph.py.md#knowledgegraph-load)

---

<a id="cmd_export_misp"></a>

### `cmd_export_misp`

`function` | [estorides_cli.py:471](../../estorides_cli.py#L471)

```python
def cmd_export_misp(args: argparse.Namespace) -> int
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `args` | `argparse.Namespace` |  |  |

**Returns:** `int`

*Calls:* [`KnowledgeGraph.__init__`](estorides_core.knowledge_graph.py.md#knowledgegraph-__init__), [`KnowledgeGraph.load`](estorides_core.knowledge_graph.py.md#knowledgegraph-load)

---

<a id="cmd_report"></a>

### `cmd_report`

`function` | [estorides_cli.py:480](../../estorides_cli.py#L480)

```python
def cmd_report(args: argparse.Namespace) -> int
```

Render a Markdown report for a case.

Reads from the case store (so the report reflects what was persisted,
not the volatile in-memory graph). When `--diff <other_id>` is given,
the report also includes a "what's new" section vs the other case.

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `args` | `argparse.Namespace` |  |  |

**Returns:** `int`

*Calls:* [`render_markdown_report`](estorides_export.report.py.md#render_markdown_report)

---

<a id="cmd_diff"></a>

### `cmd_diff`

`function` | [estorides_cli.py:521](../../estorides_cli.py#L521)

```python
def cmd_diff(args: argparse.Namespace) -> int
```

Diff two cases.

CLI twin of /api/cases/diff.

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `args` | `argparse.Namespace` |  |  |

**Returns:** `int`

---

<a id="cmd_status"></a>

### `cmd_status`

`function` | [estorides_cli.py:549](../../estorides_cli.py#L549)

```python
def cmd_status(_: argparse.Namespace) -> int
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `_` | `argparse.Namespace` |  |  |

**Returns:** `int`

*Calls:* [`Orchestrator.__init__`](estorides_core.orchestrator.py.md#orchestrator-__init__)

---

<a id="cmd_fusion"></a>

### `cmd_fusion`

`function` | [estorides_cli.py:556](../../estorides_cli.py#L556)

```python
def cmd_fusion(args: argparse.Namespace) -> int
```

Query the cross-run fusion datastore.

Subactions:
  stats              size of the fused fact base
  sources            YAML catalogue with fetch/ok counters
  entities [TERM]    search fused entities (``--type``, ``--min-sources``)
  entity ID          full fused view of one entity (provenance + props)

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `args` | `argparse.Namespace` |  |  |

**Returns:** `int`

*Calls:* [`open_store`](estorides_core.fusion_store.py.md#open_store)

---

<a id="cmd_watch_add"></a>

### `cmd_watch_add`

`function` | [estorides_cli.py:599](../../estorides_cli.py#L599)

```python
def cmd_watch_add(args: argparse.Namespace) -> int
```

Add a new recurring watch target.

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `args` | `argparse.Namespace` |  |  |

**Returns:** `int`

*Calls:* [`detect_query_type`](estorides_core.entity_extraction.py.md#detect_query_type), [`WatchTarget`](estorides_core.monitoring.py.md#watchtarget)

---

<a id="cmd_watch_list"></a>

### `cmd_watch_list`

`function` | [estorides_cli.py:663](../../estorides_cli.py#L663)

```python
def cmd_watch_list(args: argparse.Namespace) -> int
```

List all watch targets.

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `args` | `argparse.Namespace` |  |  |

**Returns:** `int`

---

<a id="cmd_watch_remove"></a>

### `cmd_watch_remove`

`function` | [estorides_cli.py:683](../../estorides_cli.py#L683)

```python
def cmd_watch_remove(args: argparse.Namespace) -> int
```

Delete a watch target.

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `args` | `argparse.Namespace` |  |  |

**Returns:** `int`

---

<a id="cmd_watch_enable"></a>

### `cmd_watch_enable`

`function` | [estorides_cli.py:695](../../estorides_cli.py#L695)

```python
def cmd_watch_enable(args: argparse.Namespace) -> int
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `args` | `argparse.Namespace` |  |  |

**Returns:** `int`

---

<a id="cmd_watch_disable"></a>

### `cmd_watch_disable`

`function` | [estorides_cli.py:708](../../estorides_cli.py#L708)

```python
def cmd_watch_disable(args: argparse.Namespace) -> int
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `args` | `argparse.Namespace` |  |  |

**Returns:** `int`

---

<a id="cmd_watch_history"></a>

### `cmd_watch_history`

`function` | [estorides_cli.py:720](../../estorides_cli.py#L720)

```python
def cmd_watch_history(args: argparse.Namespace) -> int
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `args` | `argparse.Namespace` |  |  |

**Returns:** `int`

---

<a id="cmd_alerts_test"></a>

### `cmd_alerts_test`

`function` | [estorides_cli.py:741](../../estorides_cli.py#L741)

```python
def cmd_alerts_test(args: argparse.Namespace) -> int
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `args` | `argparse.Namespace` |  |  |

**Returns:** `int`

---

<a id="cmd_alerts_channels"></a>

### `cmd_alerts_channels`

`function` | [estorides_cli.py:753](../../estorides_cli.py#L753)

```python
def cmd_alerts_channels(args: argparse.Namespace) -> int
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `args` | `argparse.Namespace` |  |  |

**Returns:** `int`

---

<a id="cmd_scheduler_start"></a>

### `cmd_scheduler_start`

`function` | [estorides_cli.py:765](../../estorides_cli.py#L765)

```python
def cmd_scheduler_start(args: argparse.Namespace) -> int
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `args` | `argparse.Namespace` |  |  |

**Returns:** `int`

---

<a id="cmd_scheduler_stop"></a>

### `cmd_scheduler_stop`

`function` | [estorides_cli.py:775](../../estorides_cli.py#L775)

```python
def cmd_scheduler_stop(args: argparse.Namespace) -> int
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `args` | `argparse.Namespace` |  |  |

**Returns:** `int`

---

<a id="cmd_scheduler_status"></a>

### `cmd_scheduler_status`

`function` | [estorides_cli.py:785](../../estorides_cli.py#L785)

```python
def cmd_scheduler_status(args: argparse.Namespace) -> int
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `args` | `argparse.Namespace` |  |  |

**Returns:** `int`

---

<a id="cmd_serve"></a>

### `cmd_serve`

`function` | [estorides_cli.py:793](../../estorides_cli.py#L793)

```python
def cmd_serve(args: argparse.Namespace) -> int
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `args` | `argparse.Namespace` |  |  |

**Returns:** `int`

*Calls:* [`create_app`](estorides_web.py.md#create_app)

---

<a id="build_parser"></a>

### `build_parser`

`function` | [estorides_cli.py:810](../../estorides_cli.py#L810)

```python
def build_parser() -> argparse.ArgumentParser
```

**Returns:** `argparse.ArgumentParser`

*Calls:* [`cmd_discover`](#cmd_discover), [`cmd_pivot`](#cmd_pivot), [`cmd_run`](#cmd_run)

*Called by:* [`main`](#main)

---

<a id="main"></a>

### `main`

`function` | [estorides_cli.py:990](../../estorides_cli.py#L990)

```python
def main(argv: list[str] | None = None) -> int
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `argv` | `list[str] \| None` | `None` |  |

**Returns:** `int`

*Calls:* [`build_parser`](#build_parser)

---

## Constants

<a id="tor_default_proxy"></a>

### `TOR_DEFAULT_PROXY`

`constant` | [estorides_cli.py:41](../../estorides_cli.py#L41)

```python
TOR_DEFAULT_PROXY = 'socks5://127.0.0.1:9050'
```

---
