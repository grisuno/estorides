# `estorides_core.plate_web`

> Source: [estorides_core/plate_web.py:1](../../estorides_core/plate_web.py#L1) | language `py` | coverage 80.0% | [API index](../index.md)

Public Chilean plate publication lookup (PatentesChile public data).

``https://patenteschile.cl/p/<prefix>.json`` is the same static JSON the
site's own search uses for the Registro Civil proactive-transparency
publication. It has no key and no owner data; the query is filtered here
so only the requested plate reaches the graph. See ``spec/plate_osint.md``.

## Contents

- **Functions:** [`publication_key`](#publication_key), [`publication_url`](#publication_url), [`parse_publication`](#parse_publication), [`fetch_publication`](#fetch_publication)
- **Constants:** [`PUBLICATION_SOURCE`](#publication_source)

## Call Graph

Solid arrows stay in this module, dashed arrows leave it.

```mermaid
flowchart LR
    n_estorides_core_plate_web_py__publication_url(["publication_url"])
    n_estorides_core_plate_web_py__publication_key(["publication_key"])
    n_estorides_core_plate_web_py__fetch_publication(["fetch_publication"])
    n_estorides_core_plate_web_py__parse_publication(["parse_publication"])
    n_estorides_core_plate_web_py__publication_url --> n_estorides_core_plate_web_py__publication_key
    n_estorides_core_plate_web_py__fetch_publication --> n_estorides_core_plate_web_py__parse_publication
    n_estorides_core_plate_web_py__fetch_publication --> n_estorides_core_plate_web_py__publication_key
    n_estorides_core_plate_web_py__fetch_publication --> n_estorides_core_plate_web_py__publication_url
```

## Functions

<a id="publication_key"></a>

### `publication_key`

`function` | [estorides_core/plate_web.py:41](../../estorides_core/plate_web.py#L41)

```python
def publication_key(plate: str) -> str | None
```

Official publication key for a Chilean plate (motorcycle padding).

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `plate` | `str` |  |  |

**Returns:** `str | None`

*Called by:* [`fetch_publication`](#fetch_publication), [`publication_url`](#publication_url)

---

<a id="publication_url"></a>

### `publication_url`

`function` | [estorides_core/plate_web.py:53](../../estorides_core/plate_web.py#L53)

```python
def publication_url(plate: str) -> str | None
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `plate` | `str` |  |  |

**Returns:** `str | None`

*Calls:* [`publication_key`](#publication_key)

*Called by:* [`fetch_publication`](#fetch_publication)

---

<a id="parse_publication"></a>

### `parse_publication`

`function` | [estorides_core/plate_web.py:72](../../estorides_core/plate_web.py#L72)

```python
def parse_publication(data: Any, plate: str, key: str) -> dict[str, Any]
```

Filter one plate out of a ``/p/<prefix>.json`` payload.

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `data` | `Any` |  |  |
| `plate` | `str` |  |  |
| `key` | `str` |  |  |

**Returns:** `dict[str, Any]`

*Called by:* [`fetch_publication`](#fetch_publication)

---

<a id="fetch_publication"></a>

### `fetch_publication`

`function` `async` | [estorides_core/plate_web.py:94](../../estorides_core/plate_web.py#L94)

```python
async def fetch_publication(client: Any, plate: str) -> tuple[dict[str, Any], Any, Any, dict[str, Any]] | None
```

Fetch and filter the public publication JSON for a Chilean plate.

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `client` | `Any` |  |  |
| `plate` | `str` |  |  |

**Returns:** `tuple[dict[str, Any], Any, Any, dict[str, Any]] | None`

*Calls:* [`parse_publication`](#parse_publication), [`publication_key`](#publication_key), [`publication_url`](#publication_url)

---

## Constants

<a id="publication_source"></a>

### `PUBLICATION_SOURCE`

`constant` | [estorides_core/plate_web.py:15](../../estorides_core/plate_web.py#L15)

```python
PUBLICATION_SOURCE: dict[str, Any]
```

---
