# estorides_core: config

estorides_core: config groups 32 files (py) around _installed_share, _resolve_dir, _resolve_writable_dir, ensure_data_dirs, ensure_reports_dir. estorides_core.alerter

```mermaid
graph LR
    estorides_core["estorides_core"]
    estorides_llm["estorides_llm"]
    tests["tests"]
    estorides_core -- "calls into" --> estorides_llm
    estorides_llm -- "depends on" --> estorides_core
    estorides_llm -- "calls into" --> tests
    tests -- "calls into" --> estorides_core
```

## estorides_core (1.1)

estorides_core groups 17 files (py) around _installed_share, _resolve_dir, _resolve_writable_dir, ensure_data_dirs, ensure_reports_dir. estorides_core.alerter

## estorides_llm (1.2)

estorides_llm groups 3 files (py) around LLMBackend, __call__, stream_generate, register, deco. estorides_llm

## tests (1.3)

tests groups 12 files (py) around meta_strategy, obs_strategy, entity_strategy, test_observation_round_trip_stability, test_observation_bounded_fields. Property-based invariants for estorides_core.observation_models.

**Files**:

- estorides_core/alerter.py
- estorides_core/async_client.py
- estorides_core/config.py
- estorides_core/discoverer.py
- estorides_core/event_bus.py
- estorides_core/graph_kuzu.py
- estorides_core/intel_resolver.py
- estorides_core/lan_bundle.py
- estorides_core/mitre_attack.py
- estorides_core/observation_models.py
- estorides_core/ontology.py
- estorides_core/orchestrator.py
- estorides_core/osiris_sources.py
- estorides_core/pagination.py
- estorides_core/pivot_engine.py
- estorides_core/ssrf_guard.py
- estorides_core/transforms.py
- estorides_llm/__init__.py
- estorides_llm/intelligence_prompts.py
- estorides_llm/manager.py
- tests/properties/test_observation_models_properties.py
- tests/test_async_client.py
- tests/test_config_env.py
- tests/test_contact_gate.py
- tests/test_event_bus.py
- tests/test_monitoring.py
- tests/test_observation_models.py
- tests/test_opsec_contact.py
- tests/test_pagination.py
- tests/test_security_remediation.py
- tests/test_structured_extraction.py
- tests/test_transforms.py
