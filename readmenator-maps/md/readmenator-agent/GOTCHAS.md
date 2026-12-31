# Gotchas

## God Nodes (high connectivity)

These files have the most connections. Changes here have high blast radius.

- `estorides_core/config.py` (score: 120.90, imported by 59 files)
- `estorides_web.py` (score: 103.30, imported by 16 files)
- `estorides_core/orchestrator.py` (score: 82.40, imported by 17 files)
- `estorides_core/source_loader.py` (score: 60.90, imported by 24 files)
- `estorides_core/__init__.py` (score: 52.00, imported by 25 files)
- `estorides_cli.py` (score: 51.60, imported by 5 files)
- `estorides_core/entity_extraction.py` (score: 44.30, imported by 19 files)
- `estorides_core/tool_runner.py` (score: 42.50, imported by 17 files)
- `estorides_core/source_schema.py` (score: 37.90, imported by 13 files)

## Blast Radius (change impact)

Editing these files can break the listed number of dependents. Run their tests after any change.

- `estorides_core/config.py` -- 50 direct, 59 total dependents
- `estorides_core/reliability_scoring.py` -- 10 direct, 56 total dependents
- `estorides_core/entity_extraction.py` -- 19 direct, 54 total dependents
- `estorides_core/aerospace.py` -- 2 direct, 51 total dependents
- `estorides_core/ids.py` -- 6 direct, 51 total dependents
- `estorides_core/tool_runner.py` -- 17 direct, 51 total dependents
- `estorides_core/aviation.py` -- 4 direct, 50 total dependents
- `estorides_core/declarative_parser.py` -- 7 direct, 50 total dependents
- `estorides_core/parsers.py` -- 8 direct, 50 total dependents
- `estorides_core/plate.py` -- 7 direct, 50 total dependents

## Hotspots (complexity + centrality)

- `static/js/estorides.js` -- complexity: 1.0, centrality: 1.0, combined: 1.0
- `static/js/graph_force.js` -- complexity: 0.6, centrality: 0.4, combined: 0.5
- `static/js/graph_bundle.js` -- complexity: 0.3, centrality: 0.3, combined: 0.3
- `estorides_web.py` -- complexity: 0.5, centrality: 0.1, combined: 0.2
- `static/js/source_manager.js` -- complexity: 0.3, centrality: 0.2, combined: 0.2
- `estorides_core/parsers.py` -- complexity: 0.4, centrality: 0.0, combined: 0.2
- `estorides_cli.py` -- complexity: 0.2, centrality: 0.1, combined: 0.1
- `estorides_core/feeds.py` -- complexity: 0.2, centrality: 0.0, combined: 0.1
- `estorides_core/graph_rag_search.py` -- complexity: 0.2, centrality: 0.0, combined: 0.1
- `estorides_core/source_schema.py` -- complexity: 0.2, centrality: 0.0, combined: 0.1

## Dependency Cycles

Circular dependencies. Refactor to break the cycle.

- `estorides_export/__init__.py` -> `estorides_export/encryption.py` -> `estorides_export/__init__.py`
- `estorides_export/__init__.py` -> `estorides_export/encryption.py` -> `estorides_export/__init__.py`
- `estorides_web.py` -> `estorides_web_sources.py` -> `estorides_web.py`
- `estorides_web.py` -> `estorides_web_tools.py` -> `estorides_web.py`

## Layer Violations

- `estorides_web.py` (presentation) -> `estorides_core/fusion_store.py` (data_access): presentation must not import data_access
- `tests/properties/test_csp_safe_styles_properties.py` (testing) -> `estorides_core/web_security.py` (presentation): testing must not import presentation
- `tests/test_aerospace.py` (testing) -> `estorides_web.py` (presentation): testing must not import presentation
- `tests/test_auth_gate.py` (testing) -> `estorides_core/web_security.py` (presentation): testing must not import presentation
- `tests/test_auth_gate.py` (testing) -> `estorides_core/web_security.py` (presentation): testing must not import presentation
- `tests/test_contact_gate.py` (testing) -> `estorides_web.py` (presentation): testing must not import presentation
- `tests/test_contact_gate.py` (testing) -> `estorides_web.py` (presentation): testing must not import presentation
- `tests/test_contact_gate.py` (testing) -> `estorides_web.py` (presentation): testing must not import presentation
- `tests/test_csp_safe_styles.py` (testing) -> `estorides_core/web_security.py` (presentation): testing must not import presentation
- `tests/test_csp_safe_styles.py` (testing) -> `estorides_core/web_security.py` (presentation): testing must not import presentation
