# GraphRAG Community Reports

Entities: 4537 | Relationships: 13707 | Communities: 13 | Themes: 5 | Text units: 4379

Query with `readmenator . ask "<question>"` (local: BM25 + Personalized PageRank; global: map-reduce over these reports) or the MCP tool `readmenator.graphrag`.

## Project overview (`root`, root, rating 7.0)

228 files in 13 communities and 5 themes. Highest-impact communities: estorides_core: config (7.0), estorides_core: estorides_web (2.9), estorides_core: source_schema (2.8). God nodes: estorides_core/config.py, estorides_web.py, estorides_core/orchestrator.py, estorides_core/source_loader.py, estorides_core/__init__.py.

- [estorides_core: config] rating 7.0: `estorides_core/config.py` ranks 1 by PageRank, 68 importers, 29 symbols: estorides.config
- [estorides_core: estorides_web] rating 2.9: `estorides_web.py` ranks 1 by PageRank, 22 importers, 93 symbols: estorides.web
- [estorides_core: source_schema] rating 2.8: `estorides_core/source_schema.py` ranks 1 by PageRank, 13 importers, 39 symbols: estorides_core.source_schema
- [estorides_export] rating 2.7: `estorides_core/sqlite_store.py` ranks 1 by PageRank, 5 importers, 8 symbols: estorides_core.sqlite_store
- [estorides_core: graph_bundle] rating 2.4: `estorides_core/__init__.py` ranks 1 by PageRank, 36 importers, 0 symbols: estorides_core.__init__
- [estorides_core: hypothesis_engine] rating 2.3: `estorides_core/reliability_scoring.py` ranks 1 by PageRank, 17 importers, 17 symbols: estorides_core.reliability_scoring
- [estorides_core: tool_install] rating 2.2: `estorides_core/tool_runner.py` ranks 1 by PageRank, 19 importers, 25 symbols: estorides_core.tool_runner
- [estorides_core: entity_resolution] rating 2.2: `estorides_core/entity_extraction.py` ranks 1 by PageRank, 24 importers, 23 symbols: estorides_core.entity_extraction
- Key entities: file:tests/test_security_remediation.py, file:estorides_core/config.py, file:estorides_web.py, sym:estorides_web.py::create_app@258, file:tests/test_source_trial.py, file:tests/test_user_catalog.py
- Children: t0, t1, t2, t3, t4
- Root rating = highest community rating.

## estorides_core: config + estorides_core: estorides_web +7 (`t0`, theme, rating 7.0)

Theme of 9 communities and 183 files: estorides_core: config (32 files, rating 7.0); estorides_core: estorides_web (26 files, rating 2.9); estorides_core: source_schema (23 files, rating 2.8); estorides_export (22 files, rating 2.7); estorides_core: graph_bundle (21 files, rating 2.4); estorides_core: hypothesis_engine (19 files, rating 2.3); estorides_core: tool_install (16 files, rating 2.2); estorides_core: entity_resolution (14 files, rating 2.2); estorides_core: parsers (10 files, rating 2.1).

- [estorides_core: config] `estorides_core/config.py` ranks 1 by PageRank, 68 importers, 29 symbols: estorides.config
- [estorides_core: config] `estorides_core/ssrf_guard.py` ranks 2 by PageRank, 8 importers, 12 symbols: estorides_core.ssrf_guard
- [estorides_core: estorides_web] `estorides_web.py` ranks 1 by PageRank, 22 importers, 93 symbols: estorides.web
- [estorides_core: estorides_web] `estorides_core/web_security.py` ranks 2 by PageRank, 12 importers, 22 symbols: estorides_core.web_security
- [estorides_core: source_schema] `estorides_core/source_schema.py` ranks 1 by PageRank, 13 importers, 39 symbols: estorides_core.source_schema
- [estorides_core: source_schema] `estorides_core/source_loader.py` ranks 2 by PageRank, 28 importers, 29 symbols: estorides_core.source_loader
- [estorides_export] `estorides_core/sqlite_store.py` ranks 1 by PageRank, 5 importers, 8 symbols: estorides_core.sqlite_store
- [estorides_export] `estorides_core/knowledge_graph.py` ranks 2 by PageRank, 10 importers, 19 symbols: estorides_core.knowledge_graph
- Key entities: file:tests/test_security_remediation.py, file:estorides_core/config.py, file:estorides_web.py, sym:estorides_web.py::create_app@258, file:tests/test_source_trial.py, file:tests/test_user_catalog.py, file:static/js/estorides.js, file:estorides_cli.py
- Children: c0, c1, c2, c3, c4, c5, c6, c8, c9
- Theme rating = highest child community rating.

## unassigned files (`t1`, theme, rating 1.6)

Theme of 1 communities and 25 files: unassigned files (25 files, rating 1.6).

- [unassigned files] `.scratchpad/gb_shots.py` ranks 1 by PageRank, 0 importers, 0 symbols.
- [unassigned files] `.scratchpad/gfv2_bridge.py` ranks 2 by PageRank, 0 importers, 0 symbols.
- Key entities: file:static/js/graph_force.js, file:tests/test_target_management.py
- Children: c12
- Theme rating = highest child community rating.

## estorides_core: people_intel (`t2`, theme, rating 1.4)

Theme of 1 communities and 15 files: estorides_core: people_intel (15 files, rating 1.4).

- [estorides_core: people_intel] `estorides_core/cloud_asset_discovery.py` ranks 1 by PageRank, 3 importers, 7 symbols.
- [estorides_core: people_intel] `estorides_core/code_exposure.py` ranks 2 by PageRank, 2 importers, 10 symbols.
- Key entities: file:tests/test_code_exposure.py, file:tests/test_cloud_asset_discovery.py
- Children: c7
- Theme rating = highest child community rating.

## estorides_core: source_health_monitoring (`t3`, theme, rating 0.3)

Theme of 1 communities and 3 files: estorides_core: source_health_monitoring (3 files, rating 0.3).

- [estorides_core: source_health_monitoring] `estorides_core/source_health_monitoring.py` ranks 1 by PageRank, 2 importers, 14 symbols: estorides_core.source_health_monitoring
- [estorides_core: source_health_monitoring] `tests/properties/test_source_health_monitoring_properties.py` ranks 2 by PageRank, 0 importers, 7 symbols: Property-based invariants for estorides_core.source_health_monitoring.
- Key entities: file:tests/test_source_health_monitoring.py, sym:estorides_core/source_health_monitoring.py::SourceHealthInput@98
- Children: c10
- Theme rating = highest child community rating.

## static/js (`t4`, theme, rating 0.2)

Theme of 1 communities and 2 files: static/js (2 files, rating 0.2).

- [static/js] `install.sh` ranks 1 by PageRank, 2 importers, 2 symbols: Bootstrap a venv and install the runtime + optional test dependencies.
- [static/js] `static/js/source_manager.js` ranks 2 by PageRank, 0 importers, 54 symbols: Sources page.
- Key entities: sym:static/js/source_manager.js::strip@165, file:static/js/source_manager.js
- Children: c11
- Theme rating = highest child community rating.

## estorides_core: config (`c0`, community, rating 7.0)

32 files under estorides_core (py 32), mostly utility. Core file estorides_core/config.py (PageRank 0.1264, imported by 68 files): estorides.config Key abstractions: CacheConfig, PivotPolicyConfig, PivotConfig, StreamConfig, ReconFusionConfig, SchemaConfig. Depends on estorides_core: source_schema (12), estorides_core: entity_resolution (7), estorides_core: estorides_web (5). Used by estorides_core: source_schema (16), estorides_core: estorides_web (15), estorides_core: tool_install (15).

- `estorides_core/config.py` ranks 1 by PageRank, 68 importers, 29 symbols: estorides.config
- `estorides_core/ssrf_guard.py` ranks 2 by PageRank, 8 importers, 12 symbols: estorides_core.ssrf_guard
- `estorides_core/orchestrator.py` ranks 3 by PageRank, 22 importers, 24 symbols: estorides_core.orchestrator
- Hotspot `tests/test_security_remediation.py`: 73 symbols, 68 connections (score 0.17).
- Hotspot `estorides_core/config.py`: 29 symbols, 78 connections (score 0.09).
- 4 layer violations, e.g. test_contact_gate.py (testing) -> estorides_web.py (presentation).
- Taint: 11 paths reach this group via requests, urllib.request.
- Key entities: file:tests/test_security_remediation.py, file:estorides_core/config.py, file:estorides_core/orchestrator.py, file:tests/test_contact_gate.py, file:tests/test_monitoring.py, file:tests/test_pagination.py, file:estorides_core/pivot_engine.py, file:tests/test_observation_models.py
- Rating 7.0/10 = 7 x PageRank share 1.00 + 3 x risk 0.00. Internal imports: 76.

## estorides_core: estorides_web (`c1`, community, rating 2.9)

26 files under tests (py 26), mostly testing. Core file estorides_web.py (PageRank 0.0168, imported by 22 files): estorides.web Key abstractions: deco, wrapper, stop, should_stop, status, done. Depends on estorides_core: config (15), estorides_export (10), estorides_core: graph_bundle (5). Used by estorides_core: source_schema (8), estorides_core: config (5), estorides_core: tool_install (4).

- `estorides_web.py` ranks 1 by PageRank, 22 importers, 93 symbols: estorides.web
- `estorides_core/web_security.py` ranks 2 by PageRank, 12 importers, 22 symbols: estorides_core.web_security
- `estorides_core/search_telemetry.py` ranks 3 by PageRank, 5 importers, 22 symbols: estorides.search_telemetry.
- Hotspot `estorides_web.py`: 93 symbols, 134 connections (score 0.24).
- Hotspot `estorides_core/graph_rag_search.py`: 44 symbols, 9 connections (score 0.09).
- Dependency cycle: estorides_web.py -> estorides_web_sources.py -> estorides_web.py.
- 16 layer violations, e.g. estorides_web.py (presentation) -> fusion_store.py (data_access).
- Surprising bridge: app.py <-> test_change_detection_properties.py (6 hops across communities).
- Key entities: file:estorides_web.py, sym:estorides_web.py::create_app@258, sym:estorides_web.py::_rate_limit_decorator@194, sym:estorides_core/job_registry.py::values@105, file:estorides_core/web_security.py, file:estorides_core/graph_rag_search.py, file:estorides_core/search_telemetry.py, sym:estorides_web.py::_provides@85
- Rating 2.9/10 = 7 x PageRank share 0.41 + 3 x risk 0.00. Internal imports: 41.

## estorides_core: source_schema (`c2`, community, rating 2.8)

23 files under estorides_core (py 23), mostly testing. Core file estorides_core/source_schema.py (PageRank 0.0160, imported by 13 files): estorides_core.source_schema Key abstractions: SourceIssue, SourceCheck, SourceInvalid, EntryModel, to_dict, check. Depends on estorides_core: config (16), estorides_core: tool_install (12), estorides_core: estorides_web (8). Used by estorides_core: config (12), estorides_core: tool_install (11), estorides_core: estorides_web (3).

- `estorides_core/source_schema.py` ranks 1 by PageRank, 13 importers, 39 symbols: estorides_core.source_schema
- `estorides_core/source_loader.py` ranks 2 by PageRank, 28 importers, 29 symbols: estorides_core.source_loader
- `estorides_core/declarative_parser.py` ranks 3 by PageRank, 7 importers, 26 symbols: estorides_core.declarative_parser
- Hotspot `tests/test_source_trial.py`: 62 symbols, 37 connections (score 0.14).
- Hotspot `tests/test_user_catalog.py`: 52 symbols, 14 connections (score 0.11).
- Dependency cycle: estorides_web.py -> estorides_web_sources.py -> estorides_web.py.
- 5 layer violations, e.g. test_profiles.py (testing) -> estorides_web.py (presentation).
- Key entities: file:tests/test_source_trial.py, file:tests/test_user_catalog.py, file:estorides_core/source_schema.py, file:tests/test_profiles.py, file:estorides_core/source_loader.py, file:tests/test_declarative_parser.py, file:tests/test_source_schema.py, file:estorides_core/declarative_parser.py
- Rating 2.8/10 = 7 x PageRank share 0.40 + 3 x risk 0.00. Internal imports: 49.

## estorides_export (`c3`, community, rating 2.7)

22 files under tests (py 21, js 1), mostly utility. Core file estorides_core/sqlite_store.py (PageRank 0.0100, imported by 5 files): estorides_core.sqlite_store Key abstractions: SqliteStore, DictMixin, close, to_dict, KnowledgeGraph, load. Depends on estorides_core: config (13), estorides_core: entity_resolution (5), estorides_core: source_schema (3). Used by estorides_core: estorides_web (10), estorides_core: config (4), estorides_core: source_schema (4).

- `estorides_core/sqlite_store.py` ranks 1 by PageRank, 5 importers, 8 symbols: estorides_core.sqlite_store
- `estorides_core/knowledge_graph.py` ranks 2 by PageRank, 10 importers, 19 symbols: estorides_core.knowledge_graph
- `estorides_core/scope.py` ranks 3 by PageRank, 4 importers, 39 symbols: estorides_core.scope
- Hotspot `static/js/estorides.js`: 193 symbols, 1777 connections (score 1.00).
- Hotspot `estorides_cli.py`: 36 symbols, 91 connections (score 0.11).
- Dependency cycle: __init__.py -> encryption.py -> __init__.py.
- 1 layer violations, e.g. test_hardening.py (testing) -> web_security.py (presentation).
- Surprising bridge: test_change_detection_properties.py <-> test_recon_report.py (7 hops across communities).
- Key entities: file:static/js/estorides.js, file:estorides_cli.py, file:estorides_core/scope.py, file:estorides_core/monitoring.py, file:estorides_core/cases.py, file:estorides_core/knowledge_graph.py, sym:static/js/estorides.js::text@341, file:tests/test_recon_report.py
- Rating 2.7/10 = 7 x PageRank share 0.38 + 3 x risk 0.00. Internal imports: 53.

## estorides_core: graph_bundle (`c4`, community, rating 2.4)

21 files under tests (py 21), mostly testing. Core file estorides_core/__init__.py (PageRank 0.0276, imported by 36 files): estorides_core.__init__ Key abstractions: family_color_from_name, node_value, force_settings, build_force_payload, build_ai_context, BundleLayout. Depends on estorides_core: config (4), estorides_core: tool_install (2). Used by estorides_core: config (5), estorides_core: estorides_web (5), estorides_core: source_schema (5).

- `estorides_core/__init__.py` ranks 1 by PageRank, 36 importers, 0 symbols: estorides_core.__init__
- `estorides_core/graph_force.py` ranks 2 by PageRank, 6 importers, 12 symbols: graph_force3d: payload force-graph estilo ReadMenator + contexto IA.
- `estorides_core/graph_bundle.py` ranks 3 by PageRank, 11 importers, 18 symbols: graph_bundle: payload circle 2D + sphere 3D estilo ReadMenator.
- Hotspot `tests/test_aviation.py`: 41 symbols, 5 connections (score 0.09).
- Hotspot `tests/test_graph_bundle.py`: 30 symbols, 34 connections (score 0.07).
- Surprising bridge: test_change_detection_properties.py <-> test_graph_bundle_properties.py (7 hops across communities).
- Key entities: file:tests/test_aviation.py, file:tests/test_data_pack.py, file:tests/test_graph_bundle.py, sym:estorides_core/graph_bundle.py::build_bundle_payload@359, file:estorides_core/__init__.py, file:estorides_core/graph_bundle.py, file:tests/test_airports.py, file:estorides_core/lan_inventory.py
- Rating 2.4/10 = 7 x PageRank share 0.34 + 3 x risk 0.00. Internal imports: 34.

## estorides_core: hypothesis_engine (`c5`, community, rating 2.3)

19 files under tests (py 19), mostly testing. Core file estorides_core/reliability_scoring.py (PageRank 0.0168, imported by 17 files): estorides_core.reliability_scoring Key abstractions: SourceReliability, Credibility, SourceType, ConfidenceInput, ConfidenceResult, declare_source. Depends on estorides_core: config (4), estorides_core: estorides_web (1), estorides_export (1). Used by estorides_core: config (3), estorides_core: estorides_web (2), estorides_core: source_schema (2).

- `estorides_core/reliability_scoring.py` ranks 1 by PageRank, 17 importers, 17 symbols: estorides_core.reliability_scoring
- `estorides_core/ids.py` ranks 2 by PageRank, 6 importers, 1 symbols: estorides_core.ids
- `estorides_core/recon_fusion.py` ranks 3 by PageRank, 4 importers, 19 symbols: estorides_core.recon_fusion
- Hotspot `tests/test_reliability_scoring.py`: 70 symbols, 6 connections (score 0.15).
- Hotspot `tests/test_change_detection.py`: 43 symbols, 6 connections (score 0.09).
- Surprising bridge: test_change_detection_properties.py <-> test_graph_bundle_properties.py (7 hops across communities).
- Key entities: file:tests/test_reliability_scoring.py, file:tests/test_ui_professional.py, file:tests/test_change_detection.py, file:tests/test_recon_fusion.py, file:tests/test_hypothesis_engine.py, file:tests/test_fusion_analytics.py, file:estorides_core/recon_fusion.py, file:estorides_core/fusion_store.py
- Rating 2.3/10 = 7 x PageRank share 0.33 + 3 x risk 0.00. Internal imports: 31.

## estorides_core: tool_install (`c6`, community, rating 2.2)

16 files under estorides_core (py 16), mostly utility. Core file estorides_core/tool_runner.py (PageRank 0.0181, imported by 19 files): estorides_core.tool_runner Key abstractions: ToolError, ToolNotAllowedError, ToolInjectionError, ToolNotFoundError, ToolTimeoutError, ToolResult. Depends on estorides_core: config (15), estorides_core: source_schema (11), estorides_core: estorides_web (4). Used by estorides_core: source_schema (12), estorides_core: config (4), estorides_export (3).

- `estorides_core/tool_runner.py` ranks 1 by PageRank, 19 importers, 25 symbols: estorides_core.tool_runner
- `estorides_core/tool_catalog.py` ranks 2 by PageRank, 13 importers, 15 symbols: estorides_core.tool_catalog
- `estorides_core/tool_install.py` ranks 3 by PageRank, 6 importers, 26 symbols: estorides_core.tool_install
- Hotspot `tests/test_system_app_sources.py`: 55 symbols, 38 connections (score 0.13).
- Hotspot `tests/test_tool_catalog.py`: 40 symbols, 19 connections (score 0.09).
- Dependency cycle: estorides_web.py -> estorides_web_tools.py -> estorides_web.py.
- 1 layer violations, e.g. test_kali_pack.py (testing) -> estorides_web.py (presentation).
- Key entities: file:tests/test_system_app_sources.py, file:estorides_core/tool_runner.py, file:tests/test_kali_pack.py, file:tests/test_tool_catalog.py, file:tests/test_tool_install.py, file:estorides_core/tool_install.py, sym:estorides_core/tool_runner.py::run_tool@288, file:estorides_core/system_app_sources.py
- Rating 2.2/10 = 7 x PageRank share 0.31 + 3 x risk 0.00. Internal imports: 40.

## estorides_core: entity_resolution (`c8`, community, rating 2.2)

14 files under estorides_core (py 14), mostly testing. Core file estorides_core/entity_extraction.py (PageRank 0.0224, imported by 24 files): estorides_core.entity_extraction Key abstractions: Entity, to_dict, normalize_query, coordinates, detect_query_type, extract_from_text. Depends on estorides_core: config (8), estorides_core: source_schema (2), estorides_export (1). Used by estorides_core: config (7), estorides_export (5), estorides_core: estorides_web (4).

- `estorides_core/entity_extraction.py` ranks 1 by PageRank, 24 importers, 23 symbols: estorides_core.entity_extraction
- `estorides_core/plate.py` ranks 2 by PageRank, 7 importers, 9 symbols: Vehicle plate (patente) normalisation and multi-country detection.
- `estorides_core/entity_resolution.py` ranks 3 by PageRank, 4 importers, 39 symbols: estorides_core.entity_resolution
- Hotspot `tests/test_tool_runner.py`: 70 symbols, 18 connections (score 0.15).
- Hotspot `tests/test_entity_resolution.py`: 68 symbols, 11 connections (score 0.14).
- Key entities: file:tests/test_tool_runner.py, file:tests/test_entity_resolution.py, file:estorides_core/entity_resolution.py, file:estorides_core/entity_extraction.py, file:tests/test_plate_osint.py, sym:tests/test_tool_runner.py::run@235, sym:estorides_core/entity_extraction.py::detect_query_type@130, file:estorides_core/validation.py
- Rating 2.2/10 = 7 x PageRank share 0.31 + 3 x risk 0.00. Internal imports: 25.

## estorides_core: parsers (`c9`, community, rating 2.1)

10 files under estorides_core (py 10), mostly utility. Core file estorides_core/aviation.py (PageRank 0.0205, imported by 5 files): estorides_core.aviation Key abstractions: normalize_type_code, classify_aircraft, aircraft_class_label, normalize_squawk, emergency_status, is_emergency. Depends on estorides_core: config (4), estorides_core: source_schema (2), estorides_core: graph_bundle (2). Used by estorides_core: source_schema (3), estorides_core: estorides_web (2), estorides_core: entity_resolution (1).

- `estorides_core/aviation.py` ranks 1 by PageRank, 5 importers, 18 symbols: estorides_core.aviation
- `estorides_core/parsers.py` ranks 2 by PageRank, 14 importers, 75 symbols: estorides_core.parsers
- `estorides_core/aerospace.py` ranks 3 by PageRank, 7 importers, 27 symbols: estorides_core.aerospace
- Hotspot `tests/test_aerospace.py`: 121 symbols, 28 connections (score 0.26).
- Hotspot `estorides_core/parsers.py`: 75 symbols, 36 connections (score 0.17).
- 1 layer violations, e.g. test_aerospace.py (testing) -> estorides_web.py (presentation).
- Taint: 9 paths reach this group via requests.
- Key entities: file:tests/test_aerospace.py, file:tests/test_socmint.py, file:estorides_core/parsers.py, file:estorides_core/feeds.py, file:estorides_core/aerospace.py, file:estorides_core/aviation.py, sym:estorides_core/parsers.py::_d@31, sym:estorides_core/parsers.py::_list@47
- Rating 2.1/10 = 7 x PageRank share 0.30 + 3 x risk 0.00. Internal imports: 27.

## unassigned files (`c12`, community, rating 1.6)

25 files under .scratchpad (py 22, js 2, sh 1), mostly utility. Core file .scratchpad/gb_shots.py (PageRank 0.0021, imported by 0 files). Key abstractions: LanPolicyRequest, LanPolicyDecision, to_dict, requires_consent, max_contact_for, evaluate.

- `.scratchpad/gb_shots.py` ranks 1 by PageRank, 0 importers, 0 symbols.
- `.scratchpad/gfv2_bridge.py` ranks 2 by PageRank, 0 importers, 0 symbols.
- `.scratchpad/gfv2_click.py` ranks 3 by PageRank, 0 importers, 0 symbols.
- Hotspot `static/js/graph_force.js`: 115 symbols, 737 connections (score 0.49).
- Hotspot `static/js/graph_bundle.js`: 66 symbols, 573 connections (score 0.33).
- Key entities: file:static/js/graph_force.js, file:tests/test_target_management.py, file:static/js/graph_bundle.js, sym:static/js/graph_force.js::settings@72, file:tests/test_target_scoring.py, file:tests/test_envutil.py, file:tests/properties/test_target_management_properties.py, file:estorides_core/lan_policy.py
- Rating 1.6/10 = 7 x PageRank share 0.23 + 3 x risk 0.00. Internal imports: 0.

## estorides_core: people_intel (`c7`, community, rating 1.4)

15 files under estorides_core (py 15), mostly utility. Core file estorides_core/cloud_asset_discovery.py (PageRank 0.0042, imported by 3 files). Key abstractions: CloudAsset, CloudAssetDiscoveryResult, CloudAssetDiscoveryError, to_dict, to_dict, generate_bucket_names.

- `estorides_core/cloud_asset_discovery.py` ranks 1 by PageRank, 3 importers, 7 symbols.
- `estorides_core/code_exposure.py` ranks 2 by PageRank, 2 importers, 10 symbols.
- `estorides_core/pdns_monitor.py` ranks 3 by PageRank, 3 importers, 11 symbols.
- Hotspot `tests/test_code_exposure.py`: 21 symbols, 3 connections (score 0.04).
- Hotspot `tests/test_cloud_asset_discovery.py`: 18 symbols, 5 connections (score 0.04).
- Key entities: file:tests/test_code_exposure.py, file:tests/test_cloud_asset_discovery.py, file:tests/test_people_intel.py, file:tests/test_pdns_monitor.py, file:tests/test_tech_fingerprint.py, file:tests/test_supply_chain.py, file:tests/test_vuln_correlation.py, file:estorides_core/supply_chain.py
- Rating 1.4/10 = 7 x PageRank share 0.20 + 3 x risk 0.00. Internal imports: 16.

## estorides_core: source_health_monitoring (`c10`, community, rating 0.3)

3 files under tests/properties (py 3), mostly testing. Core file estorides_core/source_health_monitoring.py (PageRank 0.0057, imported by 2 files): estorides_core.source_health_monitoring Key abstractions: SourceHealthStatus, SourceHealthConfig, SourceHealthInput, SourceHealthResult, DashboardSummary, HealthDashboard.

- `estorides_core/source_health_monitoring.py` ranks 1 by PageRank, 2 importers, 14 symbols: estorides_core.source_health_monitoring
- `tests/properties/test_source_health_monitoring_properties.py` ranks 2 by PageRank, 0 importers, 7 symbols: Property-based invariants for estorides_core.source_health_monitoring.
- `tests/test_source_health_monitoring.py` ranks 3 by PageRank, 0 importers, 52 symbols: BDD tests for estorides_core.source_health_monitoring.
- Hotspot `tests/test_source_health_monitoring.py`: 52 symbols, 5 connections (score 0.11).
- Hotspot `estorides_core/source_health_monitoring.py`: 14 symbols, 8 connections (score 0.03).
- Key entities: file:tests/test_source_health_monitoring.py, sym:estorides_core/source_health_monitoring.py::SourceHealthInput@98, sym:estorides_core/source_health_monitoring.py::compute_health@235, file:estorides_core/source_health_monitoring.py, sym:estorides_core/source_health_monitoring.py::build_dashboard@295, file:tests/properties/test_source_health_monitoring_properties.py, sym:tests/test_source_health_monitoring.py::test_hot_sources_are_healthy@295, sym:estorides_core/source_health_monitoring.py::SourceHealthConfig@42
- Rating 0.3/10 = 7 x PageRank share 0.04 + 3 x risk 0.00. Internal imports: 2.

## static/js (`c11`, community, rating 0.2)

2 files under static/js (js 1, sh 1), mostly utility. Core file install.sh (PageRank 0.0039, imported by 2 files): Bootstrap a venv and install the runtime + optional test dependencies. Key abstractions: install_full, install_minimal, el, api, say, sentence.

- `install.sh` ranks 1 by PageRank, 2 importers, 2 symbols: Bootstrap a venv and install the runtime + optional test dependencies.
- `static/js/source_manager.js` ranks 2 by PageRank, 0 importers, 54 symbols: Sources page.
- Hotspot `static/js/source_manager.js`: 54 symbols, 313 connections (score 0.22).
- Hotspot `install.sh`: 2 symbols, 2 connections (score 0.00).
- Key entities: sym:static/js/source_manager.js::strip@165, file:static/js/source_manager.js, file:install.sh, sym:static/js/source_manager.js::target@391, sym:static/js/source_manager.js::api@55, sym:static/js/source_manager.js::area@280, sym:static/js/source_manager.js::basics@298, sym:static/js/source_manager.js::block@366
- Rating 0.2/10 = 7 x PageRank share 0.03 + 3 x risk 0.00. Internal imports: 2.
