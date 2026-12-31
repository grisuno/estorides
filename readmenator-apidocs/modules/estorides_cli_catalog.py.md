# `estorides_cli_catalog`

> Source: [estorides_cli_catalog.py:1](../../estorides_cli_catalog.py#L1) | language `py` | coverage 37.5% | [API index](../index.md)

estorides_cli_catalog ===================== ``estorides tool`` and ``estorides profile``: the YAML catalogs from the terminal.

## Contents

- **Functions:** [`cmd_tool_list`](#cmd_tool_list), [`cmd_tool_trust`](#cmd_tool_trust), [`cmd_tool_doctor`](#cmd_tool_doctor), [`cmd_tool_install`](#cmd_tool_install), [`run_profile`](#run_profile), [`cmd_profile_list`](#cmd_profile_list), [`add_parsers`](#add_parsers)

## Call Graph

Solid arrows stay in this module, dashed arrows leave it.

```mermaid
flowchart LR
    n_estorides_cli_catalog_py__cmd_tool_list(["cmd_tool_list"])
    n_estorides_core_tool_catalog_py__tools["tool_catalog.tools"]
    n_estorides_cli_catalog_py__cmd_tool_trust(["cmd_tool_trust"])
    n_estorides_core_tool_trust_py__trust["tool_trust.trust"]
    n_estorides_cli_catalog_py__cmd_tool_doctor(["cmd_tool_doctor"])
    n_estorides_core_tool_doctor_py__doctor["tool_doctor.doctor"]
    n_estorides_cli_catalog_py__cmd_tool_install(["cmd_tool_install"])
    n_estorides_core_tool_install_py__install_tool["tool_install.install_tool"]
    n_estorides_cli_catalog_py__run_profile(["run_profile"])
    n_estorides_core_contact_gate_py__grant_for_seed["contact_gate.grant_for_seed"]
    n_estorides_core_orchestrator_py__Orchestrator___init__["orchestrator.Orchestrator.__init__"]
    n_estorides_core_pivot_engine_py__PivotEngine___init__["pivot_engine.PivotEngine.__init__"]
    n_estorides_core_pivot_engine_py__PivotEngine_run["pivot_engine.PivotEngine.run"]
    n_estorides_core_profiles_py__choose["profiles.choose"]
    n_estorides_core_profiles_py__engine_options["profiles.engine_options"]
    n_estorides_cli_catalog_py__cmd_profile_list(["cmd_profile_list"])
    n_estorides_core_profiles_py__load_profiles["profiles.load_profiles"]
    n_estorides_cli_catalog_py__cmd_tool_list -.-> n_estorides_core_tool_catalog_py__tools
    n_estorides_cli_catalog_py__cmd_tool_trust -.-> n_estorides_core_tool_trust_py__trust
    n_estorides_cli_catalog_py__cmd_tool_doctor -.-> n_estorides_core_tool_doctor_py__doctor
    n_estorides_cli_catalog_py__cmd_tool_install -.-> n_estorides_core_tool_install_py__install_tool
    n_estorides_cli_catalog_py__run_profile -.-> n_estorides_core_contact_gate_py__grant_for_seed
    n_estorides_cli_catalog_py__run_profile -.-> n_estorides_core_orchestrator_py__Orchestrator___init__
    n_estorides_cli_catalog_py__run_profile -.-> n_estorides_core_pivot_engine_py__PivotEngine___init__
    n_estorides_cli_catalog_py__run_profile -.-> n_estorides_core_pivot_engine_py__PivotEngine_run
    n_estorides_cli_catalog_py__run_profile -.-> n_estorides_core_profiles_py__choose
    n_estorides_cli_catalog_py__run_profile -.-> n_estorides_core_profiles_py__engine_options
    n_estorides_cli_catalog_py__cmd_profile_list -.-> n_estorides_core_profiles_py__load_profiles
```

## Functions

<a id="cmd_tool_list"></a>

### `cmd_tool_list`

`function` | [estorides_cli_catalog.py:28](../../estorides_cli_catalog.py#L28)

```python
def cmd_tool_list(_args: argparse.Namespace) -> int
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `_args` | `argparse.Namespace` |  |  |

**Returns:** `int`

*Calls:* [`tools`](estorides_core.tool_catalog.py.md#tools)

---

<a id="cmd_tool_trust"></a>

### `cmd_tool_trust`

`function` | [estorides_cli_catalog.py:34](../../estorides_cli_catalog.py#L34)

```python
def cmd_tool_trust(args: argparse.Namespace) -> int
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `args` | `argparse.Namespace` |  |  |

**Returns:** `int`

*Calls:* [`trust`](estorides_core.tool_trust.py.md#trust)

---

<a id="cmd_tool_doctor"></a>

### `cmd_tool_doctor`

`function` | [estorides_cli_catalog.py:50](../../estorides_cli_catalog.py#L50)

```python
def cmd_tool_doctor(args: argparse.Namespace) -> int
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `args` | `argparse.Namespace` |  |  |

**Returns:** `int`

*Calls:* [`doctor`](estorides_core.tool_doctor.py.md#doctor)

---

<a id="cmd_tool_install"></a>

### `cmd_tool_install`

`function` | [estorides_cli_catalog.py:65](../../estorides_cli_catalog.py#L65)

```python
def cmd_tool_install(args: argparse.Namespace) -> int
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `args` | `argparse.Namespace` |  |  |

**Returns:** `int`

*Calls:* [`install_tool`](estorides_core.tool_install.py.md#install_tool)

---

<a id="run_profile"></a>

### `run_profile`

`function` `async` | [estorides_cli_catalog.py:88](../../estorides_cli_catalog.py#L88)

```python
async def run_profile(args: argparse.Namespace, query_type: str, proxy: str | None) -> int
```

`estorides run --profile`: naming the target is the consent for it.

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `args` | `argparse.Namespace` |  |  |
| `query_type` | `str` |  |  |
| `proxy` | `str \| None` |  |  |

**Returns:** `int`

*Calls:* [`grant_for_seed`](estorides_core.contact_gate.py.md#grant_for_seed), [`Orchestrator.__init__`](estorides_core.orchestrator.py.md#orchestrator-__init__), [`PivotEngine.__init__`](estorides_core.pivot_engine.py.md#pivotengine-__init__), [`PivotEngine.run`](estorides_core.pivot_engine.py.md#pivotengine-run), [`choose`](estorides_core.profiles.py.md#choose), [`engine_options`](estorides_core.profiles.py.md#engine_options)

*Called by:* [`cmd_run`](estorides_cli.py.md#cmd_run)

---

<a id="cmd_profile_list"></a>

### `cmd_profile_list`

`function` | [estorides_cli_catalog.py:114](../../estorides_cli_catalog.py#L114)

```python
def cmd_profile_list(_args: argparse.Namespace) -> int
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `_args` | `argparse.Namespace` |  |  |

**Returns:** `int`

*Calls:* [`load_profiles`](estorides_core.profiles.py.md#load_profiles)

---

<a id="add_parsers"></a>

### `add_parsers`

`function` | [estorides_cli_catalog.py:124](../../estorides_cli_catalog.py#L124)

```python
def add_parsers(sub: Any) -> None
```

Attach the ``tool`` command tree to the main parser.

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `sub` | `Any` |  |  |

---
