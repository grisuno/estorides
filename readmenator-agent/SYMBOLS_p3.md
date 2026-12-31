# Symbols (page 3 of 9)
Previous: [SYMBOLS_p2.md](SYMBOLS_p2.md)

| Symbol | Kind | File:Line | Signature |
|--------|------|-----------|-----------|
| `reliability_weight` | function | `estorides_core/reliability_scoring.py:400` | `def reliability_weight(source_name, overrides)` |
| `reliability_weight_for_letter` | function | `estorides_core/reliability_scoring.py:422` | `def reliability_weight_for_letter(letter)` |
| `source_type_from_name` | function | `estorides_core/reliability_scoring.py:385` | `def source_type_from_name(source_name)` |
| `CidrRule` | class | `estorides_core/scope.py:130` | `class CidrRule(ScopeRule)` |
| `ExactHostRule` | class | `estorides_core/scope.py:117` | `class ExactHostRule(ScopeRule)` |
| `RegexRule` | class | `estorides_core/scope.py:148` | `class RegexRule(ScopeRule)` |
| `ScopeMatcher` | class | `estorides_core/scope.py:234` | `class ScopeMatcher` |
| `ScopeReport` | class | `estorides_core/scope.py:344` | `class ScopeReport` |
| `ScopeRule` | class | `estorides_core/scope.py:89` | `class ScopeRule(ABC)` |
| `WildcardRule` | class | `estorides_core/scope.py:102` | `class WildcardRule(ScopeRule)` |
| `__init__` | method | `estorides_core/scope.py:242` | `def __init__(self, in_scope, out_of_scope)` |
| `_assets_from_json` | function | `estorides_core/scope.py:322` | `def _assets_from_json(doc)` |
| `_cidr_factory` | function | `estorides_core/scope.py:179` | `def _cidr_factory(text)` |
| `_exact_host_factory` | function | `estorides_core/scope.py:195` | `def _exact_host_factory(text)` |
| `_ip_factory` | function | `estorides_core/scope.py:188` | `def _ip_factory(text)` |
| `_regex_factory` | function | `estorides_core/scope.py:168` | `def _regex_factory(text)` |
| `_wildcard_factory` | function | `estorides_core/scope.py:161` | `def _wildcard_factory(text)` |
| `build_report` | function | `estorides_core/scope.py:371` | `def build_report(matcher, assets)` |
| `classify` | method | `estorides_core/scope.py:258` | `def classify(self, raw_asset)` |
| `describe` | method | `estorides_core/scope.py:97` | `def describe(self)` |
| `describe` | method | `estorides_core/scope.py:112` | `def describe(self)` |
| `describe` | method | `estorides_core/scope.py:125` | `def describe(self)` |
| `describe` | method | `estorides_core/scope.py:143` | `def describe(self)` |
| `describe` | method | `estorides_core/scope.py:156` | `def describe(self)` |
| `hosts` | method | `estorides_core/scope.py:352` | `def hosts(self)` |
| `in_rules` | method | `estorides_core/scope.py:251` | `def in_rules(self)` |
| `ips` | method | `estorides_core/scope.py:357` | `def ips(self)` |
| `is_ip` | function | `estorides_core/scope.py:79` | `def is_ip(asset)` |
| `load_assets` | function | `estorides_core/scope.py:303` | `def load_assets(path)` |
| `load_rules_file` | function | `estorides_core/scope.py:285` | `def load_rules_file(path)` |
| `matches` | method | `estorides_core/scope.py:93` | `def matches(self, asset)` |
| `matches` | method | `estorides_core/scope.py:107` | `def matches(self, asset)` |
| `matches` | method | `estorides_core/scope.py:122` | `def matches(self, asset)` |
| `matches` | method | `estorides_core/scope.py:135` | `def matches(self, asset)` |
| `matches` | method | `estorides_core/scope.py:153` | `def matches(self, asset)` |
| `normalise_asset` | function | `estorides_core/scope.py:52` | `def normalise_asset(raw)` |
| `out_rules` | method | `estorides_core/scope.py:255` | `def out_rules(self)` |
| `parse_rule` | function | `estorides_core/scope.py:211` | `def parse_rule(line)` |
| `parse_rules` | function | `estorides_core/scope.py:223` | `def parse_rules(lines)` |
| `partition` | method | `estorides_core/scope.py:269` | `def partition(self, assets)` |
| `to_dict` | method | `estorides_core/scope.py:361` | `def to_dict(self)` |
| `write_flat_lists` | function | `estorides_core/scope.py:381` | `def write_flat_lists(report, out_dir)` |
| `InvalidTelemetryConfigError` | class | `estorides_core/search_telemetry.py:45` | `class InvalidTelemetryConfigError(SearchTelemetryError, ValueError)` |
| `KeyboardShortcut` | class | `estorides_core/search_telemetry.py:117` | `class KeyboardShortcut` |
| `ProgressView` | class | `estorides_core/search_telemetry.py:146` | `class ProgressView` |
| `SearchPhase` | class | `estorides_core/search_telemetry.py:133` | `class SearchPhase` |
| `SearchTelemetry` | class | `estorides_core/search_telemetry.py:217` | `class SearchTelemetry` |
| `SearchTelemetryError` | class | `estorides_core/search_telemetry.py:37` | `class SearchTelemetryError(Exception)` |
| `SplashTip` | class | `estorides_core/search_telemetry.py:125` | `class SplashTip` |
| `TelemetryConfig` | class | `estorides_core/search_telemetry.py:177` | `class TelemetryConfig` |
| `UnknownPhaseError` | class | `estorides_core/search_telemetry.py:41` | `class UnknownPhaseError(SearchTelemetryError, KeyError)` |
| `__init__` | method | `estorides_core/search_telemetry.py:223` | `def __init__(self, config)` |
| `__post_init__` | method | `estorides_core/search_telemetry.py:191` | `def __post_init__(self)` |
| `_assert_clean` | function | `estorides_core/search_telemetry.py:167` | `def _assert_clean(label)` |
| `_default_config` | function | `estorides_core/search_telemetry.py:309` | `def _default_config()` |
| `context` | method | `estorides_core/search_telemetry.py:288` | `def context(self)` |
| `disallowed_brands_in` | function | `estorides_core/search_telemetry.py:75` | `def disallowed_brands_in(text)` |
| `emoji_in` | function | `estorides_core/search_telemetry.py:89` | `def emoji_in(text)` |
| `percent_encoded_emoji_in` | function | `estorides_core/search_telemetry.py:103` | `def percent_encoded_emoji_in(text)` |
| `phase` | method | `estorides_core/search_telemetry.py:241` | `def phase(self, key)` |
| `phases` | method | `estorides_core/search_telemetry.py:237` | `def phases(self)` |
| `progress` | method | `estorides_core/search_telemetry.py:249` | `def progress(self, completed, total, phase_key)` |
| `shortcuts` | method | `estorides_core/search_telemetry.py:229` | `def shortcuts(self)` |
| `tips` | method | `estorides_core/search_telemetry.py:233` | `def tips(self)` |
| `PlatformInfo` | class | `estorides_core/socmint.py:32` | `class PlatformInfo` |
| `ProfileMatch` | class | `estorides_core/socmint.py:81` | `class ProfileMatch` |
| `SocialMediaInferer` | class | `estorides_core/socmint.py:203` | `class SocialMediaInferer` |
| `SocialMediaProfile` | class | `estorides_core/socmint.py:105` | `class SocialMediaProfile` |
| `__init__` | method | `estorides_core/socmint.py:214` | `def __init__(self)` |
| `_confidence_for_platform_matches` | function | `estorides_core/socmint.py:185` | `def _confidence_for_platform_matches(platform_count, has_verified, has_keybase)` |
| `_extract_profile_urls` | function | `estorides_core/socmint.py:164` | `def _extract_profile_urls(text)` |
| `discover_from_text` | method | `estorides_core/socmint.py:311` | `def discover_from_text(self, text)` |
| `platform_list` | method | `estorides_core/socmint.py:344` | `def platform_list(self)` |
| `resolve` | method | `estorides_core/socmint.py:218` | `def resolve(self, username, platforms)` |
| `to_dict` | method | `estorides_core/socmint.py:92` | `def to_dict(self)` |
| `to_dict` | method | `estorides_core/socmint.py:119` | `def to_dict(self)` |
| `DashboardSummary` | class | `estorides_core/source_health_monitoring.py:160` | `class DashboardSummary` |
| `HealthDashboard` | class | `estorides_core/source_health_monitoring.py:173` | `class HealthDashboard` |
| `SourceHealthConfig` | class | `estorides_core/source_health_monitoring.py:42` | `class SourceHealthConfig` |
| `SourceHealthInput` | class | `estorides_core/source_health_monitoring.py:98` | `class SourceHealthInput` |
| `SourceHealthResult` | class | `estorides_core/source_health_monitoring.py:134` | `class SourceHealthResult` |
| `SourceHealthStatus` | class | `estorides_core/source_health_monitoring.py:31` | `class SourceHealthStatus(str, Enum)` |
| `__post_init__` | method | `estorides_core/source_health_monitoring.py:58` | `def __post_init__(self)` |
| `__post_init__` | method | `estorides_core/source_health_monitoring.py:112` | `def __post_init__(self)` |
| `_clamp01` | function | `estorides_core/source_health_monitoring.py:202` | `def _clamp01(value)` |
| `_classify` | function | `estorides_core/source_health_monitoring.py:210` | `def _classify(success_rate, avg_latency_ms, freshness_hours, fetch_count, config)` |
| `build_dashboard` | function | `estorides_core/source_health_monitoring.py:295` | `def build_dashboard(records, config)` |
| `compute_health` | function | `estorides_core/source_health_monitoring.py:235` | `def compute_health(inp, config)` |
| `to_dict` | method | `estorides_core/source_health_monitoring.py:146` | `def to_dict(self)` |
| `to_dict` | method | `estorides_core/source_health_monitoring.py:184` | `def to_dict(self)` |
| `Source` | class | `estorides_core/source_loader.py:41` | `class Source` |
| `SourceRegistry` | class | `estorides_core/source_loader.py:145` | `class SourceRegistry` |
| `_Layer` | class | `estorides_core/source_loader.py:62` | `class _Layer(NamedTuple)` |
| `__getattr__` | method | `estorides_core/source_loader.py:50` | `def __getattr__(self, key)` |
| `__init__` | method | `estorides_core/source_loader.py:47` | `def __init__(self, data)` |
| `__init__` | method | `estorides_core/source_loader.py:151` | `def __init__(self, sources_dir, user_dir)` |
| `_apply_policy` | function | `estorides_core/source_loader.py:123` | `def _apply_policy(source, shipped)` |
| `_endpoint` | function | `estorides_core/source_loader.py:77` | `def _endpoint(source)` |
| `_read_layer` | method | `estorides_core/source_loader.py:177` | `def _read_layer(self, base, origin, shipped)` |
| `_refuse` | function | `estorides_core/source_loader.py:95` | `def _refuse(problem, fix)` |
| `_secret_issues` | function | `estorides_core/source_loader.py:83` | `def _secret_issues(source, shipped)` |
| `_secrets_used` | function | `estorides_core/source_loader.py:67` | `def _secrets_used(source)` |
| `_tool_issues` | function | `estorides_core/source_loader.py:99` | `def _tool_issues(source)` |
| `all` | method | `estorides_core/source_loader.py:217` | `def all(self)` |
| `by_category` | method | `estorides_core/source_loader.py:225` | `def by_category(self, category)` |
| `catalog` | method | `estorides_core/source_loader.py:220` | `def catalog(self)` |
| `categories` | method | `estorides_core/source_loader.py:228` | `def categories(self)` |
| `check` | method | `estorides_core/source_loader.py:264` | `def check(self, data)` |
| `dump_yaml` | function | `estorides_core/source_loader.py:57` | `def dump_yaml(source)` |
| `filter` | method | `estorides_core/source_loader.py:234` | `def filter(self)` |
| `get` | method | `estorides_core/source_loader.py:214` | `def get(self, name)` |
| `load` | method | `estorides_core/source_loader.py:162` | `def load(self)` |
| `names` | method | `estorides_core/source_loader.py:231` | `def names(self)` |
| `origin` | method | `estorides_core/source_loader.py:255` | `def origin(self, name)` |
| `remove` | method | `estorides_core/source_loader.py:298` | `def remove(self, name)` |
| `report` | function | `estorides_core/source_loader.py:180` | `def report(path, name, loaded, issues)` |
| `save` | method | `estorides_core/source_loader.py:273` | `def save(self, data)` |
| `set_enabled` | method | `estorides_core/source_loader.py:293` | `def set_enabled(self, name, enabled)` |
| `summary` | method | `estorides_core/source_loader.py:309` | `def summary(self)` |
| `EntryModel` | class | `estorides_core/source_schema.py:172` | `class EntryModel(BaseModel)` |
| `SourceCheck` | class | `estorides_core/source_schema.py:91` | `class SourceCheck(NamedTuple)` |
| `SourceInvalid` | class | `estorides_core/source_schema.py:98` | `class SourceInvalid(ValueError)` |
| `SourceIssue` | class | `estorides_core/source_schema.py:80` | `class SourceIssue` |
| `_HttpTool` | class | `estorides_core/source_schema.py:178` | `class _HttpTool(EntryModel)` |
| `_Pagination` | class | `estorides_core/source_schema.py:235` | `class _Pagination(EntryModel)` |
| `_Source` | class | `estorides_core/source_schema.py:259` | `class _Source(EntryModel)` |
| `_SystemTool` | class | `estorides_core/source_schema.py:198` | `class _SystemTool(EntryModel)` |
| `__init__` | method | `estorides_core/source_schema.py:101` | `def __init__(self, issues)` |
| `_args` | method | `estorides_core/source_schema.py:216` | `def _args(cls, value)` |
| `_bad` | function | `estorides_core/source_schema.py:107` | `def _bad(problem, fix)` |
| `_binary` | method | `estorides_core/source_schema.py:209` | `def _binary(cls, value)` |
| `_check_placeholders` | function | `estorides_core/source_schema.py:134` | `def _check_placeholders(text, allowed)` |
| `_did_you_mean` | function | `estorides_core/source_schema.py:111` | `def _did_you_mean(value, options)` |
| `_drop_blank` | function | `estorides_core/source_schema.py:386` | `def _drop_blank(raw)` |
| `_explain` | function | `estorides_core/source_schema.py:372` | `def _explain(error, root)` |
| `_http_value` | function | `estorides_core/source_schema.py:141` | `def _http_value(value)` |
| `_issues` | function | `estorides_core/source_schema.py:407` | `def _issues(errors, root)` |
| `_key_env` | method | `estorides_core/source_schema.py:317` | `def _key_env(cls, value, info)` |
| `_kind` | method | `estorides_core/source_schema.py:306` | `def _kind(cls, value, info)` |
| `_label` | function | `estorides_core/source_schema.py:368` | `def _label(path)` |
| `_one_of` | function | `estorides_core/source_schema.py:119` | `def _one_of(options)` |
| `_one_reader` | method | `estorides_core/source_schema.py:329` | `def _one_reader(cls, value, info)` |
| `_output_file` | method | `estorides_core/source_schema.py:228` | `def _output_file(cls, value)` |
| `_path` | function | `estorides_core/source_schema.py:357` | `def _path(error)` |
| `_points_only` | method | `estorides_core/source_schema.py:295` | `def _points_only(cls, value, info)` |
| `_split_commas` | function | `estorides_core/source_schema.py:130` | `def _split_commas(value)` |
| `_tool_tag` | function | `estorides_core/source_schema.py:247` | `def _tool_tag(value)` |
| `_url` | method | `estorides_core/source_schema.py:187` | `def _url(cls, value)` |
| `_validate` | function | `estorides_core/source_schema.py:394` | `def _validate(raw)` |
| `check` | function | `estorides_core/source_schema.py:122` | `def check(value)` |
| `check_name` | function | `estorides_core/source_schema.py:154` | `def check_name(value)` |
| `check_selectors` | function | `estorides_core/source_schema.py:162` | `def check_selectors(value)` |
| `check_source` | function | `estorides_core/source_schema.py:422` | `def check_source(raw)` |
| `compact_source` | function | `estorides_core/source_schema.py:472` | `def compact_source(source)` |
| `explain` | function | `estorides_core/source_schema.py:416` | `def explain(exc, model)` |
| `repair_source` | function | `estorides_core/source_schema.py:443` | `def repair_source(raw)` |
| `source_json_schema` | function | `estorides_core/source_schema.py:481` | `def source_json_schema()` |
| `to_dict` | method | `estorides_core/source_schema.py:87` | `def to_dict(self)` |
| `Trial` | class | `estorides_core/source_trial.py:38` | `class Trial` |
| `_Fetcher` | class | `estorides_core/source_trial.py:32` | `class _Fetcher(Protocol)` |
| `_shown` | function | `estorides_core/source_trial.py:63` | `def _shown(parsed, name)` |
| `_text` | function | `estorides_core/source_trial.py:55` | `def _text(raw)` |
| `fetch_one` | method | `estorides_core/source_trial.py:33` | `def fetch_one(self, source, query, limits)` |
| `read_sample` | function | `estorides_core/source_trial.py:75` | `def read_sample(source, text)` |
| `to_dict` | method | `estorides_core/source_trial.py:51` | `def to_dict(self)` |
| `try_source` | function | `estorides_core/source_trial.py:90` | `def try_source(fetcher, source, query, grant)` |
| `DictMixin` | class | `estorides_core/sqlite_store.py:109` | `class DictMixin` |
| `SqliteStore` | class | `estorides_core/sqlite_store.py:34` | `class SqliteStore` |
| `__del__` | method | `estorides_core/sqlite_store.py:89` | `def __del__(self)` |
| `__init__` | method | `estorides_core/sqlite_store.py:50` | `def __init__(self, path)` |
| `_init_schema` | method | `estorides_core/sqlite_store.py:66` | `def _init_schema(self)` |
| `_tx` | method | `estorides_core/sqlite_store.py:72` | `def _tx(self)` |
| `close` | method | `estorides_core/sqlite_store.py:82` | `def close(self)` |
| `to_dict` | method | `estorides_core/sqlite_store.py:112` | `def to_dict(self)` |
| `GuardResult` | class | `estorides_core/ssrf_guard.py:99` | `class GuardResult` |
| `SSRFError` | class | `estorides_core/ssrf_guard.py:269` | `class SSRFError(ValueError)` |
| `__bool__` | method | `estorides_core/ssrf_guard.py:105` | `def __bool__(self)` |
| `_is_blocked_v4` | function | `estorides_core/ssrf_guard.py:110` | `def _is_blocked_v4(ip)` |
| `_is_blocked_v6` | function | `estorides_core/ssrf_guard.py:114` | `def _is_blocked_v6(addr)` |
| `_is_host_in_blocked_literal` | function | `estorides_core/ssrf_guard.py:134` | `def _is_host_in_blocked_literal(host)` |
| `_load_allowlist` | function | `estorides_core/ssrf_guard.py:189` | `def _load_allowlist()` |
| `_matches_allowlist` | function | `estorides_core/ssrf_guard.py:172` | `def _matches_allowlist(host, allowlist)` |
| `_normalise_host` | function | `estorides_core/ssrf_guard.py:126` | `def _normalise_host(host)` |
| `_resolve` | function | `estorides_core/ssrf_guard.py:155` | `def _resolve(host)` |
| `assert_safe` | function | `estorides_core/ssrf_guard.py:262` | `def assert_safe(url)` |
| `check_url` | function | `estorides_core/ssrf_guard.py:194` | `def check_url(url)` |
| `Relationship` | class | `estorides_core/supply_chain.py:78` | `class Relationship` |
| `SharedInfra` | class | `estorides_core/supply_chain.py:66` | `class SharedInfra` |
| `SupplyChainResult` | class | `estorides_core/supply_chain.py:89` | `class SupplyChainResult` |
| `ThirdParty` | class | `estorides_core/supply_chain.py:54` | `class ThirdParty` |
| `analyse_third_parties` | function | `estorides_core/supply_chain.py:129` | `def analyse_third_parties(third_parties, subsidiaries)` |
| `detect_cdn` | function | `estorides_core/supply_chain.py:122` | `def detect_cdn(cname)` |
| `detect_mx_provider` | function | `estorides_core/supply_chain.py:106` | `def detect_mx_provider(mx_records)` |
| `detect_ns_provider` | function | `estorides_core/supply_chain.py:114` | `def detect_ns_provider(ns_records)` |
| `detect_shared_infrastructure` | function | `estorides_core/supply_chain.py:140` | `def detect_shared_infrastructure(asn)` |
| `to_dict` | method | `estorides_core/supply_chain.py:61` | `def to_dict(self)` |
| `to_dict` | method | `estorides_core/supply_chain.py:73` | `def to_dict(self)` |
| `to_dict` | method | `estorides_core/supply_chain.py:84` | `def to_dict(self)` |
| `to_dict` | method | `estorides_core/supply_chain.py:96` | `def to_dict(self)` |
| `OptionInjectionError` | class | `estorides_core/system_app_sources.py:55` | `class OptionInjectionError(ValueError)` |
| `SystemAppResult` | class | `estorides_core/system_app_sources.py:61` | `class SystemAppResult` |
| `_output_path` | function | `estorides_core/system_app_sources.py:132` | `def _output_path(template, query, outdir)` |
| `_read_capped` | function | `estorides_core/system_app_sources.py:140` | `def _read_capped(path, cap)` |
| `call` | function | `estorides_core/system_app_sources.py:252` | `def call(arguments, seconds)` |
| `execute` | function | `estorides_core/system_app_sources.py:181` | `def execute(source, query)` |
| `fail` | function | `estorides_core/system_app_sources.py:203` | `def fail(code, message)` |
| `is_system_app` | function | `estorides_core/system_app_sources.py:87` | `def is_system_app(source)` |
| `parse_tool_output` | function | `estorides_core/system_app_sources.py:151` | `def parse_tool_output(source_name, parser, data)` |
| `render_args` | function | `estorides_core/system_app_sources.py:102` | `def render_args(args, query, outdir)` |
| `repl` | function | `estorides_core/system_app_sources.py:120` | `def repl(m)` |
| `to_dict` | method | `estorides_core/system_app_sources.py:82` | `def to_dict(self)` |
| `tool_available` | function | `estorides_core/system_app_sources.py:97` | `def tool_available(binary)` |
| `Tech` | class | `estorides_core/tech_fingerprint.py:89` | `class Tech` |
| `TechFingerprintResult` | class | `estorides_core/tech_fingerprint.py:102` | `class TechFingerprintResult` |
| `_add` | function | `estorides_core/tech_fingerprint.py:129` | `def _add(name, category, version, source, confidence)` |
| `fingerprint` | function | `estorides_core/tech_fingerprint.py:115` | `def fingerprint(headers, html, cookies, status)` |
| `to_dict` | method | `estorides_core/tech_fingerprint.py:97` | `def to_dict(self)` |
| `to_dict` | method | `estorides_core/tech_fingerprint.py:107` | `def to_dict(self)` |
| `ToolSpec` | class | `estorides_core/tool_catalog.py:98` | `class ToolSpec(BaseModel)` |
| `_binary_is_the_name` | method | `estorides_core/tool_catalog.py:114` | `def _binary_is_the_name(cls, data)` |
| `_is_acceptable` | method | `estorides_core/tool_catalog.py:118` | `def _is_acceptable(self)` |
| `_reaches_outside` | function | `estorides_core/tool_catalog.py:90` | `def _reaches_outside(arg)` |
| `_state` | function | `estorides_core/tool_catalog.py:159` | `def _state(folder)` |
| `_tools` | function | `estorides_core/tool_catalog.py:170` | `def _tools(shipped, user, only, _state)` |
| `_uses` | function | `estorides_core/tool_catalog.py:75` | `def _uses(arg, option)` |
| `all_args` | function | `estorides_core/tool_catalog.py:64` | `def all_args(tool)` |
| `below_floor` | function | `estorides_core/tool_catalog.py:189` | `def below_floor(contact, floor)` |
| `contact_floor` | method | `estorides_core/tool_catalog.py:125` | `def contact_floor(self, args)` |
| `find_tool` | function | `estorides_core/tool_catalog.py:184` | `def find_tool(binary)` |
| `is_general_purpose` | function | `estorides_core/tool_catalog.py:69` | `def is_general_purpose(name)` |
| `read_tools` | function | `estorides_core/tool_catalog.py:144` | `def read_tools(folder)` |
| `refused_arg` | method | `estorides_core/tool_catalog.py:131` | `def refused_arg(self, args)` |
| `tools` | function | `estorides_core/tool_catalog.py:178` | `def tools()` |
| `ToolStatus` | class | `estorides_core/tool_doctor.py:34` | `class ToolStatus` |
| `_check` | function | `estorides_core/tool_doctor.py:85` | `def _check(status, spec, args, run)` |
| `_output` | function | `estorides_core/tool_doctor.py:46` | `def _output(binary, args, run)` |
| `_subcommand` | function | `estorides_core/tool_doctor.py:63` | `def _subcommand(args)` |
| `_unknown_options` | function | `estorides_core/tool_doctor.py:73` | `def _unknown_options(args, known)` |
| `_version` | function | `estorides_core/tool_doctor.py:51` | `def _version(text)` |
| `doctor` | function | `estorides_core/tool_doctor.py:100` | `def doctor(sources)` |
| `tool_help` | function | `estorides_core/tool_doctor.py:68` | `def tool_help(binary)` |
| `InstallRecipe` | class | `estorides_core/tool_install.py:93` | `class InstallRecipe` |
| `InstallResult` | class | `estorides_core/tool_install.py:119` | `class InstallResult` |
| `_check_shell_command` | function | `estorides_core/tool_install.py:164` | `def _check_shell_command(command)` |
| `_elevate` | function | `estorides_core/tool_install.py:133` | `def _elevate(cmd)` |
| `_first_invalid_field` | function | `estorides_core/tool_install.py:229` | `def _first_invalid_field(recipe)` |
| `_install_apt` | function | `estorides_core/tool_install.py:313` | `def _install_apt(recipe)` |
| `_install_git` | function | `estorides_core/tool_install.py:339` | `def _install_git(recipe)` |
| `_install_pipx` | function | `estorides_core/tool_install.py:326` | `def _install_pipx(recipe)` |
| `_needs_elevation` | function | `estorides_core/tool_install.py:172` | `def _needs_elevation(command)` |
| `_recipe_path` | function | `estorides_core/tool_install.py:213` | `def _recipe_path(name)` |
| `_recipe_table` | function | `estorides_core/tool_install.py:197` | `def _recipe_table()` |
| `_run` | function | `estorides_core/tool_install.py:148` | `def _run(cmd)` |
| `_tools_root` | function | `estorides_core/tool_install.py:335` | `def _tools_root()` |
| `_verify` | function | `estorides_core/tool_install.py:472` | `def _verify(binary)` |
| `has_apt` | method | `estorides_core/tool_install.py:108` | `def has_apt(self)` |
| `has_git` | method | `estorides_core/tool_install.py:114` | `def has_git(self)` |
| `has_pipx` | method | `estorides_core/tool_install.py:111` | `def has_pipx(self)` |
| `install_tool` | function | `estorides_core/tool_install.py:378` | `def install_tool(tool_name)` |
| `is_valid_binary` | function | `estorides_core/tool_install.py:192` | `def is_valid_binary(name)` |
| `is_valid_recipe_name` | function | `estorides_core/tool_install.py:187` | `def is_valid_recipe_name(name)` |
| `list_recipes` | function | `estorides_core/tool_install.py:307` | `def list_recipes()` |
| `load_recipe` | function | `estorides_core/tool_install.py:241` | `def load_recipe(name)` |
| `main` | function | `estorides_core/tool_install.py:482` | `def main(argv)` |
| `recipe_available` | function | `estorides_core/tool_install.py:291` | `def recipe_available(name)` |
| `to_dict` | method | `estorides_core/tool_install.py:129` | `def to_dict(self)` |
| `tool_available` | function | `estorides_core/tool_install.py:296` | `def tool_available(binary)` |
| `ToolError` | class | `estorides_core/tool_runner.py:43` | `class ToolError(Exception)` |
| `ToolErrorResult` | class | `estorides_core/tool_runner.py:82` | `class ToolErrorResult` |
| `ToolInjectionError` | class | `estorides_core/tool_runner.py:51` | `class ToolInjectionError(ToolError)` |
| `ToolLimits` | class | `estorides_core/tool_runner.py:207` | `class ToolLimits` |
| `ToolNotAllowedError` | class | `estorides_core/tool_runner.py:47` | `class ToolNotAllowedError(ToolError)` |
| `ToolNotFoundError` | class | `estorides_core/tool_runner.py:55` | `class ToolNotFoundError(ToolError)` |
| `ToolResult` | class | `estorides_core/tool_runner.py:64` | `class ToolResult` |
| `ToolStopped` | class | `estorides_core/tool_runner.py:216` | `class ToolStopped(TimeoutExpired)` |
| `ToolTimeoutError` | class | `estorides_core/tool_runner.py:59` | `class ToolTimeoutError(ToolError)` |
| `_Captured` | class | `estorides_core/tool_runner.py:162` | `class _Captured` |
| `_capture` | function | `estorides_core/tool_runner.py:261` | `def _capture(cmd)` |
| `_check_allowlist` | function | `estorides_core/tool_runner.py:110` | `def _check_allowlist(tool_name)` |
| `_check_injection` | function | `estorides_core/tool_runner.py:93` | `def _check_injection(args)` |
| `_kill_group` | function | `estorides_core/tool_runner.py:196` | `def _kill_group(proc)` |
| `_kill_strays` | function | `estorides_core/tool_runner.py:178` | `def _kill_strays(marker)` |
| `_last_words` | function | `estorides_core/tool_runner.py:172` | `def _last_words(stdout)` |
| `_never` | function | `estorides_core/tool_runner.py:202` | `def _never()` |
| `_parse_entities_generic` | function | `estorides_core/tool_runner.py:117` | `def _parse_entities_generic(stdout, tool_name)` |
| `_read_streams` | function | `estorides_core/tool_runner.py:220` | `def _read_streams(proc, cap, deadline, should_stop)` |
| `_resolve_binary` | function | `estorides_core/tool_runner.py:103` | `def _resolve_binary(tool_name)` |
| `_tool_env` | function | `estorides_core/tool_runner.py:156` | `def _tool_env()` |
| `fail` | function | `estorides_core/tool_runner.py:300` | `def fail(code, message)` |
| `run_tool` | function | `estorides_core/tool_runner.py:288` | `def run_tool(tool_name, args, target, timeout, max_output_bytes, cwd, should_stop)` |
| `to_dict` | method | `estorides_core/tool_runner.py:77` | `def to_dict(self)` |
| `to_dict` | method | `estorides_core/tool_runner.py:89` | `def to_dict(self)` |
| `TrustRefused` | class | `estorides_core/tool_trust.py:24` | `class TrustRefused(ValueError)` |
| `_modifiable_by_others` | function | `estorides_core/tool_trust.py:28` | `def _modifiable_by_others(path)` |
| `trust` | function | `estorides_core/tool_trust.py:40` | `def trust(binary)` |
| `Transform` | class | `estorides_core/transforms.py:73` | `class Transform` |
| `TransformRegistry` | class | `estorides_core/transforms.py:227` | `class TransformRegistry` |
| `_T` | function | `estorides_core/transforms.py:443` | `def _T(id, label, tier, applies, runner, description, output_types, cost)` |
| `__init__` | method | `estorides_core/transforms.py:230` | `def __init__(self)` |
| `_empty` | function | `estorides_core/transforms.py:98` | `def _empty(root_type, value)` |
| `_filter_runner` | function | `estorides_core/transforms.py:123` | `def _filter_runner(relations)` |
| `_norm` | function | `estorides_core/transforms.py:132` | `def _norm(s)` |
| `_osiris` | function | `estorides_core/transforms.py:137` | `def _osiris()` |
| `_resolver_filtered` | function | `estorides_core/transforms.py:102` | `def _resolver_filtered(ent_type, value, relations)` |
| `_run_bgp` | function | `estorides_core/transforms.py:145` | `def _run_bgp(ent_type, value)` |
| `_run_github` | function | `estorides_core/transforms.py:196` | `def _run_github(ent_type, value)` |
| `_run_leaks` | function | `estorides_core/transforms.py:171` | `def _run_leaks(ent_type, value)` |
| `_static_runner` | function | `estorides_core/transforms.py:334` | `def _static_runner(nodes_tpl, links_tpl)` |
| `_str_list` | function | `estorides_core/transforms.py:324` | `def _str_list(raw)` |
| `_transform_from_yaml` | function | `estorides_core/transforms.py:364` | `def _transform_from_yaml(raw, origin)` |
| `for_type` | method | `estorides_core/transforms.py:236` | `def for_type(self, ent_type)` |
| `iter_sse_events` | function | `estorides_core/transforms.py:408` | `def iter_sse_events(transform_id, ent_type, value, runner)` |
| `load_yaml_dir` | method | `estorides_core/transforms.py:282` | `def load_yaml_dir(self, directory)` |
| `register` | method | `estorides_core/transforms.py:233` | `def register(self, t)` |
| `run` | function | `estorides_core/transforms.py:124` | `def run(ent_type, value)` |
| `run` | method | `estorides_core/transforms.py:248` | `def run(self, transform_id, ent_type, value)` |
| `run` | function | `estorides_core/transforms.py:337` | `def run(ent_type, value)` |
| `sub` | function | `estorides_core/transforms.py:340` | `def sub(s, depth)` |
| `summary` | method | `estorides_core/transforms.py:85` | `def summary(self)` |
| `_strip_diacritics` | function | `estorides_core/transliteration.py:75` | `def _strip_diacritics(text)` |
| `consonant_skeleton` | function | `estorides_core/transliteration.py:111` | `def consonant_skeleton(text)` |
| `is_non_latin` | function | `estorides_core/transliteration.py:138` | `def is_non_latin(text)` |
| `to_latin` | function | `estorides_core/transliteration.py:86` | `def to_latin(text)` |
| `YamlFolder` | class | `estorides_core/user_catalog.py:74` | `class YamlFolder` |
| `__init__` | method | `estorides_core/user_catalog.py:77` | `def __init__(self, path)` |
| `_drop` | method | `estorides_core/user_catalog.py:96` | `def _drop(self, name, keep)` |
| `_is` | function | `estorides_core/user_catalog.py:115` | `def _is(doc, name)` |
| `_write` | function | `estorides_core/user_catalog.py:60` | `def _write(path, docs)` |
| `parse_yaml_documents` | function | `estorides_core/user_catalog.py:35` | `def parse_yaml_documents(text)` |
| `put` | method | `estorides_core/user_catalog.py:80` | `def put(self, name, data)` |
| `read_yaml_documents` | function | `estorides_core/user_catalog.py:50` | `def read_yaml_documents(path)` |
| `remove` | method | `estorides_core/user_catalog.py:92` | `def remove(self, name)` |
| `yaml_paths` | function | `estorides_core/user_catalog.py:30` | `def yaml_paths(folder)` |
| `Query` | class | `estorides_core/validation.py:63` | `class Query` |
| `QueryValidationError` | class | `estorides_core/validation.py:55` | `class QueryValidationError(ValueError)` |
| `__init__` | method | `estorides_core/validation.py:57` | `def __init__(self, reason, message)` |
| `__str__` | method | `estorides_core/validation.py:69` | `def __str__(self)` |
| `_strip_and_collapse` | function | `estorides_core/validation.py:73` | `def _strip_and_collapse(text)` |
| `validate_query` | function | `estorides_core/validation.py:85` | `def validate_query(raw)` |
| `DefaultCred` | class | `estorides_core/vuln_correlation.py:14` | `class DefaultCred` |
| `VulnCorrelationResult` | class | `estorides_core/vuln_correlation.py:43` | `class VulnCorrelationResult` |
| `VulnEntry` | class | `estorides_core/vuln_correlation.py:24` | `class VulnEntry` |
| `_parsed_version` | function | `estorides_core/vuln_correlation.py:141` | `def _parsed_version(version)` |
| `_version_in_range` | function | `estorides_core/vuln_correlation.py:153` | `def _version_in_range(version, v_start, v_end)` |
| `compute_attack_readiness` | function | `estorides_core/vuln_correlation.py:228` | `def compute_attack_readiness(vulnerabilities)` |
| `correlate_technologies` | function | `estorides_core/vuln_correlation.py:202` | `def correlate_technologies(technologies)` |
| `lookup_cve_for_tech` | function | `estorides_core/vuln_correlation.py:169` | `def lookup_cve_for_tech(tech_name, version)` |
| `to_dict` | method | `estorides_core/vuln_correlation.py:19` | `def to_dict(self)` |
| `to_dict` | method | `estorides_core/vuln_correlation.py:38` | `def to_dict(self)` |
| `to_dict` | method | `estorides_core/vuln_correlation.py:52` | `def to_dict(self)` |
| `AuthGate` | class | `estorides_core/web_security.py:342` | `class AuthGate` |
| `WebSecurityConfig` | class | `estorides_core/web_security.py:87` | `class WebSecurityConfig` |
| `_cors_preflight` | function | `estorides_core/web_security.py:250` | `def _cors_preflight()` |
| `_current_gate` | function | `estorides_core/web_security.py:441` | `def _current_gate()` |
| `_env_str` | function | `estorides_core/web_security.py:137` | `def _env_str(name, default)` |
| `_extract_bearer_token` | function | `estorides_core/web_security.py:287` | `def _extract_bearer_token()` |
| `_redirect_to_https` | function | `estorides_core/web_security.py:203` | `def _redirect_to_https()` |
| `_security_headers` | function | `estorides_core/web_security.py:217` | `def _security_headers(resp)` |
| `auth_meta_for_index` | method | `estorides_core/web_security.py:363` | `def auth_meta_for_index(self)` |
| `auto_generated_token` | function | `estorides_core/web_security.py:445` | `def auto_generated_token()` |
| `build_https_url` | function | `estorides_core/web_security.py:58` | `def build_https_url(public_host, path, query_string)` |
| `check` | method | `estorides_core/web_security.py:355` | `def check(self)` |
| `enabled` | method | `estorides_core/web_security.py:352` | `def enabled(self)` |
| `install_auth_gate` | function | `estorides_core/web_security.py:422` | `def install_auth_gate(app, gate)` |
| `install_security` | function | `estorides_core/web_security.py:169` | `def install_security(app, cfg)` |
| `is_cors_enabled` | method | `estorides_core/web_security.py:128` | `def is_cors_enabled(self)` |
| `is_origin_allowed` | method | `estorides_core/web_security.py:132` | `def is_origin_allowed(self)` |
| `issue_session_cookie_kwargs` | method | `estorides_core/web_security.py:372` | `def issue_session_cookie_kwargs(self)` |
| `load_security_config` | function | `estorides_core/web_security.py:144` | `def load_security_config()` |
| `make_auth_gate` | function | `estorides_core/web_security.py:322` | `def make_auth_gate()` |
| `require_auth` | function | `estorides_core/web_security.py:389` | `def require_auth(view)` |
| `wrapper` | function | `estorides_core/web_security.py:403` | `def wrapper()` |
| `_have_age` | function | `estorides_export/encryption.py:46` | `def _have_age()` |
| `encrypt_file` | function | `estorides_export/encryption.py:50` | `def encrypt_file(plaintext_path, recipient_pubkey)` |
| `export_misp_encrypted` | function | `estorides_export/encryption.py:127` | `def export_misp_encrypted(kg, recipient_pubkey, path)` |
| `export_stix_encrypted` | function | `estorides_export/encryption.py:99` | `def export_stix_encrypted(kg, recipient_pubkey, path)` |
| `_category` | function | `estorides_export/misp.py:65` | `def _category(ent_type)` |
| `event_from_graph` | function | `estorides_export/misp.py:36` | `def event_from_graph(kg)` |
| `export` | function | `estorides_export/misp.py:79` | `def export(kg, path)` |
| `ReportMetadata` | class | `estorides_export/recon_report.py:23` | `class ReportMetadata` |
| `ReportResult` | class | `estorides_export/recon_report.py:51` | `class ReportResult` |
| `ReportSection` | class | `estorides_export/recon_report.py:40` | `class ReportSection` |
| `__post_init__` | method | `estorides_export/recon_report.py:29` | `def __post_init__(self)` |
| `build_executive_summary` | function | `estorides_export/recon_report.py:92` | `def build_executive_summary(critical_findings, total_targets, domain, classification)` |
| `build_subdomain_tree` | function | `estorides_export/recon_report.py:67` | `def build_subdomain_tree(subdomains)` |
| `generate_report` | function | `estorides_export/recon_report.py:115` | `def generate_report(query, target_scoring, metadata)` |
| `redact_sensitive` | function | `estorides_export/recon_report.py:61` | `def redact_sensitive(text)` |
| `to_dict` | method | `estorides_export/recon_report.py:35` | `def to_dict(self)` |
| `to_dict` | method | `estorides_export/recon_report.py:46` | `def to_dict(self)` |
| `to_dict` | method | `estorides_export/recon_report.py:57` | `def to_dict(self)` |
| `_analysis` | function | `estorides_export/report.py:159` | `def _analysis(case)` |
| `_diff_section` | function | `estorides_export/report.py:122` | `def _diff_section(diff)` |
| `_iocs` | function | `estorides_export/report.py:78` | `def _iocs(entities)` |
| `_meta_footer` | function | `estorides_export/report.py:180` | `def _meta_footer(case, sources_queried, sources_succeeded)` |
| `_tldr` | function | `estorides_export/report.py:38` | `def _tldr(case, entities, sources_queried, sources_succeeded, diff)` |
| `render_markdown_report` | function | `estorides_export/report.py:197` | `def render_markdown_report(case, entities, sources_queried, sources_succeeded, diff)` |
| `_id` | function | `estorides_export/stix.py:28` | `def _id(stix_type)` |
| `_now` | function | `estorides_export/stix.py:32` | `def _now()` |
| `bundle_from_graph` | function | `estorides_export/stix.py:55` | `def bundle_from_graph(kg)` |
| `export` | function | `estorides_export/stix.py:145` | `def export(kg, path)` |
| `format_context` | function | `estorides_llm/intelligence_prompts.py:97` | `def format_context(sources)` |
| `AnthropicBackend` | class | `estorides_llm/manager.py:326` | `class AnthropicBackend` |
| `LLMBackend` | class | `estorides_llm/manager.py:60` | `class LLMBackend(Protocol)` |
| `LLMManager` | class | `estorides_llm/manager.py:369` | `class LLMManager` |
| `OllamaBackend` | class | `estorides_llm/manager.py:120` | `class OllamaBackend` |
| `OpenAIBackend` | class | `estorides_llm/manager.py:312` | `class OpenAIBackend(_OpenAICompatibleBackend)` |
| `OpenRouterBackend` | class | `estorides_llm/manager.py:319` | `class OpenRouterBackend(_OpenAICompatibleBackend)` |
| `_OpenAICompatibleBackend` | class | `estorides_llm/manager.py:273` | `class _OpenAICompatibleBackend` |
| `__call__` | method | `estorides_llm/manager.py:69` | `def __call__(self, prompt, context, max_tokens, temperature, request_timeout)` |
| `__call__` | method | `estorides_llm/manager.py:230` | `def __call__(self, prompt, context, max_tokens, temperature, request_timeout)` |
| `__call__` | method | `estorides_llm/manager.py:281` | `def __call__(self, prompt, context, max_tokens, temperature, request_timeout)` |
| `__call__` | method | `estorides_llm/manager.py:329` | `def __call__(self, prompt, context, max_tokens, temperature, request_timeout)` |
| `__init__` | method | `estorides_llm/manager.py:370` | `def __init__(self)` |
| `_resolve_model` | method | `estorides_llm/manager.py:134` | `def _resolve_model(self, request_timeout)` |
| `_stub_response` | method | `estorides_llm/manager.py:472` | `def _stub_response(self, prompt, context)` |
| `deco` | function | `estorides_llm/manager.py:105` | `def deco(backend_or_cls)` |
| `generate` | method | `estorides_llm/manager.py:386` | `def generate(self, prompt)` |
| `get_ollama_status` | method | `estorides_llm/manager.py:427` | `def get_ollama_status(self)` |
| `get_status` | method | `estorides_llm/manager.py:124` | `def get_status()` |
| `register` | function | `estorides_llm/manager.py:97` | `def register(name)` |
| `stream` | method | `estorides_llm/manager.py:435` | `def stream(self, prompt)` |
| `stream_generate` | method | `estorides_llm/manager.py:80` | `def stream_generate(self, prompt, context, model, temperature, request_timeout)` |
| `stream_generate` | method | `estorides_llm/manager.py:188` | `def stream_generate(self, prompt, context, model, temperature, request_timeout)` |
| `_RunStreamJob` | class | `estorides_web.py:151` | `class _RunStreamJob` |
| `__init__` | method | `estorides_web.py:159` | `def __init__(self, job_id, query, query_type, case_id)` |
| `_arg_int` | function | `estorides_web.py:121` | `def _arg_int(name, default)` |
| `_client_ip` | function | `estorides_web.py:104` | `def _client_ip()` |
| `_drive` | function | `estorides_web.py:1571` | `def _drive()` |
| `_err` | function | `estorides_web.py:1267` | `def _err()` |
| `_gen` | function | `estorides_web.py:1272` | `def _gen()` |
| `_graph_rag_block` | function | `estorides_web.py:238` | `def _graph_rag_block(query, budget_tokens)` |
| `_new_stream_job_id` | function | `estorides_web.py:189` | `def _new_stream_job_id()` |
| `_provides` | function | `estorides_web.py:85` | `def _provides(service, message)` |
| `_rate_limit_decorator` | function | `estorides_web.py:194` | `def _rate_limit_decorator()` |
| `_run` | function | `estorides_web.py:1680` | `def _run()` |
| `_send_and_cleanup` | function | `estorides_web.py:137` | `def _send_and_cleanup(p, tmpdir)` |
| `_serve_loop` | function | `estorides_web.py:1731` | `def _serve_loop()` |
| `_shape_for_ui` | function | `estorides_web.py:1744` | `def _shape_for_ui(result)` |
| `_sse_response` | function | `estorides_web.py:80` | `def _sse_response(gen)` |
| `_watch_runner` | function | `estorides_web.py:1053` | `def _watch_runner(swatch)` |
| `api_alerts_channels` | function | `estorides_web.py:1178` | `def api_alerts_channels()` |
| `api_alerts_test` | function | `estorides_web.py:1186` | `def api_alerts_test()` |
| `api_analyze_stream` | function | `estorides_web.py:1667` | `def api_analyze_stream()` |
| `api_cases_delete` | function | `estorides_web.py:730` | `def api_cases_delete(case_id)` |
| `api_cases_diff` | function | `estorides_web.py:761` | `def api_cases_diff()` |
| `api_cases_get` | function | `estorides_web.py:716` | `def api_cases_get(case_id)` |
| `api_cases_list` | function | `estorides_web.py:703` | `def api_cases_list()` |
| `api_cases_save` | function | `estorides_web.py:738` | `def api_cases_save(case_id)` |
| `api_discover_jobs` | function | `estorides_web.py:1448` | `def api_discover_jobs()` |
| `api_discover_start` | function | `estorides_web.py:1392` | `def api_discover_start()` |
| `api_discover_stop` | function | `estorides_web.py:1454` | `def api_discover_stop()` |
| `api_discover_stream` | function | `estorides_web.py:1466` | `def api_discover_stream()` |
| `api_export` | function | `estorides_web.py:626` | `def api_export(fmt)` |
| `api_feeds` | function | `estorides_web.py:582` | `def api_feeds()` |
| `api_fusion_analytics_consensus` | function | `estorides_web.py:971` | `def api_fusion_analytics_consensus(eid)` |
| `api_fusion_analytics_corroboration_matrix` | function | `estorides_web.py:990` | `def api_fusion_analytics_corroboration_matrix()` |
| `api_fusion_analytics_entity_summary` | function | `estorides_web.py:951` | `def api_fusion_analytics_entity_summary(eid)` |
| `api_fusion_analytics_entity_timeline` | function | `estorides_web.py:941` | `def api_fusion_analytics_entity_timeline(eid)` |
| `api_fusion_analytics_source_stats` | function | `estorides_web.py:961` | `def api_fusion_analytics_source_stats(source_name)` |
| `api_fusion_analytics_top_changed` | function | `estorides_web.py:981` | `def api_fusion_analytics_top_changed()` |
| `api_fusion_entities` | function | `estorides_web.py:902` | `def api_fusion_entities()` |
| `api_fusion_entity` | function | `estorides_web.py:923` | `def api_fusion_entity(eid)` |
| `api_fusion_sources` | function | `estorides_web.py:893` | `def api_fusion_sources()` |
| `api_fusion_stats` | function | `estorides_web.py:885` | `def api_fusion_stats()` |
| `api_graph` | function | `estorides_web.py:481` | `def api_graph()` |
| `api_intel_graph` | function | `estorides_web.py:825` | `def api_intel_graph()` |
| `api_intel_resolve` | function | `estorides_web.py:786` | `def api_intel_resolve()` |
| `api_intel_stats` | function | `estorides_web.py:864` | `def api_intel_stats()` |
| `api_lan_scan` | function | `estorides_web.py:443` | `def api_lan_scan()` |
| `api_lan_scope` | function | `estorides_web.py:435` | `def api_lan_scope()` |
| `api_ollama_status` | function | `estorides_web.py:361` | `def api_ollama_status()` |
| `api_osiris_bgp` | function | `estorides_web.py:1295` | `def api_osiris_bgp()` |
| `api_osiris_github` | function | `estorides_web.py:1337` | `def api_osiris_github()` |
| `api_osiris_kev` | function | `estorides_web.py:1365` | `def api_osiris_kev()` |
| `api_osiris_leaks` | function | `estorides_web.py:1351` | `def api_osiris_leaks()` |
| `api_osiris_mac` | function | `estorides_web.py:1309` | `def api_osiris_mac()` |
| `api_osiris_malware` | function | `estorides_web.py:1374` | `def api_osiris_malware()` |
| `api_osiris_phone` | function | `estorides_web.py:1323` | `def api_osiris_phone()` |
| `api_osiris_threats` | function | `estorides_web.py:1379` | `def api_osiris_threats()` |
| `api_profiles` | function | `estorides_web.py:1516` | `def api_profiles()` |
| `api_run` | function | `estorides_web.py:367` | `def api_run()` |
| `api_run_stream` | function | `estorides_web.py:1620` | `def api_run_stream()` |
| `api_run_stream_start` | function | `estorides_web.py:1524` | `def api_run_stream_start()` |
| `api_run_stream_stop` | function | `estorides_web.py:1608` | `def api_run_stream_stop()` |
| `api_scheduler_status` | function | `estorides_web.py:1202` | `def api_scheduler_status()` |
| `api_socmint_discover` | function | `estorides_web.py:1034` | `def api_socmint_discover()` |
| `api_socmint_platforms` | function | `estorides_web.py:1026` | `def api_socmint_platforms()` |
| `api_socmint_resolve` | function | `estorides_web.py:1004` | `def api_socmint_resolve()` |
| `api_status` | function | `estorides_web.py:355` | `def api_status()` |
| `api_transform_run` | function | `estorides_web.py:1234` | `def api_transform_run()` |
| `api_transform_stream` | function | `estorides_web.py:1256` | `def api_transform_stream()` |
| `api_transforms` | function | `estorides_web.py:1220` | `def api_transforms()` |
| `api_watch_create` | function | `estorides_web.py:1086` | `def api_watch_create()` |

Next: [SYMBOLS_p4.md](SYMBOLS_p4.md)
