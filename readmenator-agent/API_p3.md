# API (page 3 of 4)
Previous: [API_p2.md](API_p2.md)

## estorides_core/web_security.py
Imported by: `estorides_web.py`, `estorides_web_sources.py`, `estorides_web_tools.py`, `tests/properties/test_csp_safe_styles_properties.py`, `tests/test_auth_gate.py`, `tests/test_csp_safe_styles.py`, `tests/test_hardening.py`, `tests/test_map_basemap.py`, `tests/test_security_remediation.py`, `tests/test_web_helpers.py`
- `build_https_url` (function) `estorides_core/web_security.py:58` `def build_https_url(public_host, path, query_string)` -- Build a safe HTTPS redirect target from a trusted host and client path.
- `WebSecurityConfig.is_cors_enabled` (method) `estorides_core/web_security.py:128` `def is_cors_enabled(self)`
- `WebSecurityConfig.is_origin_allowed` (method) `estorides_core/web_security.py:132` `def is_origin_allowed(self)` -- CORS is opt-in; this is the runtime check used by the after_request hook.
- `load_security_config` (function) `estorides_core/web_security.py:144` `def load_security_config()` -- Resolve the security policy from env vars.
- `install_security` (function) `estorides_core/web_security.py:169` `def install_security(app, cfg)` -- Wire security middleware into a Flask app.
- `make_auth_gate` (function) `estorides_core/web_security.py:322` `def make_auth_gate()` -- Build the auth gate from the current environment.
- `AuthGate.enabled` (method) `estorides_core/web_security.py:352` `def enabled(self)`
- `AuthGate.check` (method) `estorides_core/web_security.py:355` `def check(self)`
- `AuthGate.auth_meta_for_index` (method) `estorides_core/web_security.py:363` `def auth_meta_for_index(self)` -- Token to embed in `index.html` so the UI can auto-authenticate.
- `AuthGate.issue_session_cookie_kwargs` (method) `estorides_core/web_security.py:372` `def issue_session_cookie_kwargs(self)` -- Arguments for `set_cookie` to install the session cookie.
- `require_auth` (function) `estorides_core/web_security.py:389` `def require_auth(view)` -- Decorator: enforce the bearer-token gate on a view.
- `wrapper` (function) `estorides_core/web_security.py:403` `def wrapper()`
- `install_auth_gate` (function) `estorides_core/web_security.py:422` `def install_auth_gate(app, gate)` -- Attach the gate to a Flask app and a module-level slot.
- `auto_generated_token` (function) `estorides_core/web_security.py:445` `def auto_generated_token()` -- Return the auto-generated token (None if user set ESTORIDES_AUTH_TOKEN manually).

## estorides_export/encryption.py
Depends on: `estorides_core/knowledge_graph.py`, `estorides_export/__init__.py`
Imported by: `estorides_export/__init__.py`, `estorides_web.py`, `tests/test_encrypted_export.py`
- `encrypt_file` (function) `estorides_export/encryption.py:50` `def encrypt_file(plaintext_path, recipient_pubkey)` -- Encrypt `plaintext_path` to `<plaintext_path>.age` for the recipient.
- `export_stix_encrypted` (function) `estorides_export/encryption.py:99` `def export_stix_encrypted(kg, recipient_pubkey, path)` -- Build the STIX bundle, write to disk, encrypt to <path>.age.
- `export_misp_encrypted` (function) `estorides_export/encryption.py:127` `def export_misp_encrypted(kg, recipient_pubkey, path)`

## estorides_export/misp.py
Depends on: `estorides_core/config.py`, `estorides_core/knowledge_graph.py`
Imported by: `estorides_export/__init__.py`
- `event_from_graph` (function) `estorides_export/misp.py:36` `def event_from_graph(kg)`
- `export` (function) `estorides_export/misp.py:79` `def export(kg, path)`

## estorides_export/recon_report.py
Imported by: `estorides_export/__init__.py`, `tests/test_recon_report.py`
- `ReportMetadata.to_dict` (method) `estorides_export/recon_report.py:35` `def to_dict(self)`
- `ReportSection.to_dict` (method) `estorides_export/recon_report.py:46` `def to_dict(self)`
- `ReportResult.to_dict` (method) `estorides_export/recon_report.py:57` `def to_dict(self)`
- `redact_sensitive` (function) `estorides_export/recon_report.py:61` `def redact_sensitive(text)`
- `build_subdomain_tree` (function) `estorides_export/recon_report.py:67` `def build_subdomain_tree(subdomains)`
- `build_executive_summary` (function) `estorides_export/recon_report.py:92` `def build_executive_summary(critical_findings, total_targets, domain, classification)`
- `generate_report` (function) `estorides_export/recon_report.py:115` `def generate_report(query, target_scoring, metadata)`

## estorides_export/report.py
Imported by: `estorides_cli.py`, `estorides_export/__init__.py`, `static/js/estorides.js`, `tests/test_hardening.py`
- `render_markdown_report` (function) `estorides_export/report.py:197` `def render_markdown_report(case, entities, sources_queried, sources_succeeded, diff)` -- Build a Markdown report for `case`.

## estorides_export/stix.py
Depends on: `estorides_core/config.py`, `estorides_core/knowledge_graph.py`
Imported by: `estorides_export/__init__.py`
- `bundle_from_graph` (function) `estorides_export/stix.py:55` `def bundle_from_graph(kg)`
- `export` (function) `estorides_export/stix.py:145` `def export(kg, path)`

## estorides_llm/intelligence_prompts.py
Imported by: `estorides_llm/manager.py`
- `format_context` (function) `estorides_llm/intelligence_prompts.py:97` `def format_context(sources)` -- Render a list of observation dicts into a context block for the LLM.

## estorides_llm/manager.py
Depends on: `estorides_core/config.py`, `estorides_llm/intelligence_prompts.py`
Imported by: `estorides_llm/__init__.py`
- `LLMBackend.__call__` (method) `estorides_llm/manager.py:69` `def __call__(self, prompt, context, max_tokens, temperature, request_timeout)` -- Return (content, model_id).
- `LLMBackend.stream_generate` (method) `estorides_llm/manager.py:80` `def stream_generate(self, prompt, context, model, temperature, request_timeout)` -- Optional: stream (kind, text) chunks.
- `register` (function) `estorides_llm/manager.py:97` `def register(name)` -- Decorator: register a backend under `name`.
- `deco` (function) `estorides_llm/manager.py:105` `def deco(backend_or_cls)`
- `OllamaBackend.get_status` (method) `estorides_llm/manager.py:124` `def get_status()` -- Return available ollama models and reachability status.
- `OllamaBackend.stream_generate` (method) `estorides_llm/manager.py:188` `def stream_generate(self, prompt, context, model, temperature, request_timeout)` -- Stream an ollama response as (kind, text) chunks.
- `OllamaBackend.__call__` (method) `estorides_llm/manager.py:230` `def __call__(self, prompt, context, max_tokens, temperature, request_timeout)`
- `_OpenAICompatibleBackend.__call__` (method) `estorides_llm/manager.py:281` `def __call__(self, prompt, context, max_tokens, temperature, request_timeout)`
- `AnthropicBackend.__call__` (method) `estorides_llm/manager.py:329` `def __call__(self, prompt, context, max_tokens, temperature, request_timeout)`
- `LLMManager.__init__` (method) `estorides_llm/manager.py:370` `def __init__(self)`
- `LLMManager.generate` (method) `estorides_llm/manager.py:386` `def generate(self, prompt)` -- Try each backend in priority order; return the first that succeeds.
- `LLMManager.get_ollama_status` (method) `estorides_llm/manager.py:427` `def get_ollama_status(self)` -- Return ollama reachability and available models.
- `LLMManager.stream` (method) `estorides_llm/manager.py:435` `def stream(self, prompt)` -- Stream an analysis from a specific ollama model.

## estorides_web.py
Depends on: `estorides_core/__init__.py`, `estorides_core/alerter.py`, `estorides_core/audit.py`, `estorides_core/cases.py`, `estorides_core/config.py`, `estorides_core/contact_gate.py`, `estorides_core/discoverer.py`, `estorides_core/entity_extraction.py`, `estorides_core/feeds.py`, `estorides_core/fusion_analytics.py`, `estorides_core/fusion_store.py`, `estorides_core/graph_force.py`, `estorides_core/graph_kuzu.py`, `estorides_core/graph_rag_search.py`, `estorides_core/intel_resolver.py`, `estorides_core/job_registry.py`, `estorides_core/knowledge_graph.py`, `estorides_core/lan_web.py`, `estorides_core/monitoring.py`, `estorides_core/openapi.py`, `estorides_core/ops_observability.py`, `estorides_core/orchestrator.py`, `estorides_core/pivot_engine.py`, `estorides_core/profiles.py`, `estorides_core/search_telemetry.py`, `estorides_core/socmint.py`, `estorides_core/transforms.py`, `estorides_core/validation.py`, `estorides_core/web_security.py`, `estorides_export/__init__.py`, `estorides_export/encryption.py`, `estorides_web_sources.py`, `estorides_web_tools.py`
Imported by: `estorides_cli.py`, `estorides_web_sources.py`, `estorides_web_tools.py`, `tests/test_aerospace.py`, `tests/test_contact_gate.py`, `tests/test_graph_rag_search.py`, `tests/test_kali_pack.py`, `tests/test_openapi.py`, `tests/test_ops_observability.py`, `tests/test_profiles.py`, `tests/test_source_trial.py`, `tests/test_user_catalog.py`, `tests/test_web_helpers.py`, `tests/test_web_tools_blueprint.py`, `tools/sync_docs.py`, `wsgi.py`
- `deco` (function) `estorides_web.py:92` `def deco(view)`
- `wrapper` (function) `estorides_web.py:94` `def wrapper()`
- `_RunStreamJob.__init__` (method) `estorides_web.py:159` `def __init__(self, job_id, query, query_type, case_id)`
- `_RunStreamJob.stop` (method) `estorides_web.py:168` `def stop(self)`
- `_RunStreamJob.should_stop` (method) `estorides_web.py:171` `def should_stop(self)`
- `_RunStreamJob.status` (method) `estorides_web.py:175` `def status(self)`
- `_RunStreamJob.done` (method) `estorides_web.py:179` `def done(self)`
- `deco` (function) `estorides_web.py:201` `def deco(view)`
- `wrapper` (function) `estorides_web.py:203` `def wrapper()`
- `create_app` (function) `estorides_web.py:258` `def create_app()`
- `healthz` (function) `estorides_web.py:297` `def healthz()` -- Return liveness without auth for container probes.
- `readyz` (function) `estorides_web.py:308` `def readyz()` -- Return readiness based on source registry state.
- `metrics` (function) `estorides_web.py:322` `def metrics()` -- Return Prometheus text counters for this process.
- `openapi_doc` (function) `estorides_web.py:329` `def openapi_doc()` -- Return the generated OpenAPI document for this app.
- `index` (function) `estorides_web.py:334` `def index()`
- `api_status` (function) `estorides_web.py:355` `def api_status()`
- `api_ollama_status` (function) `estorides_web.py:361` `def api_ollama_status()`
- `api_run` (function) `estorides_web.py:367` `def api_run()`
- `api_lan_scope` (function) `estorides_web.py:435` `def api_lan_scope()`
- `api_lan_scan` (function) `estorides_web.py:443` `def api_lan_scan()`
- `api_graph` (function) `estorides_web.py:481` `def api_graph()`
- `api_feeds` (function) `estorides_web.py:582` `def api_feeds()` -- Return real-time feed points (aircraft, satellites, launches, quakes) for the map.
- `api_export` (function) `estorides_web.py:626` `def api_export(fmt)`
- `api_cases_list` (function) `estorides_web.py:703` `def api_cases_list()`
- `api_cases_get` (function) `estorides_web.py:716` `def api_cases_get(case_id)`
- `api_cases_delete` (function) `estorides_web.py:730` `def api_cases_delete(case_id)`
- `api_cases_save` (function) `estorides_web.py:738` `def api_cases_save(case_id)` -- Bookmark a case from the UI.
- `api_cases_diff` (function) `estorides_web.py:761` `def api_cases_diff()` -- Symmetric diff between two cases by entity (type, value).
- `api_intel_resolve` (function) `estorides_web.py:786` `def api_intel_resolve()` -- Cross-feed entity resolution (Osiris-style /resolve).
- `api_intel_graph` (function) `estorides_web.py:825` `def api_intel_graph()` -- Cypher query against the Kùzu persistent graph.
- `api_intel_stats` (function) `estorides_web.py:864` `def api_intel_stats()` -- Stats for both the case store and the Kùzu graph.
- `api_fusion_stats` (function) `estorides_web.py:885` `def api_fusion_stats()` -- One-glance dashboard of the fused, cross-run fact base.
- `api_fusion_sources` (function) `estorides_web.py:893` `def api_fusion_sources()` -- The YAML source catalogue with accumulated fetch/ok counters.
- `api_fusion_entities` (function) `estorides_web.py:902` `def api_fusion_entities()` -- Search fused entities.
- `api_fusion_entity` (function) `estorides_web.py:923` `def api_fusion_entity(eid)` -- Full fused view of one entity: provenance, properties, edges.
- `api_fusion_analytics_entity_timeline` (function) `estorides_web.py:941` `def api_fusion_analytics_entity_timeline(eid)`
- `api_fusion_analytics_entity_summary` (function) `estorides_web.py:951` `def api_fusion_analytics_entity_summary(eid)`
- `api_fusion_analytics_source_stats` (function) `estorides_web.py:961` `def api_fusion_analytics_source_stats(source_name)`
- `api_fusion_analytics_consensus` (function) `estorides_web.py:971` `def api_fusion_analytics_consensus(eid)`
- `api_fusion_analytics_top_changed` (function) `estorides_web.py:981` `def api_fusion_analytics_top_changed()`
- `api_fusion_analytics_corroboration_matrix` (function) `estorides_web.py:990` `def api_fusion_analytics_corroboration_matrix()`
- `api_socmint_resolve` (function) `estorides_web.py:1004` `def api_socmint_resolve()` -- Resolve a username across known social media platforms.
- `api_socmint_platforms` (function) `estorides_web.py:1026` `def api_socmint_platforms()` -- Return the list of all known social media platforms.
- `api_socmint_discover` (function) `estorides_web.py:1034` `def api_socmint_discover()` -- Extract social media profile URLs from a text blob.
- `api_watch_list` (function) `estorides_web.py:1077` `def api_watch_list()` -- List all watch targets.
- `api_watch_create` (function) `estorides_web.py:1086` `def api_watch_create()` -- Create a new watch target.
- `api_watch_get` (function) `estorides_web.py:1120` `def api_watch_get(watch_id)`
- `api_watch_delete` (function) `estorides_web.py:1132` `def api_watch_delete(watch_id)`
- `api_watch_enable` (function) `estorides_web.py:1143` `def api_watch_enable(watch_id)`
- `api_watch_disable` (function) `estorides_web.py:1156` `def api_watch_disable(watch_id)`
- `api_watch_history` (function) `estorides_web.py:1168` `def api_watch_history(watch_id)`
- `api_alerts_channels` (function) `estorides_web.py:1178` `def api_alerts_channels()` -- List configured alert channels and their status.
- `api_alerts_test` (function) `estorides_web.py:1186` `def api_alerts_test()` -- Send a test alert to a channel.
- `api_scheduler_status` (function) `estorides_web.py:1202` `def api_scheduler_status()`
- `api_transforms` (function) `estorides_web.py:1220` `def api_transforms()` -- List the transforms applicable to an entity type.
- `api_transform_run` (function) `estorides_web.py:1234` `def api_transform_run()` -- Run one transform and return nodes/links for graph merge.
- `api_transform_stream` (function) `estorides_web.py:1256` `def api_transform_stream()` -- Stream one transform as SSE `node`/`link` events plus `done`.
- `api_osiris_bgp` (function) `estorides_web.py:1295` `def api_osiris_bgp()`
- `api_osiris_mac` (function) `estorides_web.py:1309` `def api_osiris_mac()`
- `api_osiris_phone` (function) `estorides_web.py:1323` `def api_osiris_phone()`
- `api_osiris_github` (function) `estorides_web.py:1337` `def api_osiris_github()`
- `api_osiris_leaks` (function) `estorides_web.py:1351` `def api_osiris_leaks()`
- `api_osiris_kev` (function) `estorides_web.py:1365` `def api_osiris_kev()`
- `api_osiris_malware` (function) `estorides_web.py:1374` `def api_osiris_malware()`
- `api_osiris_threats` (function) `estorides_web.py:1379` `def api_osiris_threats()`
- `api_discover_start` (function) `estorides_web.py:1392` `def api_discover_start()`
- `api_discover_jobs` (function) `estorides_web.py:1448` `def api_discover_jobs()`
- `api_discover_stop` (function) `estorides_web.py:1454` `def api_discover_stop()`
- `api_discover_stream` (function) `estorides_web.py:1466` `def api_discover_stream()` -- Server-Sent Events for a discoverer job.
- `gen` (function) `estorides_web.py:1479` `def gen()`
- `api_profiles` (function) `estorides_web.py:1516` `def api_profiles()`
- `api_run_stream_start` (function) `estorides_web.py:1524` `def api_run_stream_start()`
- `api_run_stream_stop` (function) `estorides_web.py:1608` `def api_run_stream_stop()`
- `api_run_stream` (function) `estorides_web.py:1620` `def api_run_stream()`
- `gen` (function) `estorides_web.py:1626` `def gen()`
- `api_analyze_stream` (function) `estorides_web.py:1667` `def api_analyze_stream()`
- `gen` (function) `estorides_web.py:1702` `def gen()`

## estorides_web_sources.py
Depends on: `estorides_core/audit.py`, `estorides_core/contact_gate.py`, `estorides_core/lan_web.py`, `estorides_core/parsers.py`, `estorides_core/source_loader.py`, `estorides_core/source_schema.py`, `estorides_core/source_trial.py`, `estorides_core/user_catalog.py`, `estorides_core/validation.py`, `estorides_core/web_security.py`, `estorides_web.py`
Imported by: `estorides_web.py`
- `admin_sources` (function) `estorides_web_sources.py:80` `def admin_sources()` -- Render the source manager page.
- `api_sources_yaml_list` (function) `estorides_web_sources.py:92` `def api_sources_yaml_list()` -- Every source, disabled ones included, and the files with problems.
- `api_sources_yaml_create` (function) `estorides_web_sources.py:102` `def api_sources_yaml_create()`
- `api_sources_yaml_update` (function) `estorides_web_sources.py:111` `def api_sources_yaml_update(name)` -- Replace a source; a different `name` in the body renames it.
- `api_sources_yaml_delete` (function) `estorides_web_sources.py:121` `def api_sources_yaml_delete(name)`
- `api_sources_yaml_enabled` (function) `estorides_web_sources.py:130` `def api_sources_yaml_enabled(name)`
- `api_sources_yaml_export` (function) `estorides_web_sources.py:143` `def api_sources_yaml_export(name)`
- `api_sources_validate` (function) `estorides_web_sources.py:152` `def api_sources_validate()` -- Explain the problems of a source, or show the YAML it would become.
- `api_sources_preview` (function) `estorides_web_sources.py:186` `def api_sources_preview()` -- Read pasted output with a source.
- `api_sources_test` (function) `estorides_web_sources.py:195` `def api_sources_test()` -- Run a source once, saved or not, under the same gates as a run.
- `api_sources_schema` (function) `estorides_web_sources.py:216` `def api_sources_schema()`

## estorides_web_tools.py
Depends on: `estorides_core/audit.py`, `estorides_core/tool_catalog.py`, `estorides_core/tool_doctor.py`, `estorides_core/tool_install.py`, `estorides_core/web_security.py`, `estorides_web.py`
Imported by: `estorides_web.py`, `tests/test_source_trial.py`
- `api_tools_list` (function) `estorides_web_tools.py:52` `def api_tools_list()`
- `api_tools_doctor` (function) `estorides_web_tools.py:71` `def api_tools_doctor()`
- `api_tools_catalog` (function) `estorides_web_tools.py:80` `def api_tools_catalog()` -- Programs a source made on the web may use.
- `api_tool_help` (function) `estorides_web_tools.py:93` `def api_tool_help(name)`
- `api_tool_install` (function) `estorides_web_tools.py:103` `def api_tool_install(name)`
- `api_tool_install_status` (function) `estorides_web_tools.py:148` `def api_tool_install_status(name)`

## install.sh
Imported by: `static/js/source_manager.js`
- `install_full` (function) `install.sh:51` -- 3) Two install passes: full first, minimal fallback.
- `install_minimal` (function) `install.sh:55`

## static/js/estorides.js
Depends on: `estorides_core/discoverer.py`, `estorides_core/scope.py`, `estorides_export/report.py`
- `setVisible` (function) `static/js/estorides.js:12` -- Show/hide that respects the HTML5 `hidden` attribute.
- `isLanQueryLocal` (function) `static/js/estorides.js:24`
- `t` (function) `static/js/estorides.js:25`
- `lanRunFields` (function) `static/js/estorides.js:33`
- `ensureLanConsent` (function) `static/js/estorides.js:51`
- `safe` (function) `static/js/estorides.js:65`
- `done` (function) `static/js/estorides.js:75`
- `onYes` (function) `static/js/estorides.js:82`
- `onNo` (function) `static/js/estorides.js:83`
- `set` (function) `static/js/estorides.js:110` -- Headers may be a Headers instance, an object, or absent.
- `TELEMETRY` (function) `static/js/estorides.js:119`
- `detectQueryTypeLocal` (function) `static/js/estorides.js:133` -- --- UX helpers (v1.4) ----
- `showToast` (function) `static/js/estorides.js:147`
- `updateQueryChip` (function) `static/js/estorides.js:157`
- `setRunProgress` (function) `static/js/estorides.js:167`
- `showEmptyState` (function) `static/js/estorides.js:188`
- `summariseObservation` (function) `static/js/estorides.js:194`
- `buildResultCard` (function) `static/js/estorides.js:219`
- `toolBinary` (function) `static/js/estorides.js:223`
- `status` (function) `static/js/estorides.js:229`
- `requestToolInstall` (function) `static/js/estorides.js:278`
- `pollToolInstall` (function) `static/js/estorides.js:301`
- `out` (function) `static/js/estorides.js:327`
- `populateCategoryFilter` (function) `static/js/estorides.js:334`
- `applyResultFilters` (function) `static/js/estorides.js:340`
- `text` (function) `static/js/estorides.js:341`
- `cat` (function) `static/js/estorides.js:342`
- `status` (function) `static/js/estorides.js:343`
- `bindResultFilters` (function) `static/js/estorides.js:361`
- `showFriendlyError` (function) `static/js/estorides.js:369`
- `focusGraphNodeByValue` (function) `static/js/estorides.js:382`
- `switchSidebarTab` (function) `static/js/estorides.js:391`
- `switchCanvasTab` (function) `static/js/estorides.js:395`
- `clearMap` (function) `static/js/estorides.js:417`
- `plotPoints` (function) `static/js/estorides.js:422`
- `aeroEnabledSet` (function) `static/js/estorides.js:484`
- `aeroPersist` (function) `static/js/estorides.js:496`
- `aeroStatus` (function) `static/js/estorides.js:504`
- `aeroBboxParam` (function) `static/js/estorides.js:516` -- Ask for the region the operator is actually looking at.
- `aeroPopup` (function) `static/js/estorides.js:533`
- `aeroRenderLayer` (function) `static/js/estorides.js:587`
- `loadAeroFeeds` (function) `static/js/estorides.js:611`
- `points` (function) `static/js/estorides.js:632`
- `initAerospaceLayers` (function) `static/js/estorides.js:643`
- `replotStreamData` (function) `static/js/estorides.js:742` -- Rebuild the geospatial + temporal views from everything seen so far. plotPoints clears and redraws from the full...
- `stopRunStream` (function) `static/js/estorides.js:754`
- `renderLanResults` (function) `static/js/estorides.js:775` -- Dedicated LAN entry point: resolves the scope (query box when it looks like LAN, otherwise the auto-detected private...
- `startLanScan` (function) `static/js/estorides.js:844`
- `scope` (function) `static/js/estorides.js:845`
- `msg` (function) `static/js/estorides.js:886`
- `runQuery` (function) `static/js/estorides.js:909`
- `runQueryBlocking` (function) `static/js/estorides.js:1008` -- Blocking fallback: the original one-shot render path.
- `searchEntity` (function) `static/js/estorides.js:1042` -- Deep-search an entity through the full OSINT pipeline without clearing existing data — appends and merges into...
- `handleRunStreamEvent` (function) `static/js/estorides.js:1093`
- `appendStreamObservation` (function) `static/js/estorides.js:1131`
- `appendStreamEntity` (function) `static/js/estorides.js:1153`
- `sig` (function) `static/js/estorides.js:1155`
- `clearAll` (function) `static/js/estorides.js:1182`
- `setStatus` (function) `static/js/estorides.js:1210`
- `renderResult` (function) `static/js/estorides.js:1216` -- --- result rendering ----
- `loadAnalysisModels` (function) `static/js/estorides.js:1264`
- `renderAnalysisModels` (function) `static/js/estorides.js:1271`
- `makeModelPill` (function) `static/js/estorides.js:1283`
- `renderAnalysis` (function) `static/js/estorides.js:1296`
- `renderMarkdownInto` (function) `static/js/estorides.js:1311` -- Node-only Markdown renderer (CodeQL #38).
- `setThinkingVisible` (function) `static/js/estorides.js:1326`
- `toggleThinking` (function) `static/js/estorides.js:1333`
- `reanalyze` (function) `static/js/estorides.js:1338`
- `boxQ` (function) `static/js/estorides.js:1357` -- The target being assessed = the current query box (if the user typed something) else the last completed run.
- `scheduleRender` (function) `static/js/estorides.js:1381`
- `flush` (function) `static/js/estorides.js:1386`
- `pump` (function) `static/js/estorides.js:1407`
- `analyseEntity` (function) `static/js/estorides.js:1428` -- Analyse a single graph/fusion entity: seed the analysis context with the entity's own data (kept in the Results...
- `expandNode` (function) `static/js/estorides.js:1461`
- `mergeExpansionIntoGraph` (function) `static/js/estorides.js:1491` -- Merge a /api/intel/resolve response into the current D3 graph and Leaflet map.
- `k` (function) `static/js/estorides.js:1505`
- `drawGraphWithExtras` (function) `static/js/estorides.js:1555` -- Re-draws the D3 graph with the original nodes/edges PLUS any extras passed in (from a /api/intel/resolve call).
- `pushLink` (function) `static/js/estorides.js:1579`
- `is3DActive` (function) `static/js/estorides.js:1602` -- True while the force-graph module owns the canvas in 3D mode.
- `CLUSTER_PALETTE` (function) `static/js/estorides.js:1623`
- `resolverTypeFor` (function) `static/js/estorides.js:1630` -- Map a graph node's type/kind onto a resolver/transform entity type.
- `saveLevelOverrides` (function) `static/js/estorides.js:1646`
- `levelOf` (function) `static/js/estorides.js:1650`
- `clusterColor` (function) `static/js/estorides.js:1654`
- `c` (function) `static/js/estorides.js:1656`
- `safeColor` (function) `static/js/estorides.js:1664` -- Cluster colors come from remote data (TELEMETRY.cluster_palette and per-cluster `color`).
- `deriveClusters` (function) `static/js/estorides.js:1673` -- Build a clusters[] summary from a flat node list (used after a merge when the server-side clusters array isn't...
- `cid` (function) `static/js/estorides.js:1676`
- `hideTooltip` (function) `static/js/estorides.js:1686` -- --- floating overlays (tooltip + context menu) ----
- `purifyHTML` (function) `static/js/estorides.js:1700`
- `setSanitizedHTML` (function) `static/js/estorides.js:1711` -- Append hostile markup: sanitize with DOMPurify, assign once.
- `showTooltipAt` (function) `static/js/estorides.js:1720`
- `hideContextMenu` (function) `static/js/estorides.js:1730`
- `showBridgeTooltip` (function) `static/js/estorides.js:1735` -- Cross-referenced tooltip for an inter-cluster (bridge) link.
- `labelFor` (function) `static/js/estorides.js:1738`
- `c` (function) `static/js/estorides.js:1739`
- `showNodeTooltip` (function) `static/js/estorides.js:1764`
- `showContextMenu` (function) `static/js/estorides.js:1783` -- --- context menu: transforms grouped by intel tier ----
- `tr` (function) `static/js/estorides.js:1833`
- `setNodeLevel` (function) `static/js/estorides.js:1858`
- `applyLevelStyles` (function) `static/js/estorides.js:1867` -- Re-apply level rings to every rendered node circle.
- `focusNode` (function) `static/js/estorides.js:1875`
- `barH` (function) `static/js/estorides.js:1879`
- `runTransform` (function) `static/js/estorides.js:1889` -- Run a graph pivot transform and merge the result into the graph+map.
- `runTransformStream` (function) `static/js/estorides.js:1910` -- Stream a transform over SSE so the graph "explodes" progressively.
- `flush` (function) `static/js/estorides.js:1916`
- `undoGraph` (function) `static/js/estorides.js:1970` -- Undo the last graph expansion (transform / resolve).
- `k` (function) `static/js/estorides.js:1983`
- `selectNode` (function) `static/js/estorides.js:2005` -- --- side inspector panel ----
- `add` (function) `static/js/estorides.js:2016`
- `addText` (function) `static/js/estorides.js:2022`
- `tr` (function) `static/js/estorides.js:2073`
- `renderGraphCore` (function) `static/js/estorides.js:2109` -- --- unified force-graph renderer (clusters + rings + interactions) ----
- `barH` (function) `static/js/estorides.js:2128`
- `drawHulls` (function) `static/js/estorides.js:2197`
- `setStatusDot` (function) `static/js/estorides.js:2234`
- `showWorkingIndicator` (function) `static/js/estorides.js:2240`
- `hideWorkingIndicator` (function) `static/js/estorides.js:2245`
- `toggleTierSection` (function) `static/js/estorides.js:2250`
- `renderTieredResults` (function) `static/js/estorides.js:2258`
- `escapeAttr` (function) `static/js/estorides.js:2324`
- `buildMapCoords` (function) `static/js/estorides.js:2360`
- `validCoord` (function) `static/js/estorides.js:2456`
- `colorFor` (function) `static/js/estorides.js:2460`
- `renderEntities` (function) `static/js/estorides.js:2479`
- `renderGraphSummary` (function) `static/js/estorides.js:2531`
- `colorForKind` (function) `static/js/estorides.js:2560`
- `renderTimeline` (function) `static/js/estorides.js:2568`
- `obs` (function) `static/js/estorides.js:2572`
- `frac` (function) `static/js/estorides.js:2605`
- `fmtTime` (function) `static/js/estorides.js:2618`
- `filterTimeline` (function) `static/js/estorides.js:2629`
- `drawGraph` (function) `static/js/estorides.js:2678` -- --- D3 graph view ----
- `loadProfiles` (function) `static/js/estorides.js:2709`
- `loadCases` (function) `static/js/estorides.js:2722`
- `q` (function) `static/js/estorides.js:2723`
- `openCaseDetail` (function) `static/js/estorides.js:2748` -- Rich case modal: loads the saved DB record (query, entities, observations) and offers Analyse (re-run on the case...
- `entities` (function) `static/js/estorides.js:2749`
- `obs` (function) `static/js/estorides.js:2750`
- `restoreCaseToWorkspace` (function) `static/js/estorides.js:2803` -- Restore a case's saved entities into the workspace tabs (entities list, graph summary, map, timeline) without...
- `buildCaseMapCoords` (function) `static/js/estorides.js:2824` -- Build map coords from a case's saved entities, reusing the same latitude/longitude resolution and country-centroid...
- `renderCaseItem` (function) `static/js/estorides.js:2842`
- `saved` (function) `static/js/estorides.js:2846` -- Saved cases get a visible bookmark pill so the operator can scan the list for "things I came back to" at a glance.
- `debounce` (function) `static/js/estorides.js:2868`
- `escapeHTML` (function) `static/js/estorides.js:2918` -- --- utils ----
- `truncate` (function) `static/js/estorides.js:2923`
- `caseActionSave` (function) `static/js/estorides.js:2946` -- Bookmark a case.
- `caseActionDiff` (function) `static/js/estorides.js:2967` -- Compare this case to another.
- `renderCaseDiffPanel` (function) `static/js/estorides.js:2987` -- Render the diff result below the case.
- `rows` (function) `static/js/estorides.js:2995`
- `removed` (function) `static/js/estorides.js:2998`
- `caseActionReport` (function) `static/js/estorides.js:3028` -- Render the Markdown report.
- `showReportModal` (function) `static/js/estorides.js:3064`
- `openModal` (function) `static/js/estorides.js:3092`
- `actions` (function) `static/js/estorides.js:3098`
- `close` (function) `static/js/estorides.js:3112`
- `promptModal` (function) `static/js/estorides.js:3127` -- Promise-style text prompt.
- `confirmModal` (function) `static/js/estorides.js:3151`
- `on.setTimeout` (method) `static/js/estorides.js:3191`
- `tag` (function) `static/js/estorides.js:3213`
- `loadSidebarWidth` (function) `static/js/estorides.js:3243` -- Responsive sidebar toggle + resizable divider.
- `saveSidebarWidth` (function) `static/js/estorides.js:3254`
- `loadSidebarCollapsed` (function) `static/js/estorides.js:3257`
- `saveSidebarCollapsed` (function) `static/js/estorides.js:3265`
- `switchSidebarTab` (function) `static/js/estorides.js:3323` -- --- Fusion tab ----
- `loadFusionTab` (function) `static/js/estorides.js:3336`
- `loadFusionStats` (function) `static/js/estorides.js:3342`
- `loadFusionTopChanged` (function) `static/js/estorides.js:3361`
- `loadFusionSearch` (function) `static/js/estorides.js:3390`
- `doSearch` (function) `static/js/estorides.js:3397`
- `loadFusionEntityDetail` (function) `static/js/estorides.js:3435`
- `setStatus` (function) `static/js/estorides.js:3532` -- The discoverer code lives outside the IIFE, so the module-private setStatus is not in scope here.
- `setDiscoverProgress` (function) `static/js/estorides.js:3539`
- `hideDiscoverProgress` (function) `static/js/estorides.js:3551`
- `startDiscover` (function) `static/js/estorides.js:3556`
- `attribute.fetch` (method) `static/js/estorides.js:3575`
- `stopDiscover` (function) `static/js/estorides.js:3640`
- `handleDiscoverEvent` (function) `static/js/estorides.js:3657`
- `addDiscoverEntityToTab` (function) `static/js/estorides.js:3696`
- `sig` (function) `static/js/estorides.js:3700` -- Avoid duplicates with the simple in-memory check.
- `escapeHtml` (function) `static/js/estorides.js:3724`
- `maybePlotDiscoverEntity` (function) `static/js/estorides.js:3729`
- `flushDiscoverEntities` (function) `static/js/estorides.js:3736`
- `check` (function) `static/js/estorides.js:3754`

## static/js/graph_bundle.js
- `djb2KindColor` (function) `static/js/graph_bundle.js:33`
- `mk` (function) `static/js/graph_bundle.js:61`
- `clip` (function) `static/js/graph_bundle.js:67`
- `tabActive` (function) `static/js/graph_bundle.js:71`
- `ink` (function) `static/js/graph_bundle.js:75`
- `v` (function) `static/js/graph_bundle.js:78`
- `colorOf` (function) `static/js/graph_bundle.js:89`
- `keyOf` (function) `static/js/graph_bundle.js:95`
- `bspline` (function) `static/js/graph_bundle.js:100`
- `curve` (function) `static/js/graph_bundle.js:121`
- `buildCurves` (function) `static/js/graph_bundle.js:138`
- `resize` (function) `static/js/graph_bundle.js:149`
- `radius` (function) `static/js/graph_bundle.js:161`
- `center` (function) `static/js/graph_bundle.js:165`
- `makeProjector` (function) `static/js/graph_bundle.js:166`
- `depthAlpha` (function) `static/js/graph_bundle.js:176`
- `focusState` (function) `static/js/graph_bundle.js:178`
- `edgeState` (function) `static/js/graph_bundle.js:186`
- `nodeLit` (function) `static/js/graph_bundle.js:206`
- `strokeCurve` (function) `static/js/graph_bundle.js:217`
- `pointOn` (function) `static/js/graph_bundle.js:227`
- `g` (function) `static/js/graph_bundle.js:229`
- `draw` (function) `static/js/graph_bundle.js:232`
- `t0` (function) `static/js/graph_bundle.js:275`
- `tt` (function) `static/js/graph_bundle.js:279`
- `drawGroups` (function) `static/js/graph_bundle.js:292`
- `mid` (function) `static/js/graph_bundle.js:306`
- `nodeRadius` (function) `static/js/graph_bundle.js:334`
- `screenNodes` (function) `static/js/graph_bundle.js:338`
- `drawNodes` (function) `static/js/graph_bundle.js:344`
- `labelSet` (function) `static/js/graph_bundle.js:356`
- `drawLabels` (function) `static/js/graph_bundle.js:368`
- `drawHud` (function) `static/js/graph_bundle.js:406`
- `add` (function) `static/js/graph_bundle.js:411`
- `add` (method) `static/js/graph_bundle.js:415`
- `hitNode` (function) `static/js/graph_bundle.js:421`
- `hitGroup` (function) `static/js/graph_bundle.js:444`
- `tipFor` (function) `static/js/graph_bundle.js:462`
- `flowsOf` (function) `static/js/graph_bundle.js:484`
- `rank` (function) `static/js/graph_bundle.js:492`
- `inspectInGraph` (function) `static/js/graph_bundle.js:498`
- `nodeButton` (function) `static/js/graph_bundle.js:505`
- `groupButton` (function) `static/js/graph_bundle.js:513`
- `listInto` (function) `static/js/graph_bundle.js:520`
- `renderPanel` (function) `static/js/graph_bundle.js:530`
- `listInto` (method) `static/js/graph_bundle.js:559`
- `listInto` (method) `static/js/graph_bundle.js:560`
- `listInto` (method) `static/js/graph_bundle.js:580`
- `renderLegend` (function) `static/js/graph_bundle.js:614`
- `focusNode` (function) `static/js/graph_bundle.js:646`
- `focusGroup` (function) `static/js/graph_bundle.js:651`
- `facing` (function) `static/js/graph_bundle.js:656`
- `aimAt` (function) `static/js/graph_bundle.js:662`
- `setView` (function) `static/js/graph_bundle.js:668`
- `setColor` (function) `static/js/graph_bundle.js:672`
- `setDir` (function) `static/js/graph_bundle.js:676`
- `setBeta` (function) `static/js/graph_bundle.js:680`
- `sync` (function) `static/js/graph_bundle.js:688`
- `writeHash` (function) `static/js/graph_bundle.js:698`
- `readHash` (function) `static/js/graph_bundle.js:710`
- `ingest` (function) `static/js/graph_bundle.js:727`
- `refresh` (function) `static/js/graph_bundle.js:763`
- `frame` (function) `static/js/graph_bundle.js:787`
- `init` (function) `static/js/graph_bundle.js:813`
- `search` (function) `static/js/graph_bundle.js:913`
- `tag` (function) `static/js/graph_bundle.js:958`


Next: [API_p4.md](API_p4.md)
