# estorides_core: tool_install

estorides_core: tool_install groups 16 files (py) around ToolError, ToolNotAllowedError, ToolInjectionError, ToolNotFoundError, ToolTimeoutError. estorides_cli_catalog

```mermaid
graph LR
    estorides_core["estorides_core"]
    root["root"]
    tests["tests"]
    estorides_core -- "calls into" --> tests
    root -- "calls into" --> estorides_core
    tests -- "calls into" --> estorides_core
    tests -- "depends on" --> root
```

## estorides_core (7.1)

estorides_core groups 7 files (py) around ToolError, ToolNotAllowedError, ToolInjectionError, ToolNotFoundError, ToolTimeoutError. estorides_core.lan_runner

## root (7.2)

root groups 2 files (py) around cmd_tool_list, cmd_tool_trust, _registry, cmd_tool_doctor, cmd_tool_install. estorides_cli_catalog

## tests (7.3)

tests groups 7 files (py) around _not_flag, test_render_args_safe_inputs_no_metachars, test_render_args_substitution_is_verbatim, test_read_capped_respects_limit, test_parse_tool_output_never_raises. Property-based invariants for estorides_core.system_app_sources.

**Files**:

- estorides_cli_catalog.py
- estorides_core/lan_runner.py
- estorides_core/system_app_sources.py
- estorides_core/tool_catalog.py
- estorides_core/tool_doctor.py
- estorides_core/tool_install.py
- estorides_core/tool_runner.py
- estorides_core/tool_trust.py
- estorides_web_tools.py
- tests/properties/test_system_app_sources_properties.py
- tests/properties/test_tool_catalog_properties.py
- tests/properties/test_tool_runner_properties.py
- tests/test_kali_pack.py
- tests/test_system_app_sources.py
- tests/test_tool_catalog.py
- tests/test_tool_install.py
