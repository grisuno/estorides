# `estorides_core.contact_gate`

> Source: [estorides_core/contact_gate.py:1](../../estorides_core/contact_gate.py#L1) | language `py` | coverage 100.0% | [API index](../index.md)

estorides_core.contact_gate =========================== Consent and scope for sources that touch the target (`contact: active`).

The seed the operator typed defines what their consent covers. A pivot that
wanders off to a third party keeps running, but only with sources that never
connect to that third party. Pure, fail-closed: see ``spec/contact_gate.md``.

## Contents

- **Classes:** [`ContactGrant`](#contactgrant)
- **Functions:** [`seed_scope`](#seed_scope), [`grant_for_seed`](#grant_for_seed), [`grant_from_request`](#grant_from_request)

## Call Graph

Solid arrows stay in this module, dashed arrows leave it.

```mermaid
flowchart LR
    n_estorides_core_contact_gate_py__grant_for_seed(["grant_for_seed"])
    n_estorides_core_contact_gate_py__ContactGrant(["ContactGrant"])
    n_estorides_core_contact_gate_py__seed_scope(["seed_scope"])
    n_estorides_core_contact_gate_py__grant_from_request(["grant_from_request"])
    n_estorides_core_scope_py__CidrRule["scope.CidrRule"]
    n_estorides_core_scope_py__ScopeMatcher___init__["scope.ScopeMatcher.__init__"]
    n_estorides_core_scope_py__WildcardRule["scope.WildcardRule"]
    n_estorides_core_scope_py__normalise_asset["scope.normalise_asset"]
    n_estorides_core_contact_gate_py__ContactGrant_ceiling_for(["ContactGrant.ceiling_for"])
    n_estorides_core_scope_py__ScopeMatcher_classify["scope.ScopeMatcher.classify"]
    n_estorides_core_contact_gate_py__grant_for_seed --> n_estorides_core_contact_gate_py__ContactGrant
    n_estorides_core_contact_gate_py__grant_for_seed --> n_estorides_core_contact_gate_py__seed_scope
    n_estorides_core_contact_gate_py__grant_from_request --> n_estorides_core_contact_gate_py__grant_for_seed
    n_estorides_core_contact_gate_py__seed_scope -.-> n_estorides_core_scope_py__CidrRule
    n_estorides_core_contact_gate_py__seed_scope -.-> n_estorides_core_scope_py__ScopeMatcher___init__
    n_estorides_core_contact_gate_py__seed_scope -.-> n_estorides_core_scope_py__WildcardRule
    n_estorides_core_contact_gate_py__seed_scope -.-> n_estorides_core_scope_py__normalise_asset
    n_estorides_core_contact_gate_py__ContactGrant_ceiling_for -.-> n_estorides_core_scope_py__ScopeMatcher_classify
```

## Classes

<a id="contactgrant"></a>

### `ContactGrant`

`class` `dataclass` | [estorides_core/contact_gate.py:43](../../estorides_core/contact_gate.py#L43)

Decorators: `@dataclass(frozen=True)`

```python
class ContactGrant
```

What the operator allowed, and against which assets.

**Attributes**

| Name | Type | Default | Description |
|---|---|---|---|
| [`active`](#contactgrant-active) | `bool` | `False` |  |
| [`scope`](#contactgrant-scope) | `ScopeMatcher \| None` | `None` |  |

**Members**

| Member | Kind | Summary |
|---|---|---|
| [`ceiling_for`](#contactgrant-ceiling_for) | method | Highest contact class permitted against [`target`](static.js.source_manager.js.md#target). |

<a id="contactgrant-ceiling_for"></a>

#### `ContactGrant.ceiling_for`

`method` | [estorides_core/contact_gate.py:49](../../estorides_core/contact_gate.py#L49)

```python
def ceiling_for(self, target: str) -> str
```

Highest contact class permitted against [`target`](static.js.source_manager.js.md#target).

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `target` | `str` |  |  |

**Returns:** `str`

*Calls:* [`ScopeMatcher.classify`](estorides_core.scope.py.md#scopematcher-classify)

*Called by:* [`try_source`](estorides_core.source_trial.py.md#try_source)

---

## Functions

<a id="seed_scope"></a>

### `seed_scope`

`function` | [estorides_core/contact_gate.py:23](../../estorides_core/contact_gate.py#L23)

```python
def seed_scope(seed: str) -> ScopeMatcher | None
```

Scope covered by consent on `seed`, or None when it names no network.

Rules are built directly instead of through ``scope.parse_rule`` so a
seed can never be read as a regex or wildcard rule.

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `seed` | `str` |  |  |

**Returns:** `ScopeMatcher | None`

*Calls:* [`CidrRule`](estorides_core.scope.py.md#cidrrule), [`ScopeMatcher.__init__`](estorides_core.scope.py.md#scopematcher-__init__), [`WildcardRule`](estorides_core.scope.py.md#wildcardrule), [`normalise_asset`](estorides_core.scope.py.md#normalise_asset)

*Called by:* [`grant_for_seed`](#grant_for_seed)

---

<a id="grant_for_seed"></a>

### `grant_for_seed`

`function` | [estorides_core/contact_gate.py:56](../../estorides_core/contact_gate.py#L56)

```python
def grant_for_seed(seed: str, allowed: object) -> ContactGrant
```

Grant active contact on `seed` and its subdomains when allowed.

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `seed` | `str` |  |  |
| `allowed` | `object` |  |  |

**Returns:** `ContactGrant`

*Calls:* [`ContactGrant`](#contactgrant), [`seed_scope`](#seed_scope)

*Called by:* [`cmd_discover`](estorides_cli.py.md#cmd_discover), [`cmd_pivot`](estorides_cli.py.md#cmd_pivot), [`run_profile`](estorides_cli_catalog.py.md#run_profile), [`cmd_test`](estorides_cli_sources.py.md#cmd_test), [`grant_from_request`](#grant_from_request)

---

<a id="grant_from_request"></a>

### `grant_from_request`

`function` | [estorides_core/contact_gate.py:63](../../estorides_core/contact_gate.py#L63)

```python
def grant_from_request(body: Any, seed: str, lan_ceiling: str | None = None) -> ContactGrant
```

Build the grant for a web run from its JSON body.

For LAN runs `lan_ceiling` (decided by the LAN triple gate) replaces the
body flag, so consenting to one gate never opens the other.

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `body` | `Any` |  |  |
| `seed` | `str` |  |  |
| `lan_ceiling` | `str \| None` | `None` |  |

**Returns:** `ContactGrant`

*Calls:* [`grant_for_seed`](#grant_for_seed)

*Called by:* [`create_app`](estorides_web.py.md#create_app), [`api_sources_test`](estorides_web_sources.py.md#api_sources_test)

---
