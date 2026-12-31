# estorides_core: source_schema

estorides_core: source_schema groups 23 files (py) around SourceIssue, to_dict, SourceCheck, SourceInvalid, __init__. estorides_cli_sources

```mermaid
graph LR
    estorides_core["estorides_core"]
    root["root"]
    tests["tests"]
    root -- "calls into" --> estorides_core
    tests -- "calls into" --> estorides_core
    tests -- "depends on" --> root
```

## estorides_core (3.1)

estorides_core groups 8 files (py) around SourceIssue, to_dict, SourceCheck, SourceInvalid, __init__. estorides_core.contact_gate

## root (3.2)

root groups 2 files (py) around _registry, _body, _source_in, _audit, _invalid. estorides_cli_sources

## tests (3.3)

tests groups 13 files (py) around test_never_raises_and_is_never_active_without_consent, test_unrelated_host_is_never_in_scope, test_reading_never_raises, test_a_spec_that_validates_can_run, test_total_and_exclusive. Property tests for contact_gate (spec/contact_gate.md).

**Files**:

- estorides_cli_sources.py
- estorides_core/contact_gate.py
- estorides_core/declarative_parser.py
- estorides_core/profiles.py
- estorides_core/relationship_inference.py
- estorides_core/source_loader.py
- estorides_core/source_schema.py
- estorides_core/source_trial.py
- estorides_core/user_catalog.py
- estorides_web_sources.py
- tests/properties/test_contact_gate_properties.py
- tests/properties/test_declarative_parser_properties.py
- tests/properties/test_source_schema_properties.py
- tests/properties/test_source_trial_properties.py
- tests/properties/test_user_catalog_properties.py
- tests/test_declarative_parser.py
- tests/test_profiles.py
- tests/test_relationship_inference.py
- tests/test_source_loader.py
- tests/test_source_schema.py
- tests/test_source_trial.py
- tests/test_user_catalog.py
- tests/test_user_guide.py
