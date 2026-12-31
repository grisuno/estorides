# `estorides_core.knowledge_graph`

> Source: [estorides_core/knowledge_graph.py:1](../../estorides_core/knowledge_graph.py#L1) | language `py` | coverage 43.8% | [API index](../index.md)

estorides_core.knowledge_graph ============================== Persistent in-memory knowledge graph backed by NetworkX.

Nodes = entities (domain, ip, email, person, organisation, cve, etc.)
Edges = relationships discovered between them
   * "observed_by"   entity -> source
   * "resolved_to"   domain -> ip
   * "co_occurs"     entity <-> entity   (appeared in the same response)
   * "mentions"      source -> entity
   * "located_in"    entity -> place
   * "registered_by" domain -> org
   * "has_cve"       ip/port -> cve

GraphML is dumped to disk for analysis in Gephi / Cytoscape / Neo4j.

## Contents

- **Classes:** [`KnowledgeGraph`](#knowledgegraph)
- **Constants:** [`NODE_KIND`](#node_kind), [`CO_OCCUR_EDGE`](#co_occur_edge), [`INTEL_LEVELS`](#intel_levels), [`THREAT_SOURCES`](#threat_sources), [`RESOLVER_RELATIONS`](#resolver_relations)

## Call Graph

Solid arrows stay in this module, dashed arrows leave it.

```mermaid
flowchart LR
    n_estorides_core_knowledge_graph_py__KnowledgeGraph_add_observation(["KnowledgeGraph.add_observation"])
    n_estorides_core_knowledge_graph_py__KnowledgeGraph_add_entity(["KnowledgeGraph.add_entity"])
    n_estorides_core_knowledge_graph_py__KnowledgeGraph_ego_subgraph(["KnowledgeGraph.ego_subgraph"])
    n_estorides_core_knowledge_graph_py__KnowledgeGraph___init__(["KnowledgeGraph.__init__"])
    n_estorides_core_knowledge_graph_py__KnowledgeGraph_add_observation --> n_estorides_core_knowledge_graph_py__KnowledgeGraph_add_entity
    n_estorides_core_knowledge_graph_py__KnowledgeGraph_ego_subgraph --> n_estorides_core_knowledge_graph_py__KnowledgeGraph___init__
```

## Classes

<a id="knowledgegraph"></a>

### `KnowledgeGraph`

`class` | [estorides_core/knowledge_graph.py:92](../../estorides_core/knowledge_graph.py#L92)

```python
class KnowledgeGraph
```

**Attributes**

| Name | Type | Default | Description |
|---|---|---|---|
| [`LAZYOWN_TYPE_MAP`](#knowledgegraph-lazyown_type_map) | `dict[str, str]` | `{'ipv4': 'host', 'ipv6': 'host', 'domain': 'domain', 'cve': 'finding', 'ghsa': 'finding', 'url': 'url', 'email': 'email', 'asn': 'asn', 'mac': 'mac', 'plate': 'vehicle', 'person': 'person', 'org': 'org', 'phone': 'phone', 'phone_e164': 'phone'}` |  |

**Members**

| Member | Kind | Summary |
|---|---|---|
| [`__init__`](#knowledgegraph-__init__) | constructor |  |
| [`load`](#knowledgegraph-load) | classmethod | The graph saved by the last run. networkx reads a file without parallel edges as a plain DiGraph, so the type is restored here. |
| [`add_entity`](#knowledgegraph-add_entity) | method | Insert an entity. |
| [`add_observation`](#knowledgegraph-add_observation) | method | Add every entity + every co-occurrence edge within the same response. |
| [`add_relationship`](#knowledgegraph-add_relationship) | method |  |
| [`export_graphml`](#knowledgegraph-export_graphml) | method |  |
| [`export_json`](#knowledgegraph-export_json) | method |  |
| [`export_lazyown`](#knowledgegraph-export_lazyown) | method | Emit the graph in LazyOwn intel vocabulary (JSON-serializable). |
| [`summary`](#knowledgegraph-summary) | method |  |
| [`top_entities`](#knowledgegraph-top_entities) | method |  |
| [`communities`](#knowledgegraph-communities) | method | Partition entity nodes into communities (clusters). |
| [`intel_level`](#knowledgegraph-intel_level) | method | Classify a node into the intelligence pipeline tier. |
| [`ego_subgraph`](#knowledgegraph-ego_subgraph) | method |  |
| [`neighbours`](#knowledgegraph-neighbours) | method |  |

<a id="knowledgegraph-__init__"></a>

#### `KnowledgeGraph.__init__`

`constructor` | [estorides_core/knowledge_graph.py:93](../../estorides_core/knowledge_graph.py#L93)

```python
def __init__(self, name: str = 'estorides') -> None
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `name` | `str` | `'estorides'` |  |

*Called by:* [`cmd_export_misp`](estorides_cli.py.md#cmd_export_misp), [`cmd_export_stix`](estorides_cli.py.md#cmd_export_stix), [`cmd_graph_export`](estorides_cli.py.md#cmd_graph_export), [`KnowledgeGraph.ego_subgraph`](#knowledgegraph-ego_subgraph), [`Orchestrator.__init__`](estorides_core.orchestrator.py.md#orchestrator-__init__)

<a id="knowledgegraph-load"></a>

#### `KnowledgeGraph.load`

`classmethod` | [estorides_core/knowledge_graph.py:99](../../estorides_core/knowledge_graph.py#L99)

Decorators: `@classmethod`

```python
def load(cls, path: Path) -> KnowledgeGraph
```

The graph saved by the last run. networkx reads a file without parallel edges as a plain DiGraph, so the type is restored here.

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `path` | `Path` |  |  |

**Returns:** `KnowledgeGraph`

*Called by:* [`cmd_export_misp`](estorides_cli.py.md#cmd_export_misp), [`cmd_export_stix`](estorides_cli.py.md#cmd_export_stix), [`cmd_graph_export`](estorides_cli.py.md#cmd_graph_export), [`create_app`](estorides_web.py.md#create_app)

<a id="knowledgegraph-add_entity"></a>

#### `KnowledgeGraph.add_entity`

`method` | [estorides_core/knowledge_graph.py:107](../../estorides_core/knowledge_graph.py#L107)

```python
def add_entity(self, entity: Entity) -> str
```

Insert an entity.

Returns the node id used.

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `entity` | `Entity` |  |  |

**Returns:** `str`

*Called by:* [`KnowledgeGraph.add_observation`](#knowledgegraph-add_observation)

<a id="knowledgegraph-add_observation"></a>

#### `KnowledgeGraph.add_observation`

`method` | [estorides_core/knowledge_graph.py:137](../../estorides_core/knowledge_graph.py#L137)

```python
def add_observation(self, source: str, entities: list[Entity]) -> None
```

Add every entity + every co-occurrence edge within the same response.

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `source` | `str` |  |  |
| `entities` | `list[Entity]` |  |  |

*Calls:* [`KnowledgeGraph.add_entity`](#knowledgegraph-add_entity)

<a id="knowledgegraph-add_relationship"></a>

#### `KnowledgeGraph.add_relationship`

`method` | [estorides_core/knowledge_graph.py:152](../../estorides_core/knowledge_graph.py#L152)

```python
def add_relationship(self, src_type: str, src_value: str, rel: str, dst_type: str, dst_value: str, **attrs: Any) -> None
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `src_type` | `str` |  |  |
| `src_value` | `str` |  |  |
| `rel` | `str` |  |  |
| `dst_type` | `str` |  |  |
| `dst_value` | `str` |  |  |
| `**attrs` | `Any` |  |  |

<a id="knowledgegraph-export_graphml"></a>

#### `KnowledgeGraph.export_graphml`

`method` | [estorides_core/knowledge_graph.py:174](../../estorides_core/knowledge_graph.py#L174)

```python
def export_graphml(self, path: Path | None = None) -> Path
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `path` | `Path \| None` | `None` |  |

**Returns:** `Path`

*Called by:* [`cmd_graph_export`](estorides_cli.py.md#cmd_graph_export)

<a id="knowledgegraph-export_json"></a>

#### `KnowledgeGraph.export_json`

`method` | [estorides_core/knowledge_graph.py:193](../../estorides_core/knowledge_graph.py#L193)

```python
def export_json(self) -> dict[str, Any]
```

**Returns:** `dict[str, Any]`

*Called by:* [`cmd_graph_export`](estorides_cli.py.md#cmd_graph_export)

<a id="knowledgegraph-export_lazyown"></a>

#### `KnowledgeGraph.export_lazyown`

`method` | [estorides_core/knowledge_graph.py:219](../../estorides_core/knowledge_graph.py#L219)

```python
def export_lazyown(self) -> dict[str, Any]
```

Emit the graph in LazyOwn intel vocabulary (JSON-serializable).

**Returns:** `dict[str, Any]`

*Called by:* [`cmd_graph_export`](estorides_cli.py.md#cmd_graph_export)

<a id="knowledgegraph-summary"></a>

#### `KnowledgeGraph.summary`

`method` | [estorides_core/knowledge_graph.py:255](../../estorides_core/knowledge_graph.py#L255)

```python
def summary(self) -> dict[str, Any]
```

**Returns:** `dict[str, Any]`

<a id="knowledgegraph-top_entities"></a>

#### `KnowledgeGraph.top_entities`

`method` | [estorides_core/knowledge_graph.py:273](../../estorides_core/knowledge_graph.py#L273)

```python
def top_entities(self, n: int = 20, by: str = 'degree') -> list[dict[str, Any]]
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `n` | `int` | `20` |  |
| `by` | `str` | `'degree'` |  |

**Returns:** `list[dict[str, Any]]`

<a id="knowledgegraph-communities"></a>

#### `KnowledgeGraph.communities`

`method` | [estorides_core/knowledge_graph.py:293](../../estorides_core/knowledge_graph.py#L293)

```python
def communities(self, nodes: Iterable[str] | None = None) -> dict[str, int]
```

Partition entity nodes into communities (clusters).

Runs greedy modularity on the undirected projection, restricted
to [`nodes`](static.js.graph_force.js.md#nodes) when given and always excluding `source` nodes (whose
fan-out would otherwise collapse every cluster into one). Returns
a `node_id -> community index` map. Falls back to connected
components when modularity cannot be computed (e.g. no edges).

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `nodes` | `Iterable[str] \| None` | `None` |  |

**Returns:** `dict[str, int]`

<a id="knowledgegraph-intel_level"></a>

#### `KnowledgeGraph.intel_level`

`method` | [estorides_core/knowledge_graph.py:324](../../estorides_core/knowledge_graph.py#L324)

```python
def intel_level(self, node_id: str, bridge_nodes: set[str] | None = None) -> str
```

Classify a node into the intelligence pipeline tier.

data                  single corroborating source
information           >= 2 distinct sources
intelligence          cross-cluster bridge or resolved relation
counter_intelligence  sanction/threat/VirusTotal-malicious signal

Higher tiers win. `bridge_nodes` is the set of nodes that sit on
an inter-cluster edge (computed once by the caller).

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `node_id` | `str` |  |  |
| `bridge_nodes` | `set[str] \| None` | `None` |  |

**Returns:** `str`

<a id="knowledgegraph-ego_subgraph"></a>

#### `KnowledgeGraph.ego_subgraph`

`method` | [estorides_core/knowledge_graph.py:369](../../estorides_core/knowledge_graph.py#L369)

```python
def ego_subgraph(self, node_id: str, radius: int = 1) -> KnowledgeGraph
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `node_id` | `str` |  |  |
| `radius` | `int` | `1` |  |

**Returns:** `KnowledgeGraph`

**Raises**

- `KeyError`: (raised in the body, not documented)

*Calls:* [`KnowledgeGraph.__init__`](#knowledgegraph-__init__)

<a id="knowledgegraph-neighbours"></a>

#### `KnowledgeGraph.neighbours`

`method` | [estorides_core/knowledge_graph.py:380](../../estorides_core/knowledge_graph.py#L380)

```python
def neighbours(self, node_id: str, relation: str | None = None) -> list[dict[str, Any]]
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `node_id` | `str` |  |  |
| `relation` | `str \| None` | `None` |  |

**Returns:** `list[dict[str, Any]]`

---

## Constants

<a id="node_kind"></a>

### `NODE_KIND`

`constant` | [estorides_core/knowledge_graph.py:37](../../estorides_core/knowledge_graph.py#L37)

```python
NODE_KIND: dict[str, str]
```

---

<a id="co_occur_edge"></a>

### `CO_OCCUR_EDGE`

`constant` | [estorides_core/knowledge_graph.py:49](../../estorides_core/knowledge_graph.py#L49)

```python
CO_OCCUR_EDGE = 'co_occurs'
```

---

<a id="intel_levels"></a>

### `INTEL_LEVELS`

`constant` | [estorides_core/knowledge_graph.py:53](../../estorides_core/knowledge_graph.py#L53)

```python
INTEL_LEVELS: tuple[str, ...] = ('data', 'information', 'intelligence', 'counter_intelligence')
```

---

<a id="threat_sources"></a>

### `THREAT_SOURCES`

`constant` | [estorides_core/knowledge_graph.py:59](../../estorides_core/knowledge_graph.py#L59)

```python
THREAT_SOURCES
```

---

<a id="resolver_relations"></a>

### `RESOLVER_RELATIONS`

`constant` | [estorides_core/knowledge_graph.py:67](../../estorides_core/knowledge_graph.py#L67)

```python
RESOLVER_RELATIONS
```

---
