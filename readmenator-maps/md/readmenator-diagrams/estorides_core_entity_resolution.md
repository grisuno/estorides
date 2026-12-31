# estorides_core: entity_resolution

estorides_core: entity_resolution groups 14 files (py) around Entity, to_dict, _looks_like_phone, normalize_query, coordinates. estorides_core.entity_extraction

```mermaid
graph LR
    estorides_core["estorides_core"]
    tests["tests"]
    tests -- "calls into" --> estorides_core
```

## estorides_core (9.1)

estorides_core groups 7 files (py) around Entity, to_dict, _looks_like_phone, normalize_query, coordinates. estorides_core.entity_extraction

## tests (9.2)

tests groups 7 files (py) around test_parse_plate_is_total_and_idempotent, test_structured_extraction_treats_plate_payloads_as_data, TestEE1TypesFilter, test_none_means_all, test_empty_list_means_nothing. Property fuzzing for spec/plate_osint.md (doctrine §6).

**Files**:

- estorides_core/entity_extraction.py
- estorides_core/entity_resolution.py
- estorides_core/entity_store.py
- estorides_core/plate.py
- estorides_core/plate_web.py
- estorides_core/transliteration.py
- estorides_core/validation.py
- tests/properties/test_plate_osint_properties.py
- tests/test_entity_extraction.py
- tests/test_entity_resolution.py
- tests/test_plate_osint.py
- tests/test_query_intent.py
- tests/test_source_routing.py
- tests/test_tool_runner.py
