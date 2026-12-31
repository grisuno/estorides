# `estorides_core.ontology`

> Source: [estorides_core/ontology.py:1](../../estorides_core/ontology.py#L1) | language `py` | coverage 42.1% | [API index](../index.md)

estorides_core.ontology ======================= The "centralized ontology engine" — the brain of the platform.

Three things live here:

  SanctionsIndex
    OFAC SDN list, mirrored from OpenSanctions
    (https://www.opensanctions.org/datasets/latest/us_ofac_sdn/targets.simple.csv).
    Loaded on first use, refreshed every 24h, single-flight so
    concurrent requests share one fetch. ~7 MB, low-tens-of-thousands
    of entries. In-memory graph: {entry} by id + by normalised name
    + by alias + by crypto address.

  WikidataCache
    A bounded LRU over the Wikidata SPARQL endpoint. Used to
    canonicalise "Vladimir Putin" → Q7747, "FSB" → Q2084917, etc.
    24h TTL per entry, capped at 10k items to bound memory.

  OntologyEngine
    The orchestrator-facing facade. Exposes:
        - resolve(name) -> candidate sanction matches
        - resolve_crypto_address(addr) -> sanction cross-check
        - check_observation(obs) -> {hits, hits_by_field}
    Designed to be called from a new "post-process" stage that
    decorates each observation with a sanctions verdict before the
    LLM analyst sees it.

This module is deliberately dependency-light (only stdlib). The CSV
parser is hand-rolled and tolerant of double-quoted fields with
embedded commas and newlines — the OpenSanctions export is well-
formed so we don't need `csv` module gymnastics, but we do need the
""" escape" support that the csv module handles. Using the stdlib
reader keeps the dependency surface to zero.

Spec reference: https://www.opensanctions.org/datasets/us_ofac_sdn/

## Contents

- **Classes:** [`SanctionEntry`](#sanctionentry), [`SanctionsIndex`](#sanctionsindex), [`WikidataCache`](#wikidatacache), [`OntologyEngine`](#ontologyengine)
- **Constants:** [`SDN_CSV_URL`](#sdn_csv_url), [`SDN_LOCAL_CACHE`](#sdn_local_cache), [`SDN_TTL_SECONDS`](#sdn_ttl_seconds), [`WIKIDATA_TTL_SECONDS`](#wikidata_ttl_seconds), [`WIKIDATA_LRU_MAX`](#wikidata_lru_max), [`WIKIDATA_ENDPOINT`](#wikidata_endpoint), [`WIKIDATA_UA`](#wikidata_ua)

## Type Diagram

```mermaid
classDiagram
    direction LR
    class SanctionEntry
    SanctionEntry : str id
    SanctionEntry : str schema
    SanctionEntry : str name
    SanctionEntry : list[str] aliases
    SanctionEntry : list[str] countries
    SanctionEntry : list[str] programs
    SanctionEntry : str sanctions
    SanctionEntry : to_dict()
    class SanctionsIndex
    SanctionsIndex : __init__()
    SanctionsIndex : is_ready()
    SanctionsIndex : entries()
    SanctionsIndex : lookup()
    SanctionsIndex : lookup_crypto()
    SanctionsIndex : size()
    class WikidataCache
    WikidataCache : __init__()
    WikidataCache : get()
    WikidataCache : put()
    WikidataCache : stats()
    WikidataCache : clear()
    class OntologyEngine
    OntologyEngine : __init__()
    OntologyEngine : check_observation()
```

## Call Graph

Solid arrows stay in this module, dashed arrows leave it.

```mermaid
flowchart LR
    n_estorides_core_ontology_py__SanctionsIndex_lookup(["SanctionsIndex.lookup"])
    n_estorides_core_ontology_py__SanctionsIndex_entries(["SanctionsIndex.entries"])
    n_estorides_core_ontology_py__SanctionsIndex_lookup_crypto(["SanctionsIndex.lookup_crypto"])
    n_estorides_core_ontology_py__SanctionsIndex_size(["SanctionsIndex.size"])
    n_estorides_core_ontology_py__OntologyEngine___init__(["OntologyEngine.__init__"])
    n_estorides_core_ontology_py__SanctionsIndex___init__(["SanctionsIndex.__init__"])
    n_estorides_core_ontology_py__WikidataCache___init__(["WikidataCache.__init__"])
    n_estorides_core_ontology_py__OntologyEngine_check_observation(["OntologyEngine.check_observation"])
    n_estorides_core_ontology_py__SanctionsIndex_lookup --> n_estorides_core_ontology_py__SanctionsIndex_entries
    n_estorides_core_ontology_py__SanctionsIndex_lookup_crypto --> n_estorides_core_ontology_py__SanctionsIndex_entries
    n_estorides_core_ontology_py__SanctionsIndex_size --> n_estorides_core_ontology_py__SanctionsIndex_entries
    n_estorides_core_ontology_py__OntologyEngine___init__ --> n_estorides_core_ontology_py__SanctionsIndex___init__
    n_estorides_core_ontology_py__OntologyEngine___init__ --> n_estorides_core_ontology_py__WikidataCache___init__
    n_estorides_core_ontology_py__OntologyEngine_check_observation --> n_estorides_core_ontology_py__SanctionsIndex_lookup
```

## Classes

<a id="sanctionentry"></a>

### `SanctionEntry`

`class` `dataclass` | [estorides_core/ontology.py:68](../../estorides_core/ontology.py#L68)

Decorators: `@dataclass`

```python
class SanctionEntry
```

**Attributes**

| Name | Type | Default | Description |
|---|---|---|---|
| [`id`](#sanctionentry-id) | `str` |  |  |
| [`schema`](#sanctionentry-schema) | `str` |  |  |
| [`name`](#sanctionentry-name) | `str` |  |  |
| [`aliases`](#sanctionentry-aliases) | `list[str]` | `field(default_factory=list)` |  |
| [`countries`](#sanctionentry-countries) | `list[str]` | `field(default_factory=list)` |  |
| [`programs`](#sanctionentry-programs) | `list[str]` | `field(default_factory=list)` |  |
| [`sanctions`](#sanctionentry-sanctions) | `str` | `''` |  |

**Members**

| Member | Kind | Summary |
|---|---|---|
| [`to_dict`](#sanctionentry-to_dict) | method |  |

<a id="sanctionentry-to_dict"></a>

#### `SanctionEntry.to_dict`

`method` | [estorides_core/ontology.py:77](../../estorides_core/ontology.py#L77)

```python
def to_dict(self) -> dict[str, Any]
```

**Returns:** `dict[str, Any]`

---

<a id="sanctionsindex"></a>

### `SanctionsIndex`

`class` | [estorides_core/ontology.py:94](../../estorides_core/ontology.py#L94)

```python
class SanctionsIndex
```

In-memory OFAC SDN index with 24h lazy refresh and single-flight load.

The previous design (if any) likely fetched the list on every call
or had no cache; the new design:

  * First call to [`entries`](#sanctionsindex-entries) blocks while the CSV is fetched.
  * Subsequent calls within TTL return the cached snapshot.
  * Concurrent calls during a load share the same in-flight
    promise (single-flight) — never two concurrent fetches.
  * If a refresh fails after the cache has gone stale, we keep
    serving the previous snapshot rather than going blind.

The CSV is downloaded over HTTPS to a temp file, then loaded
into a normalised lookup. We never trust the file path in
the SDN_LOCAL_CACHE to be writable: on permission errors we
log a warning and fall back to in-memory only.

**Members**

| Member | Kind | Summary |
|---|---|---|
| [`__init__`](#sanctionsindex-__init__) | constructor |  |
| [`is_ready`](#sanctionsindex-is_ready) | method |  |
| [`entries`](#sanctionsindex-entries) | method | Return the current snapshot, loading if necessary. |
| [`lookup`](#sanctionsindex-lookup) | method | Find sanction entries whose name or alias matches [`name`](#sanctionentry-name). |
| [`lookup_crypto`](#sanctionsindex-lookup_crypto) | method | Cross-check a BTC/ETH address against the SDN list. |
| [`size`](#sanctionsindex-size) | method |  |

<a id="sanctionsindex-__init__"></a>

#### `SanctionsIndex.__init__`

`constructor` | [estorides_core/ontology.py:113](../../estorides_core/ontology.py#L113)

```python
def __init__(self, *, url: str = SDN_CSV_URL, ttl_seconds: int = SDN_TTL_SECONDS, local_cache_path: str = SDN_LOCAL_CACHE) -> None
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `url` | `str` | `SDN_CSV_URL` |  |
| `ttl_seconds` | `int` | `SDN_TTL_SECONDS` |  |
| `local_cache_path` | `str` | `SDN_LOCAL_CACHE` |  |

*Called by:* [`OntologyEngine.__init__`](#ontologyengine-__init__)

<a id="sanctionsindex-is_ready"></a>

#### `SanctionsIndex.is_ready`

`method` | [estorides_core/ontology.py:129](../../estorides_core/ontology.py#L129)

```python
def is_ready(self) -> bool
```

**Returns:** `bool`

<a id="sanctionsindex-entries"></a>

#### `SanctionsIndex.entries`

`method` | [estorides_core/ontology.py:132](../../estorides_core/ontology.py#L132)

```python
def entries(self) -> list[SanctionEntry]
```

Return the current snapshot, loading if necessary.

**Returns:** `list[SanctionEntry]`

*Called by:* [`SanctionsIndex.lookup`](#sanctionsindex-lookup), [`SanctionsIndex.lookup_crypto`](#sanctionsindex-lookup_crypto), [`SanctionsIndex.size`](#sanctionsindex-size)

<a id="sanctionsindex-lookup"></a>

#### `SanctionsIndex.lookup`

`method` | [estorides_core/ontology.py:138](../../estorides_core/ontology.py#L138)

```python
def lookup(self, name: str) -> list[SanctionEntry]
```

Find sanction entries whose name or alias matches [`name`](#sanctionentry-name).

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `name` | `str` |  |  |

**Returns:** `list[SanctionEntry]`

*Calls:* [`SanctionsIndex.entries`](#sanctionsindex-entries)

*Called by:* [`OntologyEngine.check_observation`](#ontologyengine-check_observation)

<a id="sanctionsindex-lookup_crypto"></a>

#### `SanctionsIndex.lookup_crypto`

`method` | [estorides_core/ontology.py:146](../../estorides_core/ontology.py#L146)

```python
def lookup_crypto(self, address: str) -> list[SanctionEntry]
```

Cross-check a BTC/ETH address against the SDN list.

The OpenSanctions CSV includes a `crypto_address` (BTC) field
on a subset of entries. ETH addresses are stored in the
`ethereum_address` field. The current implementation matches
by alias string for simplicity — the upstream coverage of
crypto is sparse and not the focus of this version. Returns
the entries whose alias list contains the literal address.

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `address` | `str` |  |  |

**Returns:** `list[SanctionEntry]`

*Calls:* [`SanctionsIndex.entries`](#sanctionsindex-entries)

<a id="sanctionsindex-size"></a>

#### `SanctionsIndex.size`

`method` | [estorides_core/ontology.py:163](../../estorides_core/ontology.py#L163)

```python
def size(self) -> int
```

**Returns:** `int`

*Calls:* [`SanctionsIndex.entries`](#sanctionsindex-entries)

---

<a id="wikidatacache"></a>

### `WikidataCache`

`class` | [estorides_core/ontology.py:263](../../estorides_core/ontology.py#L263)

```python
class WikidataCache
```

Bounded LRU cache for Wikidata SPARQL queries.

Keyed by `(query_kind, normalised_value)`. Values are `(fetched_at, payload)`.
Exposes `lookup_label(label)` and `lookup_org(label)` — the two
most common lookups in OSINT workflows.

**Members**

| Member | Kind | Summary |
|---|---|---|
| [`__init__`](#wikidatacache-__init__) | constructor |  |
| [`get`](#wikidatacache-get) | method |  |
| [`put`](#wikidatacache-put) | method |  |
| [`stats`](#wikidatacache-stats) | method |  |
| [`clear`](#wikidatacache-clear) | method |  |

<a id="wikidatacache-__init__"></a>

#### `WikidataCache.__init__`

`constructor` | [estorides_core/ontology.py:271](../../estorides_core/ontology.py#L271)

```python
def __init__(self, *, max_items: int = WIKIDATA_LRU_MAX, ttl: int = WIKIDATA_TTL_SECONDS) -> None
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `max_items` | `int` | `WIKIDATA_LRU_MAX` |  |
| `ttl` | `int` | `WIKIDATA_TTL_SECONDS` |  |

*Called by:* [`OntologyEngine.__init__`](#ontologyengine-__init__)

<a id="wikidatacache-get"></a>

#### `WikidataCache.get`

`method` | [estorides_core/ontology.py:277](../../estorides_core/ontology.py#L277)

```python
def get(self, kind: str, value: str) -> list[dict[str, Any]] | None
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `kind` | `str` |  |  |
| `value` | `str` |  |  |

**Returns:** `list[dict[str, Any]] | None`

<a id="wikidatacache-put"></a>

#### `WikidataCache.put`

`method` | [estorides_core/ontology.py:291](../../estorides_core/ontology.py#L291)

```python
def put(self, kind: str, value: str, payload: list[dict[str, Any]]) -> None
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `kind` | `str` |  |  |
| `value` | `str` |  |  |
| `payload` | `list[dict[str, Any]]` |  |  |

<a id="wikidatacache-stats"></a>

#### `WikidataCache.stats`

`method` | [estorides_core/ontology.py:299](../../estorides_core/ontology.py#L299)

```python
def stats(self) -> dict[str, int]
```

**Returns:** `dict[str, int]`

<a id="wikidatacache-clear"></a>

#### `WikidataCache.clear`

`method` | [estorides_core/ontology.py:303](../../estorides_core/ontology.py#L303)

```python
def clear(self) -> None
```

---

<a id="ontologyengine"></a>

### `OntologyEngine`

`class` | [estorides_core/ontology.py:309](../../estorides_core/ontology.py#L309)

```python
class OntologyEngine
```

Public façade.

Hands out the sanction index and wikidata cache.

**Members**

| Member | Kind | Summary |
|---|---|---|
| [`__init__`](#ontologyengine-__init__) | constructor |  |
| [`check_observation`](#ontologyengine-check_observation) | method | Run a single observation through the ontology. |

<a id="ontologyengine-__init__"></a>

#### `OntologyEngine.__init__`

`constructor` | [estorides_core/ontology.py:312](../../estorides_core/ontology.py#L312)

```python
def __init__(self) -> None
```

*Calls:* [`SanctionsIndex.__init__`](#sanctionsindex-__init__), [`WikidataCache.__init__`](#wikidatacache-__init__)

<a id="ontologyengine-check_observation"></a>

#### `OntologyEngine.check_observation`

`method` | [estorides_core/ontology.py:316](../../estorides_core/ontology.py#L316)

```python
def check_observation(self, observation: dict[str, Any]) -> dict[str, Any]
```

Run a single observation through the ontology.

Returns a dict describing the sanctions verdict:

  {
    "sanctioned": bool,
    "hits": [SanctionEntry.to_dict(), ...],
    "fields": ["registrant_name", "isp", ...]  # which fields matched
  }

The orchestrator attaches this to each observation before the
LLM analyst stage so the system prompt can include a verdict
line ("SANCTIONED — OFAC SDN match on registrant").

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `observation` | `dict[str, Any]` |  |  |

**Returns:** `dict[str, Any]`

*Calls:* [`SanctionsIndex.lookup`](#sanctionsindex-lookup)

---

## Constants

<a id="sdn_csv_url"></a>

### `SDN_CSV_URL`

`constant` | [estorides_core/ontology.py:56](../../estorides_core/ontology.py#L56)

```python
SDN_CSV_URL = 'https://data.opensanctions.org/datasets/latest/us_ofac_sdn/targets.simple.csv'
```

---

<a id="sdn_local_cache"></a>

### `SDN_LOCAL_CACHE`

`constant` | [estorides_core/ontology.py:59](../../estorides_core/ontology.py#L59)

```python
SDN_LOCAL_CACHE: str = str(DATA_DIR / 'ontology_sdn.json')
```

---

<a id="sdn_ttl_seconds"></a>

### `SDN_TTL_SECONDS`

`constant` | [estorides_core/ontology.py:60](../../estorides_core/ontology.py#L60)

```python
SDN_TTL_SECONDS: int = 24 * 60 * 60
```

---

<a id="wikidata_ttl_seconds"></a>

### `WIKIDATA_TTL_SECONDS`

`constant` | [estorides_core/ontology.py:61](../../estorides_core/ontology.py#L61)

```python
WIKIDATA_TTL_SECONDS: int = 24 * 60 * 60
```

---

<a id="wikidata_lru_max"></a>

### `WIKIDATA_LRU_MAX`

`constant` | [estorides_core/ontology.py:62](../../estorides_core/ontology.py#L62)

```python
WIKIDATA_LRU_MAX: int = 10000
```

---

<a id="wikidata_endpoint"></a>

### `WIKIDATA_ENDPOINT`

`constant` | [estorides_core/ontology.py:63](../../estorides_core/ontology.py#L63)

```python
WIKIDATA_ENDPOINT: str = 'https://query.wikidata.org/sparql'
```

---

<a id="wikidata_ua"></a>

### `WIKIDATA_UA`

`constant` | [estorides_core/ontology.py:64](../../estorides_core/ontology.py#L64)

```python
WIKIDATA_UA: str = 'Estorides/1.0 (+open-source OSINT platform; ontology engine)'
```

---
