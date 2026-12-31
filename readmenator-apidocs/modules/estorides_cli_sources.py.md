# `estorides_cli_sources`

> Source: [estorides_cli_sources.py:1](../../estorides_cli_sources.py#L1) | language `py` | coverage 50.0% | [API index](../index.md)

estorides_cli_sources ===================== ``estorides source``: write, check and try source YAMLs from the terminal.

See ``spec/source_trial.md``.

## Contents

- **Functions:** [`cmd_list`](#cmd_list), [`cmd_validate`](#cmd_validate), [`cmd_new`](#cmd_new), [`cmd_test`](#cmd_test), [`add_parsers`](#add_parsers)

## Call Graph

Solid arrows stay in this module, dashed arrows leave it.

```mermaid
flowchart LR
    n_estorides_cli_sources_py__cmd_validate(["cmd_validate"])
    n_estorides_core_source_schema_py__SourceIssue["source_schema.SourceIssue"]
    n_estorides_core_user_catalog_py__read_yaml_documents["user_catalog.read_yaml_documents"]
    n_estorides_cli_sources_py__cmd_new(["cmd_new"])
    n_estorides_core_source_schema_py__check_name["source_schema.check_name"]
    n_estorides_core_tool_catalog_py__find_tool["tool_catalog.find_tool"]
    n_estorides_cli_sources_py__cmd_test(["cmd_test"])
    n_estorides_core_contact_gate_py__grant_for_seed["contact_gate.grant_for_seed"]
    n_estorides_core_orchestrator_py__Orchestrator___init__["orchestrator.Orchestrator.__init__"]
    n_estorides_core_source_trial_py__try_source["source_trial.try_source"]
    n_estorides_core_validation_py__validate_query["validation.validate_query"]
    n_estorides_cli_sources_py__cmd_validate -.-> n_estorides_core_source_schema_py__SourceIssue
    n_estorides_cli_sources_py__cmd_validate -.-> n_estorides_core_user_catalog_py__read_yaml_documents
    n_estorides_cli_sources_py__cmd_new -.-> n_estorides_core_source_schema_py__check_name
    n_estorides_cli_sources_py__cmd_new -.-> n_estorides_core_tool_catalog_py__find_tool
    n_estorides_cli_sources_py__cmd_test -.-> n_estorides_core_contact_gate_py__grant_for_seed
    n_estorides_cli_sources_py__cmd_test -.-> n_estorides_core_orchestrator_py__Orchestrator___init__
    n_estorides_cli_sources_py__cmd_test -.-> n_estorides_core_source_trial_py__try_source
    n_estorides_cli_sources_py__cmd_test -.-> n_estorides_core_validation_py__validate_query
```

## Functions

<a id="cmd_list"></a>

### `cmd_list`

`function` | [estorides_cli_sources.py:75](../../estorides_cli_sources.py#L75)

```python
def cmd_list(args: argparse.Namespace) -> int
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `args` | `argparse.Namespace` |  |  |

**Returns:** `int`

---

<a id="cmd_validate"></a>

### `cmd_validate`

`function` | [estorides_cli_sources.py:87](../../estorides_cli_sources.py#L87)

```python
def cmd_validate(args: argparse.Namespace) -> int
```

Problems of the files given, or of the whole catalog.

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `args` | `argparse.Namespace` |  |  |

**Returns:** `int`

*Calls:* [`SourceIssue`](estorides_core.source_schema.py.md#sourceissue), [`read_yaml_documents`](estorides_core.user_catalog.py.md#read_yaml_documents)

---

<a id="cmd_new"></a>

### `cmd_new`

`function` | [estorides_cli_sources.py:111](../../estorides_cli_sources.py#L111)

```python
def cmd_new(args: argparse.Namespace) -> int
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `args` | `argparse.Namespace` |  |  |

**Returns:** `int`

*Calls:* [`check_name`](estorides_core.source_schema.py.md#check_name), [`find_tool`](estorides_core.tool_catalog.py.md#find_tool)

---

<a id="cmd_test"></a>

### `cmd_test`

`function` | [estorides_cli_sources.py:151](../../estorides_cli_sources.py#L151)

```python
def cmd_test(args: argparse.Namespace) -> int
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `args` | `argparse.Namespace` |  |  |

**Returns:** `int`

*Calls:* [`grant_for_seed`](estorides_core.contact_gate.py.md#grant_for_seed), [`Orchestrator.__init__`](estorides_core.orchestrator.py.md#orchestrator-__init__), [`try_source`](estorides_core.source_trial.py.md#try_source), [`validate_query`](estorides_core.validation.py.md#validate_query)

---

<a id="add_parsers"></a>

### `add_parsers`

`function` | [estorides_cli_sources.py:181](../../estorides_cli_sources.py#L181)

```python
def add_parsers(sub: Any) -> None
```

Attach the ``source`` command tree to the main parser.

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `sub` | `Any` |  |  |

---
