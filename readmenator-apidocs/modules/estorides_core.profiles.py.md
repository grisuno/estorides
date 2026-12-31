# `estorides_core.profiles`

> Source: [estorides_core/profiles.py:1](../../estorides_core/profiles.py#L1) | language `py` | coverage 87.5% | [API index](../index.md)

estorides_core.profiles ======================= Ready-made investigations: which sources, how far, for how long.

A profile is data only and never grants contact. See ``spec/profiles.md``.

## Contents

- **Classes:** [`Profile`](#profile), [`ProfileSet`](#profileset)
- **Exceptions:** [`ProfileUnusable`](#profileunusable)
- **Functions:** [`load_profiles`](#load_profiles), [`choose`](#choose), [`engine_options`](#engine_options)

## Type Diagram

```mermaid
classDiagram
    direction LR
    class Profile
    Profile : str name
    Profile : str description
    Profile : list[str] applies_to
    Profile : str contact
    Profile : list[str] sources
    Profile : int depth
    Profile : int max_targets
    Profile : int deadline
    Profile : accepts()
    class ProfileSet
    ProfileSet : dict[str, Profile] profiles
    ProfileSet : list[dict[str, Any]] problems
    class ProfileUnusable
    <<exception>> ProfileUnusable
    class EntryModel
    EntryModel <|-- Profile
```

## Call Graph

Solid arrows stay in this module, dashed arrows leave it.

```mermaid
flowchart LR
    n_estorides_core_profiles_py__load_profiles(["load_profiles"])
    n_estorides_core_profiles_py__ProfileSet(["ProfileSet"])
    n_estorides_core_profiles_py__choose(["choose"])
    n_estorides_core_profiles_py__ProfileUnusable(["ProfileUnusable"])
    n_estorides_core_user_catalog_py__read_yaml_documents["user_catalog.read_yaml_documents"]
    n_estorides_core_user_catalog_py__yaml_paths["user_catalog.yaml_paths"]
    n_estorides_core_profiles_py__load_profiles --> n_estorides_core_profiles_py__ProfileSet
    n_estorides_core_profiles_py__choose --> n_estorides_core_profiles_py__ProfileUnusable
    n_estorides_core_profiles_py__choose --> n_estorides_core_profiles_py__load_profiles
    n_estorides_core_profiles_py__load_profiles -.-> n_estorides_core_user_catalog_py__read_yaml_documents
    n_estorides_core_profiles_py__load_profiles -.-> n_estorides_core_user_catalog_py__yaml_paths
```

## Classes

<a id="profile"></a>

### `Profile`

`class` | [estorides_core/profiles.py:42](../../estorides_core/profiles.py#L42)

```python
class Profile(EntryModel)
```

Bases: [`EntryModel`](estorides_core.source_schema.py.md#entrymodel)

One profile file.

**Attributes**

| Name | Type | Default | Description |
|---|---|---|---|
| [`name`](#profile-name) | `str` |  |  |
| [`description`](#profile-description) | `str` | `Field(min_length=1, max_length=500)` |  |
| [`applies_to`](#profile-applies_to) | `list[str]` | `Field(description='Target types it accepts.')` |  |
| [`contact`](#profile-contact) | `str` | `Field(default=CONTACT_NONE, description='Highest contact it asks for.')` |  |
| [`sources`](#profile-sources) | `list[str]` | `Field(min_length=1, max_length=64)` |  |
| [`depth`](#profile-depth) | `int` | `Field(default=1, ge=1, le=4, description='Jumps from the target.')` |  |
| [`max_targets`](#profile-max_targets) | `int` | `Field(default=10, ge=1, le=200, description='1 looks only at the target.')` |  |
| [`deadline`](#profile-deadline) | `int` | `Field(default=300, ge=10, le=_MAX_DEADLINE_S, description='Seconds for everything.')` |  |

**Members**

| Member | Kind | Summary |
|---|---|---|
| [`accepts`](#profile-accepts) | method |  |

<a id="profile-accepts"></a>

#### `Profile.accepts`

`method` | [estorides_core/profiles.py:58](../../estorides_core/profiles.py#L58)

```python
def accepts(self, query_type: str) -> bool
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `query_type` | `str` |  |  |

**Returns:** `bool`

---

<a id="profileset"></a>

### `ProfileSet`

`class` | [estorides_core/profiles.py:62](../../estorides_core/profiles.py#L62)

```python
class ProfileSet(NamedTuple)
```

Bases: `NamedTuple`

[`problems`](#profileset-problems) has the same shape as `SourceRegistry.problems`.

**Attributes**

| Name | Type | Default | Description |
|---|---|---|---|
| [`profiles`](#profileset-profiles) | `dict[str, Profile]` |  |  |
| [`problems`](#profileset-problems) | `list[dict[str, Any]]` |  |  |

---

## Exceptions

<a id="profileunusable"></a>

### `ProfileUnusable`

`exception` | [estorides_core/profiles.py:69](../../estorides_core/profiles.py#L69)

```python
class ProfileUnusable(ValueError)
```

Bases: `ValueError`

The profile does not exist or does not take this kind of target.

---

## Functions

<a id="load_profiles"></a>

### `load_profiles`

`function` | [estorides_core/profiles.py:100](../../estorides_core/profiles.py#L100)

```python
def load_profiles(registry: SourceRegistry, shipped: Path = PROFILES_DIR, user: Path = USER_PROFILES_DIR) -> ProfileSet
```

Every usable profile; a broken file never hides the others.

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `registry` | `SourceRegistry` |  |  |
| `shipped` | `Path` | `PROFILES_DIR` |  |
| `user` | `Path` | `USER_PROFILES_DIR` |  |

**Returns:** `ProfileSet`

*Calls:* [`ProfileSet`](#profileset), [`read_yaml_documents`](estorides_core.user_catalog.py.md#read_yaml_documents), [`yaml_paths`](estorides_core.user_catalog.py.md#yaml_paths)

*Called by:* [`cmd_profile_list`](estorides_cli_catalog.py.md#cmd_profile_list), [`choose`](#choose), [`create_app`](estorides_web.py.md#create_app)

---

<a id="choose"></a>

### `choose`

`function` | [estorides_core/profiles.py:123](../../estorides_core/profiles.py#L123)

```python
def choose(name: str, query_type: str, registry: SourceRegistry) -> Profile
```

The profile for this target, or ProfileUnusable with the reason.

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `name` | `str` |  |  |
| `query_type` | `str` |  |  |
| `registry` | `SourceRegistry` |  |  |

**Returns:** `Profile`

**Raises**

- [`ProfileUnusable`](#profileunusable): (raised in the body, not documented)

*Calls:* [`ProfileUnusable`](#profileunusable), [`load_profiles`](#load_profiles)

*Called by:* [`run_profile`](estorides_cli_catalog.py.md#run_profile), [`create_app`](estorides_web.py.md#create_app)

---

<a id="engine_options"></a>

### `engine_options`

`function` | [estorides_core/profiles.py:135](../../estorides_core/profiles.py#L135)

```python
def engine_options(profile: Profile) -> dict[str, Any]
```

Arguments for [`PivotEngine`](estorides_core.pivot_engine.py.md#pivotengine) that carry out the profile.

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `profile` | `Profile` |  |  |

**Returns:** `dict[str, Any]`

*Called by:* [`run_profile`](estorides_cli_catalog.py.md#run_profile), [`create_app`](estorides_web.py.md#create_app)

---
