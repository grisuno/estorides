# `estorides_core.plate`

> Source: [estorides_core/plate.py:1](../../estorides_core/plate.py#L1) | language `py` | coverage 100.0% | [API index](../index.md)

Vehicle plate (patente) normalisation and multi-country detection.

Pure module: no I/O, no network, no code execution. See ``spec/plate_osint.md``.

## Contents

- **Classes:** [`PlateInfo`](#plateinfo)
- **Functions:** [`parse_plate`](#parse_plate), [`detect_plate`](#detect_plate), [`normalize_plate`](#normalize_plate)
- **Constants:** [`SUPPORTED_COUNTRIES`](#supported_countries)

## Call Graph

Solid arrows stay in this module, dashed arrows leave it.

```mermaid
flowchart LR
    n_estorides_core_plate_py__parse_plate(["parse_plate"])
    n_estorides_core_plate_py__PlateInfo(["PlateInfo"])
    n_estorides_core_plate_py__detect_plate(["detect_plate"])
    n_estorides_core_plate_py__normalize_plate(["normalize_plate"])
    n_estorides_core_plate_py__parse_plate --> n_estorides_core_plate_py__PlateInfo
    n_estorides_core_plate_py__detect_plate --> n_estorides_core_plate_py__parse_plate
    n_estorides_core_plate_py__normalize_plate --> n_estorides_core_plate_py__parse_plate
```

## Classes

<a id="plateinfo"></a>

### `PlateInfo`

`class` `dataclass` | [estorides_core/plate.py:106](../../estorides_core/plate.py#L106)

Decorators: `@dataclass(frozen=True)`

```python
class PlateInfo
```

Canonical form of a recognised vehicle plate.

**Attributes**

| Name | Type | Default | Description |
|---|---|---|---|
| [`raw`](#plateinfo-raw) | `str` |  |  |
| [`normalized`](#plateinfo-normalized) | `str` |  |  |
| [`country`](#plateinfo-country) | `str` |  |  |
| [`format`](#plateinfo-format) | `str` |  |  |

---

## Functions

<a id="parse_plate"></a>

### `parse_plate`

`function` | [estorides_core/plate.py:156](../../estorides_core/plate.py#L156)

```python
def parse_plate(text: object) -> PlateInfo | None
```

Recognise a plate, explicit country prefix allowed, else auto-detect.

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `text` | `object` |  |  |

**Returns:** `PlateInfo | None`

*Calls:* [`PlateInfo`](#plateinfo)

*Called by:* [`detect_query_type`](estorides_core.entity_extraction.py.md#detect_query_type), [`extract_structured`](estorides_core.entity_extraction.py.md#extract_structured), [`normalize_query`](estorides_core.entity_extraction.py.md#normalize_query), [`normalize_value`](estorides_core.entity_resolution.py.md#normalize_value), [`Orchestrator.run`](estorides_core.orchestrator.py.md#orchestrator-run), [`detect_plate`](#detect_plate), [`normalize_plate`](#normalize_plate), [`validate_query`](estorides_core.validation.py.md#validate_query)

---

<a id="detect_plate"></a>

### `detect_plate`

`function` | [estorides_core/plate.py:197](../../estorides_core/plate.py#L197)

```python
def detect_plate(text: object) -> PlateInfo | None
```

Alias kept explicit for callers that read like the detector.

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `text` | `object` |  |  |

**Returns:** `PlateInfo | None`

*Calls:* [`parse_plate`](#parse_plate)

---

<a id="normalize_plate"></a>

### `normalize_plate`

`function` | [estorides_core/plate.py:202](../../estorides_core/plate.py#L202)

```python
def normalize_plate(text: object) -> str
```

Canonical compact plate, or empty string when it is not a plate.

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `text` | `object` |  |  |

**Returns:** `str`

*Calls:* [`parse_plate`](#parse_plate)

---

## Constants

<a id="supported_countries"></a>

### `SUPPORTED_COUNTRIES`

`constant` | [estorides_core/plate.py:102](../../estorides_core/plate.py#L102)

```python
SUPPORTED_COUNTRIES: tuple[str, ...] = tuple(sorted(_FORMATS))
```

---
