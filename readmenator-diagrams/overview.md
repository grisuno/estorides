```mermaid
graph LR
    estorides_core_config["estorides_core: config"]
    estorides_core_estorides_web["estorides_core: estorides_web"]
    estorides_core_source_schema["estorides_core: source_schema"]
    estorides_export["estorides_export"]
    estorides_core_graph_bundle["estorides_core: graph_bundle"]
    estorides_core_hypothesis_engine["estorides_core: hypothesis_engine"]
    estorides_core_tool_install["estorides_core: tool_install"]
    estorides_core_people_intel["estorides_core: people_intel"]
    estorides_core_entity_resolution["estorides_core: entity_resolution"]
    estorides_core_parsers["estorides_core: parsers"]
    estorides_core_source_health_monitoring["estorides_core: source_health_monitoring"]
    static_js["static/js"]
    estorides_core_config -- "calls into" --> estorides_core_parsers
    estorides_core_config -- "calls into" --> static_js
    estorides_core_config -- "calls into" --> estorides_core_estorides_web
    estorides_core_config -- "calls into" --> estorides_core_source_schema
    estorides_core_config -- "calls into" --> estorides_export
    estorides_core_config -- "depends on" --> estorides_core_graph_bundle
    estorides_core_config -- "calls into" --> estorides_core_hypothesis_engine
    estorides_core_config -- "calls into" --> estorides_core_tool_install
    estorides_core_config -- "calls into" --> estorides_core_entity_resolution
    estorides_core_parsers -- "calls into" --> estorides_core_config
    estorides_core_parsers -- "calls into" --> static_js
    estorides_core_parsers -- "calls into" --> estorides_core_estorides_web
    estorides_core_parsers -- "calls into" --> estorides_core_source_schema
    estorides_core_parsers -- "calls into" --> estorides_export
    estorides_core_parsers -- "depends on" --> estorides_core_graph_bundle
    estorides_core_parsers -- "calls into" --> estorides_core_entity_resolution
    estorides_core_source_health_monitoring -- "calls into" --> estorides_core_parsers
    estorides_core_source_health_monitoring -- "calls into" --> static_js
    estorides_core_source_health_monitoring -- "calls into" --> estorides_export
    static_js -- "calls into" --> estorides_core_config
    static_js -- "calls into" --> estorides_core_parsers
    static_js -- "calls into" --> estorides_core_estorides_web
    static_js -- "calls into" --> estorides_core_source_schema
    static_js -- "calls into" --> estorides_export
    estorides_core_estorides_web -- "calls into" --> estorides_core_config
    estorides_core_estorides_web -- "calls into" --> estorides_core_parsers
    estorides_core_estorides_web -- "calls into" --> static_js
    estorides_core_estorides_web -- "calls into" --> estorides_core_source_schema
    estorides_core_estorides_web -- "calls into" --> estorides_export
    estorides_core_estorides_web -- "depends on" --> estorides_core_graph_bundle
    estorides_core_estorides_web -- "calls into" --> estorides_core_hypothesis_engine
    estorides_core_estorides_web -- "calls into" --> estorides_core_tool_install
    estorides_core_estorides_web -- "calls into" --> estorides_core_entity_resolution
    estorides_core_source_schema -- "calls into" --> estorides_core_config
    estorides_core_source_schema -- "depends on" --> estorides_core_parsers
    estorides_core_source_schema -- "calls into" --> static_js
    estorides_core_source_schema -- "calls into" --> estorides_core_estorides_web
    estorides_core_source_schema -- "calls into" --> estorides_export
    estorides_core_source_schema -- "depends on" --> estorides_core_graph_bundle
    estorides_core_source_schema -- "calls into" --> estorides_core_hypothesis_engine
    estorides_core_source_schema -- "calls into" --> estorides_core_tool_install
    estorides_core_source_schema -- "calls into" --> estorides_core_entity_resolution
    estorides_export -- "calls into" --> estorides_core_config
    estorides_export -- "calls into" --> estorides_core_parsers
    estorides_export -- "calls into" --> static_js
    estorides_export -- "calls into" --> estorides_core_estorides_web
    estorides_export -- "calls into" --> estorides_core_source_schema
    estorides_export -- "calls into" --> estorides_core_hypothesis_engine
    estorides_export -- "calls into" --> estorides_core_tool_install
    estorides_export -- "calls into" --> estorides_core_entity_resolution
    estorides_core_graph_bundle -- "calls into" --> estorides_core_config
    estorides_core_graph_bundle -- "calls into" --> estorides_core_parsers
    estorides_core_graph_bundle -- "calls into" --> static_js
    estorides_core_graph_bundle -- "calls into" --> estorides_core_estorides_web
    estorides_core_graph_bundle -- "calls into" --> estorides_export
    estorides_core_graph_bundle -- "calls into" --> estorides_core_tool_install
    estorides_core_hypothesis_engine -- "depends on" --> estorides_core_config
    estorides_core_hypothesis_engine -- "calls into" --> static_js
    estorides_core_hypothesis_engine -- "calls into" --> estorides_core_estorides_web
    estorides_core_hypothesis_engine -- "calls into" --> estorides_export
    estorides_core_hypothesis_engine -- "depends on" --> estorides_core_entity_resolution
    estorides_core_tool_install -- "calls into" --> estorides_core_config
    estorides_core_tool_install -- "calls into" --> static_js
    estorides_core_tool_install -- "calls into" --> estorides_core_estorides_web
    estorides_core_tool_install -- "calls into" --> estorides_core_source_schema
    estorides_core_tool_install -- "calls into" --> estorides_export
    estorides_core_tool_install -- "calls into" --> estorides_core_graph_bundle
    estorides_core_tool_install -- "calls into" --> estorides_core_entity_resolution
    estorides_core_people_intel -- "calls into" --> static_js
    estorides_core_people_intel -- "calls into" --> estorides_core_estorides_web
    estorides_core_entity_resolution -- "calls into" --> estorides_core_config
    estorides_core_entity_resolution -- "calls into" --> estorides_core_parsers
    estorides_core_entity_resolution -- "calls into" --> static_js
    estorides_core_entity_resolution -- "calls into" --> estorides_core_estorides_web
    estorides_core_entity_resolution -- "calls into" --> estorides_core_source_schema
    estorides_core_entity_resolution -- "calls into" --> estorides_export
    estorides_core_entity_resolution -- "depends on" --> estorides_core_graph_bundle
    estorides_core_entity_resolution -- "calls into" --> estorides_core_hypothesis_engine
    estorides_core_entity_resolution -- "calls into" --> estorides_core_tool_install
    click estorides_core_config href "./estorides_core_config.md" "Details"
    click estorides_core_estorides_web href "./estorides_core_estorides_web.md" "Details"
    click estorides_core_source_schema href "./estorides_core_source_schema.md" "Details"
    click estorides_export href "./estorides_export.md" "Details"
    click estorides_core_graph_bundle href "./estorides_core_graph_bundle.md" "Details"
    click estorides_core_hypothesis_engine href "./estorides_core_hypothesis_engine.md" "Details"
    click estorides_core_tool_install href "./estorides_core_tool_install.md" "Details"
    click estorides_core_people_intel href "./estorides_core_people_intel.md" "Details"
    click estorides_core_entity_resolution href "./estorides_core_entity_resolution.md" "Details"
    click estorides_core_parsers href "./estorides_core_parsers.md" "Details"
```

## Details

Static architecture map of 228 files (js, py, sh) in 12 components: estorides_core: config, estorides_core: estorides_web, estorides_core: source_schema, estorides_export, estorides_core: graph_bundle, estorides_core: hypothesis_engine, estorides_core: tool_install, estorides_core: people_intel. Structure is extracted statically without LLM calls; component prose may be enriched locally.

### estorides_core: config (1)

estorides_core: config groups 32 files (py) around _installed_share, _resolve_dir, _resolve_writable_dir, ensure_data_dirs, ensure_reports_dir. estorides_core.alerter

**Related Classes/Methods**:

- <a href="../estorides_core/config.py#L42-L46">estorides_core/config.py::_installed_share</a>
- <a href="../estorides_core/config.py#L47-L62">estorides_core/config.py::_resolve_dir</a>
- <a href="../estorides_core/config.py#L63-L111">estorides_core/config.py::_resolve_writable_dir</a>
- <a href="../estorides_core/config.py#L112-L122">estorides_core/config.py::ensure_data_dirs</a>
- <a href="../estorides_core/config.py#L123-L209">estorides_core/config.py::ensure_reports_dir</a>
- <a href="../estorides_core/config.py#L210-L262">estorides_core/config.py::is_allowed_key_env</a>
- <a href="../estorides_core/config.py#L263-L288">estorides_core/config.py::contact_level</a>
- <a href="../estorides_core/config.py#L289-L422">estorides_core/config.py::effective_proxies</a>

### estorides_core: estorides_web (2)

estorides_core: estorides_web groups 26 files (py) around _sse_response, _provides, deco, wrapper, _client_ip. Deprecated entry point.

**Related Classes/Methods**:

- <a href="../estorides_web.py#L80-L84">estorides_web.py::_sse_response</a>
- <a href="../estorides_web.py#L85-L91">estorides_web.py::_provides</a>
- <a href="../estorides_web.py#L92-L93">estorides_web.py::deco</a>
- <a href="../estorides_web.py#L94-L103">estorides_web.py::wrapper</a>
- <a href="../estorides_web.py#L104-L120">estorides_web.py::_client_ip</a>
- <a href="../estorides_web.py#L121-L136">estorides_web.py::_arg_int</a>
- <a href="../estorides_web.py#L137-L150">estorides_web.py::_send_and_cleanup</a>
- <a href="../estorides_web.py#L151-L158">estorides_web.py::_RunStreamJob</a>

### estorides_core: source_schema (3)

estorides_core: source_schema groups 23 files (py) around SourceIssue, to_dict, SourceCheck, SourceInvalid, __init__. estorides_cli_sources

**Related Classes/Methods**:

- <a href="../estorides_core/source_schema.py#L80-L86">estorides_core/source_schema.py::SourceIssue</a>
- <a href="../estorides_core/source_schema.py#L87-L90">estorides_core/source_schema.py::to_dict</a>
- <a href="../estorides_core/source_schema.py#L91-L97">estorides_core/source_schema.py::SourceCheck</a>
- <a href="../estorides_core/source_schema.py#L98-L100">estorides_core/source_schema.py::SourceInvalid</a>
- <a href="../estorides_core/source_schema.py#L101-L106">estorides_core/source_schema.py::__init__</a>
- <a href="../estorides_core/source_schema.py#L107-L110">estorides_core/source_schema.py::_bad</a>
- <a href="../estorides_core/source_schema.py#L111-L118">estorides_core/source_schema.py::_did_you_mean</a>
- <a href="../estorides_core/source_schema.py#L119-L121">estorides_core/source_schema.py::_one_of</a>

### estorides_export (4)

estorides_export groups 22 files (js, py) around SqliteStore, __init__, _init_schema, _tx, close. estorides CLI.

**Related Classes/Methods**:

- <a href="../estorides_core/sqlite_store.py#L34-L49">estorides_core/sqlite_store.py::SqliteStore</a>
- <a href="../estorides_core/sqlite_store.py#L50-L65">estorides_core/sqlite_store.py::__init__</a>
- <a href="../estorides_core/sqlite_store.py#L66-L71">estorides_core/sqlite_store.py::_init_schema</a>
- <a href="../estorides_core/sqlite_store.py#L72-L81">estorides_core/sqlite_store.py::_tx</a>
- <a href="../estorides_core/sqlite_store.py#L82-L88">estorides_core/sqlite_store.py::close</a>
- <a href="../estorides_core/sqlite_store.py#L89-L108">estorides_core/sqlite_store.py::__del__</a>
- <a href="../estorides_core/sqlite_store.py#L109-L111">estorides_core/sqlite_store.py::DictMixin</a>
- <a href="../estorides_core/sqlite_store.py#L112-L119">estorides_core/sqlite_store.py::to_dict</a>

### estorides_core: graph_bundle (5)

estorides_core: graph_bundle groups 21 files (py) around family_color_from_name, node_value, force_settings, _req_str, _opt_str. estorides_core.__init__

**Related Classes/Methods**:

- <a href="../estorides_core/graph_force.py#L48-L64">estorides_core/graph_force.py::family_color_from_name</a>
- <a href="../estorides_core/graph_force.py#L65-L69">estorides_core/graph_force.py::node_value</a>
- <a href="../estorides_core/graph_force.py#L70-L96">estorides_core/graph_force.py::force_settings</a>
- <a href="../estorides_core/graph_force.py#L97-L106">estorides_core/graph_force.py::_req_str</a>
- <a href="../estorides_core/graph_force.py#L107-L112">estorides_core/graph_force.py::_opt_str</a>
- <a href="../estorides_core/graph_force.py#L113-L123">estorides_core/graph_force.py::_opt_int</a>
- <a href="../estorides_core/graph_force.py#L124-L149">estorides_core/graph_force.py::_degrees</a>
- <a href="../estorides_core/graph_force.py#L150-L160">estorides_core/graph_force.py::_is_bridge</a>

### estorides_core: hypothesis_engine (6)

estorides_core: hypothesis_engine groups 19 files (py) around SourceReliability, Credibility, SourceType, declare_source, ConfidenceInput. estorides_core.change_detection

**Related Classes/Methods**:

- <a href="../estorides_core/reliability_scoring.py#L37-L47">estorides_core/reliability_scoring.py::SourceReliability</a>
- <a href="../estorides_core/reliability_scoring.py#L48-L58">estorides_core/reliability_scoring.py::Credibility</a>
- <a href="../estorides_core/reliability_scoring.py#L59-L202">estorides_core/reliability_scoring.py::SourceType</a>
- <a href="../estorides_core/reliability_scoring.py#L203-L212">estorides_core/reliability_scoring.py::declare_source</a>
- <a href="../estorides_core/reliability_scoring.py#L213-L222">estorides_core/reliability_scoring.py::ConfidenceInput</a>
- <a href="../estorides_core/reliability_scoring.py#L223-L232">estorides_core/reliability_scoring.py::__post_init__</a>
- <a href="../estorides_core/reliability_scoring.py#L233-L249">estorides_core/reliability_scoring.py::ConfidenceResult</a>
- <a href="../estorides_core/reliability_scoring.py#L250-L256">estorides_core/reliability_scoring.py::_corroboration_weight</a>

### estorides_core: tool_install (7)

estorides_core: tool_install groups 16 files (py) around ToolError, ToolNotAllowedError, ToolInjectionError, ToolNotFoundError, ToolTimeoutError. estorides_cli_catalog

**Related Classes/Methods**:

- <a href="../estorides_core/tool_runner.py#L43-L46">estorides_core/tool_runner.py::ToolError</a>
- <a href="../estorides_core/tool_runner.py#L47-L50">estorides_core/tool_runner.py::ToolNotAllowedError</a>
- <a href="../estorides_core/tool_runner.py#L51-L54">estorides_core/tool_runner.py::ToolInjectionError</a>
- <a href="../estorides_core/tool_runner.py#L55-L58">estorides_core/tool_runner.py::ToolNotFoundError</a>
- <a href="../estorides_core/tool_runner.py#L59-L63">estorides_core/tool_runner.py::ToolTimeoutError</a>
- <a href="../estorides_core/tool_runner.py#L64-L76">estorides_core/tool_runner.py::ToolResult</a>
- <a href="../estorides_core/tool_runner.py#L77-L81">estorides_core/tool_runner.py::to_dict</a>
- <a href="../estorides_core/tool_runner.py#L82-L88">estorides_core/tool_runner.py::ToolErrorResult</a>

### estorides_core: people_intel (8)

estorides_core: people_intel groups 15 files (py) around CloudAsset, to_dict, CloudAssetDiscoveryResult, to_dict, generate_bucket_names.

**Related Classes/Methods**:

- <a href="../estorides_core/cloud_asset_discovery.py#L34-L44">estorides_core/cloud_asset_discovery.py::CloudAsset</a>
- <a href="../estorides_core/cloud_asset_discovery.py#L45-L49">estorides_core/cloud_asset_discovery.py::to_dict</a>
- <a href="../estorides_core/cloud_asset_discovery.py#L50-L55">estorides_core/cloud_asset_discovery.py::CloudAssetDiscoveryResult</a>
- <a href="../estorides_core/cloud_asset_discovery.py#L56-L64">estorides_core/cloud_asset_discovery.py::to_dict</a>
- <a href="../estorides_core/cloud_asset_discovery.py#L65-L83">estorides_core/cloud_asset_discovery.py::generate_bucket_names</a>
- <a href="../estorides_core/cloud_asset_discovery.py#L84-L92">estorides_core/cloud_asset_discovery.py::assess_bucket</a>
- <a href="../estorides_core/cloud_asset_discovery.py#L93-L94">estorides_core/cloud_asset_discovery.py::CloudAssetDiscoveryError</a>
- <a href="../estorides_core/code_exposure.py#L47-L56">estorides_core/code_exposure.py::CodeFinding</a>

### estorides_core: entity_resolution (9)

estorides_core: entity_resolution groups 14 files (py) around Entity, to_dict, _looks_like_phone, normalize_query, coordinates. estorides_core.entity_extraction

**Related Classes/Methods**:

- <a href="../estorides_core/entity_extraction.py#L25-L36">estorides_core/entity_extraction.py::Entity</a>
- <a href="../estorides_core/entity_extraction.py#L37-L53">estorides_core/entity_extraction.py::to_dict</a>
- <a href="../estorides_core/entity_extraction.py#L54-L61">estorides_core/entity_extraction.py::_looks_like_phone</a>
- <a href="../estorides_core/entity_extraction.py#L62-L110">estorides_core/entity_extraction.py::normalize_query</a>
- <a href="../estorides_core/entity_extraction.py#L111-L118">estorides_core/entity_extraction.py::coordinates</a>
- <a href="../estorides_core/entity_extraction.py#L119-L129">estorides_core/entity_extraction.py::_is_network</a>
- <a href="../estorides_core/entity_extraction.py#L130-L168">estorides_core/entity_extraction.py::detect_query_type</a>
- <a href="../estorides_core/entity_extraction.py#L169-L181">estorides_core/entity_extraction.py::_is_valid_domain</a>

### estorides_core: parsers (10)

estorides_core: parsers groups 10 files (py) around _finite, _clean, _codes, normalize_type_code, classify_aircraft. estorides_core.aerospace

**Related Classes/Methods**:

- <a href="../estorides_core/aviation.py#L79-L89">estorides_core/aviation.py::_finite</a>
- <a href="../estorides_core/aviation.py#L90-L97">estorides_core/aviation.py::_clean</a>
- <a href="../estorides_core/aviation.py#L98-L223">estorides_core/aviation.py::_codes</a>
- <a href="../estorides_core/aviation.py#L224-L229">estorides_core/aviation.py::normalize_type_code</a>
- <a href="../estorides_core/aviation.py#L230-L244">estorides_core/aviation.py::classify_aircraft</a>
- <a href="../estorides_core/aviation.py#L245-L256">estorides_core/aviation.py::_category_class</a>
- <a href="../estorides_core/aviation.py#L257-L283">estorides_core/aviation.py::aircraft_class_label</a>
- <a href="../estorides_core/aviation.py#L284-L305">estorides_core/aviation.py::normalize_squawk</a>

### estorides_core: source_health_monitoring (11)

estorides_core: source_health_monitoring groups 3 files (py) around SourceHealthStatus, SourceHealthConfig, __post_init__, SourceHealthInput, __post_init__. estorides_core.source_health_monitoring

**Related Classes/Methods**:

- <a href="../estorides_core/source_health_monitoring.py#L31-L41">estorides_core/source_health_monitoring.py::SourceHealthStatus</a>
- <a href="../estorides_core/source_health_monitoring.py#L42-L57">estorides_core/source_health_monitoring.py::SourceHealthConfig</a>
- <a href="../estorides_core/source_health_monitoring.py#L58-L97">estorides_core/source_health_monitoring.py::__post_init__</a>
- <a href="../estorides_core/source_health_monitoring.py#L98-L111">estorides_core/source_health_monitoring.py::SourceHealthInput</a>
- <a href="../estorides_core/source_health_monitoring.py#L112-L133">estorides_core/source_health_monitoring.py::__post_init__</a>
- <a href="../estorides_core/source_health_monitoring.py#L134-L145">estorides_core/source_health_monitoring.py::SourceHealthResult</a>
- <a href="../estorides_core/source_health_monitoring.py#L146-L159">estorides_core/source_health_monitoring.py::to_dict</a>
- <a href="../estorides_core/source_health_monitoring.py#L160-L172">estorides_core/source_health_monitoring.py::DashboardSummary</a>

### static/js (12)

static/js groups 2 files (js, sh) around install_full, install_minimal, el, api, say. Bootstrap a venv and install the runtime + optional test dependencies.

**Related Classes/Methods**:

- <a href="../install.sh#L51-L54">install.sh::install_full</a>
- <a href="../install.sh#L55-L100">install.sh::install_minimal</a>
- <a href="../static/js/source_manager.js#L44-L54">static/js/source_manager.js::el</a>
- <a href="../static/js/source_manager.js#L55-L68">static/js/source_manager.js::api</a>
- <a href="../static/js/source_manager.js#L69-L75">static/js/source_manager.js::say</a>
- <a href="../static/js/source_manager.js">static/js/source_manager.js::sentence</a>
- <a href="../static/js/source_manager.js#L77-L78">static/js/source_manager.js::isLocal</a>
- <a href="../static/js/source_manager.js#L79-L88">static/js/source_manager.js::prune</a>
