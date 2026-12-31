# `estorides_core.tool_trust`

> Source: [estorides_core/tool_trust.py:1](../../estorides_core/tool_trust.py#L1) | language `py` | coverage 100.0% | [API index](../index.md)

estorides_core.tool_trust ========================= Adding a program of this machine to the catalog: ``estorides tool trust``.

A local act on purpose. No web route reaches this module, so holding the web
token never means running arbitrary programs. See ``spec/tool_catalog.md``.

## Contents

- **Exceptions:** [`TrustRefused`](#trustrefused)
- **Functions:** [`trust`](#trust)

## Type Diagram

```mermaid
classDiagram
    direction LR
    class TrustRefused
    <<exception>> TrustRefused
```

## Call Graph

Solid arrows stay in this module, dashed arrows leave it.

```mermaid
flowchart LR
    n_estorides_core_tool_trust_py__trust(["trust"])
    n_estorides_core_tool_trust_py__TrustRefused(["TrustRefused"])
    n_estorides_core_tool_catalog_py__find_tool["tool_catalog.find_tool"]
    n_estorides_core_tool_catalog_py__is_general_purpose["tool_catalog.is_general_purpose"]
    n_estorides_core_user_catalog_py__YamlFolder___init__["user_catalog.YamlFolder.__init__"]
    n_estorides_core_user_catalog_py__YamlFolder_put["user_catalog.YamlFolder.put"]
    n_estorides_core_tool_trust_py__trust --> n_estorides_core_tool_trust_py__TrustRefused
    n_estorides_core_tool_trust_py__trust -.-> n_estorides_core_tool_catalog_py__find_tool
    n_estorides_core_tool_trust_py__trust -.-> n_estorides_core_tool_catalog_py__is_general_purpose
    n_estorides_core_tool_trust_py__trust -.-> n_estorides_core_user_catalog_py__YamlFolder___init__
    n_estorides_core_tool_trust_py__trust -.-> n_estorides_core_user_catalog_py__YamlFolder_put
```

## Exceptions

<a id="trustrefused"></a>

### `TrustRefused`

`exception` | [estorides_core/tool_trust.py:24](../../estorides_core/tool_trust.py#L24)

```python
class TrustRefused(ValueError)
```

Bases: `ValueError`

The program cannot be a tool; the message says why.

---

## Functions

<a id="trust"></a>

### `trust`

`function` | [estorides_core/tool_trust.py:40](../../estorides_core/tool_trust.py#L40)

```python
def trust(binary: str, *, description: str = '', min_contact: str = CONTACT_ACTIVE) -> ToolSpec
```

Allow sources to run [`binary`](estorides_core.tool_catalog.py.md#toolspec-binary).

Raises [`TrustRefused`](#trustrefused).

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `binary` | `str` |  |  |
| `description` | `str` | `''` |  |
| `min_contact` | `str` | `CONTACT_ACTIVE` |  |

**Returns:** `ToolSpec`

**Raises**

- [`TrustRefused`](#trustrefused): (raised in the body, not documented)

*Calls:* [`find_tool`](estorides_core.tool_catalog.py.md#find_tool), [`is_general_purpose`](estorides_core.tool_catalog.py.md#is_general_purpose), [`TrustRefused`](#trustrefused), [`YamlFolder.__init__`](estorides_core.user_catalog.py.md#yamlfolder-__init__), [`YamlFolder.put`](estorides_core.user_catalog.py.md#yamlfolder-put)

*Called by:* [`cmd_tool_trust`](estorides_cli_catalog.py.md#cmd_tool_trust)

---
