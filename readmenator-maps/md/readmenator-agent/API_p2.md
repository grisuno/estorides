# API (page 2 of 4)
Previous: [API.md](API.md)

## estorides_core/monitoring.py
Depends on: `estorides_core/config.py`, `estorides_core/sqlite_store.py`
Imported by: `estorides_cli.py`, `estorides_web.py`, `tests/test_cli_watch.py`, `tests/test_monitoring.py`
- `WatchTarget.to_dict` (method) `estorides_core/monitoring.py:111` `def to_dict(self)`
- `WatchTarget.from_dict` (method) `estorides_core/monitoring.py:127` `def from_dict(cls, d)`
- `WatchTarget.from_row` (method) `estorides_core/monitoring.py:143` `def from_row(cls, row)`
- `wait` (function) `estorides_core/monitoring.py:164` `def wait()`
- `WatchStore.create_watch` (method) `estorides_core/monitoring.py:182` `def create_watch(self, watch)` -- Persist a new watch target.
- `WatchStore.get_watch` (method) `estorides_core/monitoring.py:197` `def get_watch(self, watch_id)`
- `WatchStore.update_watch` (method) `estorides_core/monitoring.py:206` `def update_watch(self, watch)`
- `WatchStore.delete_watch` (method) `estorides_core/monitoring.py:219` `def delete_watch(self, watch_id)`
- `WatchStore.list_watches` (method) `estorides_core/monitoring.py:223` `def list_watches(self, enabled_only)`
- `WatchStore.due_watches` (method) `estorides_core/monitoring.py:233` `def due_watches(self, now)` -- Return enabled watches whose next_run_at <= now.
- `WatchStore.record_run_start` (method) `estorides_core/monitoring.py:246` `def record_run_start(self, watch_id)` -- Record a watch run start, return history entry id.
- `WatchStore.record_run_complete` (method) `estorides_core/monitoring.py:255` `def record_run_complete(self, history_id, status, entity_count, obs_count, error, alert_sent)`
- `WatchStore.history` (method) `estorides_core/monitoring.py:268` `def history(self, watch_id, limit)`
- `WatchStore.stats` (method) `estorides_core/monitoring.py:285` `def stats(self)`
- `WatchScheduler.__init__` (method) `estorides_core/monitoring.py:306` `def __init__(self, store, runner, alerter)`
- `WatchScheduler.running` (method) `estorides_core/monitoring.py:319` `def running(self)`
- `WatchScheduler.has_runner` (method) `estorides_core/monitoring.py:323` `def has_runner(self)` -- True once an executor has been wired via set_runner().
- `WatchScheduler.start` (method) `estorides_core/monitoring.py:327` `def start(self)`
- `WatchScheduler.stop` (method) `estorides_core/monitoring.py:338` `def stop(self)`
- `WatchScheduler.set_runner` (method) `estorides_core/monitoring.py:344` `def set_runner(self, runner)` -- Set the orchestrator runner function (sync or async).
- `WatchScheduler.set_alerter` (method) `estorides_core/monitoring.py:348` `def set_alerter(self, alerter)` -- Set the alert dispatcher.

## estorides_core/observation_models.py
Depends on: `estorides_core/config.py`
Imported by: `tests/properties/test_observation_models_properties.py`, `tests/test_observation_models.py`
- `ObservationMeta.to_legacy_dict` (method) `estorides_core/observation_models.py:95` `def to_legacy_dict(self)`
- `Observation.to_legacy_dict` (method) `estorides_core/observation_models.py:128` `def to_legacy_dict(self)`
- `ObservedEntity.to_legacy_dict` (method) `estorides_core/observation_models.py:163` `def to_legacy_dict(self)`
- `RunResult.to_legacy_dict` (method) `estorides_core/observation_models.py:183` `def to_legacy_dict(self)`

## estorides_core/ontology.py
Depends on: `estorides_core/config.py`, `estorides_core/ssrf_guard.py`
Imported by: `estorides_core/intel_resolver.py`, `estorides_core/orchestrator.py`
- `SanctionEntry.to_dict` (method) `estorides_core/ontology.py:77` `def to_dict(self)`
- `SanctionsIndex.__init__` (method) `estorides_core/ontology.py:113` `def __init__(self)`
- `SanctionsIndex.is_ready` (method) `estorides_core/ontology.py:129` `def is_ready(self)`
- `SanctionsIndex.entries` (method) `estorides_core/ontology.py:132` `def entries(self)` -- Return the current snapshot, loading if necessary.
- `SanctionsIndex.lookup` (method) `estorides_core/ontology.py:138` `def lookup(self, name)` -- Find sanction entries whose name or alias matches `name`.
- `SanctionsIndex.lookup_crypto` (method) `estorides_core/ontology.py:146` `def lookup_crypto(self, address)` -- Cross-check a BTC/ETH address against the SDN list.
- `SanctionsIndex.size` (method) `estorides_core/ontology.py:163` `def size(self)`
- `WikidataCache.__init__` (method) `estorides_core/ontology.py:271` `def __init__(self)`
- `WikidataCache.get` (method) `estorides_core/ontology.py:277` `def get(self, kind, value)`
- `WikidataCache.put` (method) `estorides_core/ontology.py:291` `def put(self, kind, value, payload)`
- `WikidataCache.stats` (method) `estorides_core/ontology.py:299` `def stats(self)`
- `WikidataCache.clear` (method) `estorides_core/ontology.py:303` `def clear(self)`
- `OntologyEngine.__init__` (method) `estorides_core/ontology.py:312` `def __init__(self)`
- `OntologyEngine.check_observation` (method) `estorides_core/ontology.py:316` `def check_observation(self, observation)` -- Run a single observation through the ontology.

## estorides_core/openapi.py
Imported by: `estorides_web.py`
- `build_openapi` (function) `estorides_core/openapi.py:14` `def build_openapi(app)` -- Build an OpenAPI 3.0 document from Flask routes.

## estorides_core/ops_observability.py
Depends on: `estorides_core/config.py`
Imported by: `estorides_web.py`, `tests/test_ops_observability.py`
- `health_payload` (function) `estorides_core/ops_observability.py:50` `def health_payload()` -- Return liveness body and status code.
- `ready_payload` (function) `estorides_core/ops_observability.py:55` `def ready_payload(source_count, sources_dir_ok)` -- Return readiness body and status code for registry state.
- `record_request` (function) `estorides_core/ops_observability.py:62` `def record_request(endpoint, status)` -- Count one HTTP response by normalized endpoint and status.
- `record_source` (function) `estorides_core/ops_observability.py:72` `def record_source(source, ok)` -- Count one source execution failure when ok is False.
- `reset_metrics` (function) `estorides_core/ops_observability.py:83` `def reset_metrics()` -- Clear all in memory counters for tests and process restart.
- `render_metrics` (function) `estorides_core/ops_observability.py:90` `def render_metrics()` -- Render counters in Prometheus exposition text format.
- `format_event` (function) `estorides_core/ops_observability.py:112` `def format_event(fields, as_json)` -- Format one log event as JSON when opted in else legacy plain text.
- `project_root` (function) `estorides_core/ops_observability.py:130` `def project_root()` -- Expose project root without hardcoding absolute paths in callers.

## estorides_core/orchestrator.py
Depends on: `estorides_core/async_client.py`, `estorides_core/cases.py`, `estorides_core/config.py`, `estorides_core/declarative_parser.py`, `estorides_core/entity_extraction.py`, `estorides_core/entity_resolution.py`, `estorides_core/entity_store.py`, `estorides_core/event_bus.py`, `estorides_core/fusion_store.py`, `estorides_core/graph_kuzu.py`, `estorides_core/intel_resolver.py`, `estorides_core/knowledge_graph.py`, `estorides_core/mitre_attack.py`, `estorides_core/ontology.py`, `estorides_core/pagination.py`, `estorides_core/plate.py`, `estorides_core/plate_web.py`, `estorides_core/recon_fusion.py`, `estorides_core/relationship_inference.py`, `estorides_core/source_loader.py`, `estorides_core/system_app_sources.py`, `estorides_core/tool_runner.py`, `estorides_llm/__init__.py`
Imported by: `estorides_cli.py`, `estorides_cli_catalog.py`, `estorides_cli_sources.py`, `estorides_core/discoverer.py`, `estorides_core/source_trial.py`, `estorides_web.py`, `tests/test_central_config.py`, `tests/test_contact_gate.py`, `tests/test_kali_pack.py`, `tests/test_keyless_sources.py`, `tests/test_opsec_contact.py`, `tests/test_plate_osint.py`, `tests/test_profiles.py`, `tests/test_security_remediation.py`, `tests/test_source_routing.py`, `tests/test_source_schema.py`, `tests/test_system_app_sources.py`
- `pending_system_app_tasks` (function) `estorides_core/orchestrator.py:83` `def pending_system_app_tasks()` -- Number of slow CLI-tool runs still in flight (for the stream gate).
- `repl` (function) `estorides_core/orchestrator.py:173` `def repl(m)`
- `accepts` (function) `estorides_core/orchestrator.py:223` `def accepts(source, query_type)` -- True when a source takes this kind of target, aliases included.
- `Orchestrator.__init__` (method) `estorides_core/orchestrator.py:250` `def __init__(self, registry, llm, kg)`
- `Orchestrator.run` (method) `estorides_core/orchestrator.py:271` `def run(self, query)` -- Run a full intelligence cycle.
- `Orchestrator.fetch_one` (method) `estorides_core/orchestrator.py:887` `def fetch_one(self, source, query, limits)` -- Run a single source, not necessarily saved: (parsed, raw, meta).
- `work` (function) `estorides_core/orchestrator.py:946` `def work()`

## estorides_core/osiris_sources.py
Depends on: `estorides_core/config.py`, `estorides_core/ssrf_guard.py`
- `fetch_bgp` (function) `estorides_core/osiris_sources.py:117` `def fetch_bgp(query)` -- Look up an IP or AS number against bgpview.io (free, no key).
- `fetch_mac` (function) `estorides_core/osiris_sources.py:183` `def fetch_mac(mac)` -- Look up a MAC address against macvendors.co (free, no key).
- `fetch_phone` (function) `estorides_core/osiris_sources.py:231` `def fetch_phone(number)` -- Best-effort phone geolocation.
- `fetch_github_user` (function) `estorides_core/osiris_sources.py:300` `def fetch_github_user(username)` -- Look up a GitHub user (keyless, rate-limited).
- `fetch_leaks` (function) `estorides_core/osiris_sources.py:354` `def fetch_leaks(email)` -- Breach analytics for `email` via xposedornot (free, no key).
- `fetch_cisa_kev` (function) `estorides_core/osiris_sources.py:398` `def fetch_cisa_kev(limit, days)` -- Recently-added CVEs from the CISA KEV feed (authoritative).
- `fetch_malware_c2` (function) `estorides_core/osiris_sources.py:450` `def fetch_malware_c2(limit)` -- Active botnet C2 (Feodo) + recent malware URLs (URLhaus).

## estorides_core/pagination.py
Imported by: `estorides_core/orchestrator.py`, `tests/test_pagination.py`
- `PaginationConfig.from_dict` (method) `estorides_core/pagination.py:38` `def from_dict(raw)`
- `PaginationConfig.enabled` (method) `estorides_core/pagination.py:54` `def enabled(self)`
- `PaginationConfig.needs_page_size` (method) `estorides_core/pagination.py:58` `def needs_page_size(self)`
- `build_page_params` (function) `estorides_core/pagination.py:62` `def build_page_params(cfg, page_num)` -- Build URL params dict for a given page number.
- `extract_cursor` (function) `estorides_core/pagination.py:78` `def extract_cursor(data, cfg)` -- Extract the next-page cursor from a parsed response body.
- `count_results` (function) `estorides_core/pagination.py:99` `def count_results(data, cfg)` -- Count results in a parsed response page.

## estorides_core/parsers.py
Depends on: `estorides_core/aerospace.py`, `estorides_core/aviation.py`
Imported by: `estorides_core/declarative_parser.py`, `estorides_core/source_schema.py`, `estorides_web_sources.py`, `tests/properties/test_parsers_properties.py`, `tests/test_aerospace.py`, `tests/test_keyless_sources.py`, `tests/test_plate_osint.py`, `tests/test_socmint.py`
- `parse_dns_json` (function) `estorides_core/parsers.py:62` `def parse_dns_json(payload)` -- Google/Cloudflare DNS-over-HTTPS response.
- `parse_crtsh_json` (function) `estorides_core/parsers.py:78` `def parse_crtsh_json(payload)` -- CT log response.
- `parse_rdap` (function) `estorides_core/parsers.py:96` `def parse_rdap(payload)` -- RDAP (RFC 7483) domain object.
- `parse_ipapi` (function) `estorides_core/parsers.py:176` `def parse_ipapi(payload)` -- ip-api.com response.
- `parse_ipinfo` (function) `estorides_core/parsers.py:202` `def parse_ipinfo(payload)`
- `parse_ipapi_co` (function) `estorides_core/parsers.py:217` `def parse_ipapi_co(payload)`
- `parse_shodan_internetdb` (function) `estorides_core/parsers.py:227` `def parse_shodan_internetdb(payload)` -- internetdb.shodan.io — IP service summary.
- `parse_greynoise` (function) `estorides_core/parsers.py:241` `def parse_greynoise(payload)`
- `parse_ipwhois` (function) `estorides_core/parsers.py:256` `def parse_ipwhois(payload)`
- `parse_abuseipdb` (function) `estorides_core/parsers.py:274` `def parse_abuseipdb(payload)`
- `parse_vt_ip` (function) `estorides_core/parsers.py:304` `def parse_vt_ip(payload)` -- VirusTotal v3 — IP address object.
- `parse_vt_domain` (function) `estorides_core/parsers.py:325` `def parse_vt_domain(payload)` -- VirusTotal v3 — domain object.
- `parse_vt_file` (function) `estorides_core/parsers.py:352` `def parse_vt_file(payload)` -- VirusTotal v3 — file object.
- `parse_bgpview` (function) `estorides_core/parsers.py:376` `def parse_bgpview(payload)` -- BGPView IP/ASN response (keyless).
- `parse_cisa_kev` (function) `estorides_core/parsers.py:408` `def parse_cisa_kev(payload)` -- CISA KEV catalog (keyless).
- `parse_ripe_stat` (function) `estorides_core/parsers.py:427` `def parse_ripe_stat(payload)`
- `parse_nominatim` (function) `estorides_core/parsers.py:438` `def parse_nominatim(payload)`
- `parse_urlscan` (function) `estorides_core/parsers.py:456` `def parse_urlscan(payload)`
- `parse_wayback_cdx` (function) `estorides_core/parsers.py:478` `def parse_wayback_cdx(payload)` -- CDX returns a list where the first row is the header.
- `parse_wayback_avail` (function) `estorides_core/parsers.py:493` `def parse_wayback_avail(payload)`
- `parse_threatfox` (function) `estorides_core/parsers.py:503` `def parse_threatfox(payload)`
- `parse_urlhaus` (function) `estorides_core/parsers.py:512` `def parse_urlhaus(payload)`
- `parse_urlhaus_payloads` (function) `estorides_core/parsers.py:521` `def parse_urlhaus_payloads(payload)`
- `parse_malwarebazaar` (function) `estorides_core/parsers.py:530` `def parse_malwarebazaar(payload)`
- `parse_otx` (function) `estorides_core/parsers.py:539` `def parse_otx(payload)`
- `parse_hibp_breach` (function) `estorides_core/parsers.py:564` `def parse_hibp_breach(payload)`
- `parse_hibp_paste` (function) `estorides_core/parsers.py:582` `def parse_hibp_paste(payload)`
- `parse_phonebook` (function) `estorides_core/parsers.py:598` `def parse_phonebook(payload)`
- `parse_wikipedia` (function) `estorides_core/parsers.py:619` `def parse_wikipedia(payload)`
- `parse_wikidata` (function) `estorides_core/parsers.py:628` `def parse_wikidata(payload)`
- `parse_openalex` (function) `estorides_core/parsers.py:640` `def parse_openalex(payload)`
- `parse_crossref` (function) `estorides_core/parsers.py:665` `def parse_crossref(payload)`
- `parse_arxiv` (function) `estorides_core/parsers.py:685` `def parse_arxiv(payload)` -- arXiv returns Atom XML; we expect callers to have converted to a dict.
- `parse_nvd_cve` (function) `estorides_core/parsers.py:706` `def parse_nvd_cve(payload)`
- `parse_github_advisories` (function) `estorides_core/parsers.py:727` `def parse_github_advisories(payload)`
- `parse_blockchain_btc` (function) `estorides_core/parsers.py:752` `def parse_blockchain_btc(payload)`
- `parse_blockstream` (function) `estorides_core/parsers.py:769` `def parse_blockstream(payload)`
- `parse_ethplorer` (function) `estorides_core/parsers.py:785` `def parse_ethplorer(payload)`
- `parse_microlink` (function) `estorides_core/parsers.py:802` `def parse_microlink(payload)`
- `parse_github_user` (function) `estorides_core/parsers.py:822` `def parse_github_user(payload)`
- `parse_github_search` (function) `estorides_core/parsers.py:842` `def parse_github_search(payload)`
- `parse_reddit` (function) `estorides_core/parsers.py:857` `def parse_reddit(payload)`
- `parse_mastodon` (function) `estorides_core/parsers.py:887` `def parse_mastodon(payload)`
- `parse_keybase` (function) `estorides_core/parsers.py:903` `def parse_keybase(payload)`
- `parse_hackernews` (function) `estorides_core/parsers.py:932` `def parse_hackernews(payload)`
- `parse_reddit_search` (function) `estorides_core/parsers.py:944` `def parse_reddit_search(payload)`
- `parse_dev_to` (function) `estorides_core/parsers.py:958` `def parse_dev_to(payload)`
- `parse_text_lines` (function) `estorides_core/parsers.py:973` `def parse_text_lines(payload)` -- Generic: split raw_text by newlines, drop empties.
- `parse_raw_text` (function) `estorides_core/parsers.py:984` `def parse_raw_text(payload)`
- `parse_http_headers` (function) `estorides_core/parsers.py:992` `def parse_http_headers(payload)` -- hackertarget returns text; expect a one-line-per-header response.
- `parse_whois_text` (function) `estorides_core/parsers.py:1008` `def parse_whois_text(payload)`
- `parse_twitter_user` (function) `estorides_core/parsers.py:1026` `def parse_twitter_user(payload)` -- Twitter/X API v2 user by username.
- `parse_youtube_user` (function) `estorides_core/parsers.py:1062` `def parse_youtube_user(payload)` -- YouTube Data API v3 channel by handle.
- `parse_twitch_user` (function) `estorides_core/parsers.py:1099` `def parse_twitch_user(payload)` -- Twitch Helix API user by login.
- `parse_discord_discovery` (function) `estorides_core/parsers.py:1132` `def parse_discord_discovery(payload)` -- Discord server discovery via discords.com API.
- `parse_celestrak_tle` (function) `estorides_core/parsers.py:1169` `def parse_celestrak_tle(payload)` -- CelesTrak GP three-line TLE catalog (text or ``{"raw_text": ...}``).
- `parse_opensky_states` (function) `estorides_core/parsers.py:1177` `def parse_opensky_states(payload)` -- OpenSky Network state vectors -> common aircraft records.
- `parse_adsblol_aircraft` (function) `estorides_core/parsers.py:1185` `def parse_adsblol_aircraft(payload)` -- adsb.lol v2 aircraft snapshot -> common aircraft records.
- `parse_opensky_track` (function) `estorides_core/parsers.py:1193` `def parse_opensky_track(payload)` -- OpenSky Network aircraft track with waypoints.
- `parse_adsbdb` (function) `estorides_core/parsers.py:1200` `def parse_adsbdb(payload)` -- adsbdb aircraft or callsign flight route.
- `parse_launch_library` (function) `estorides_core/parsers.py:1207` `def parse_launch_library(payload)` -- Launch Library 2 launches with pad coordinates when present.
- `parse_hexdb_aircraft` (function) `estorides_core/parsers.py:1215` `def parse_hexdb_aircraft(payload)` -- hexdb.io aircraft record by ICAO address (registration, type, owner).
- `parse_hexdb_route` (function) `estorides_core/parsers.py:1223` `def parse_hexdb_route(payload)` -- hexdb.io flight route by callsign (origin and destination).
- `parse_vehicle` (function) `estorides_core/parsers.py:1230` `def parse_vehicle(payload)` -- Vehicle lookup response (Boostr ``data`` / PatentesChile flat JSON).
- `copy_scalars` (function) `estorides_core/parsers.py:1251` `def copy_scalars(node)`
- `get_parser` (function) `estorides_core/parsers.py:1380` `def get_parser(name)` -- Return the parser function for `name`, or a passthrough lambda.
- `register_parser` (function) `estorides_core/parsers.py:1394` `def register_parser(name, description)` -- Decorator: register `func` as a parser under `name`.
- `deco` (function) `estorides_core/parsers.py:1402` `def deco(func)`
- `list_parsers` (function) `estorides_core/parsers.py:1410` `def list_parsers()` -- Return (name, description) tuples for every registered parser.

## estorides_core/pdns_monitor.py
Imported by: `estorides_core/recon_pipeline.py`, `tests/test_pdns_monitor.py`
- `HistoricalSubdomain.to_dict` (method) `estorides_core/pdns_monitor.py:22` `def to_dict(self)`
- `IPRecord.to_dict` (method) `estorides_core/pdns_monitor.py:35` `def to_dict(self)`
- `CertRecord.to_dict` (method) `estorides_core/pdns_monitor.py:50` `def to_dict(self)`
- `PDNSResult.to_dict` (method) `estorides_core/pdns_monitor.py:62` `def to_dict(self)`
- `classify_subdomain_status` (function) `estorides_core/pdns_monitor.py:72` `def classify_subdomain_status(fqdn, resolved_ips)`
- `extract_sans_from_cert` (function) `estorides_core/pdns_monitor.py:76` `def extract_sans_from_cert(cert)`
- `analyse_pdns_data` (function) `estorides_core/pdns_monitor.py:80` `def analyse_pdns_data(subdomains, ip_history, new_certs)`

## estorides_core/people_intel.py
Imported by: `estorides_core/recon_pipeline.py`, `tests/test_people_intel.py`
- `BreachRecord.to_dict` (method) `estorides_core/people_intel.py:22` `def to_dict(self)`
- `Employee.to_dict` (method) `estorides_core/people_intel.py:40` `def to_dict(self)`
- `BreachContext.to_dict` (method) `estorides_core/people_intel.py:62` `def to_dict(self)`
- `PeopleIntelResult.to_dict` (method) `estorides_core/people_intel.py:75` `def to_dict(self)`
- `infer_email_pattern` (function) `estorides_core/people_intel.py:98` `def infer_email_pattern(emails)`
- `correlate_breaches` (function) `estorides_core/people_intel.py:153` `def correlate_breaches(employees)`
- `analyse_employees` (function) `estorides_core/people_intel.py:176` `def analyse_employees(employees, domain)`

## estorides_core/pivot_engine.py
Depends on: `estorides_core/config.py`, `estorides_core/contact_gate.py`, `estorides_core/tool_runner.py`
Imported by: `estorides_cli.py`, `estorides_cli_catalog.py`, `estorides_core/discoverer.py`, `estorides_web.py`, `tests/test_contact_gate.py`, `tests/test_plate_osint.py`, `tests/test_profiles.py`, `tests/test_structured_extraction.py`
- `EventSink.emit` (method) `estorides_core/pivot_engine.py:64` `def emit(self, event)` -- Publish one event.
- `ListEventSink.__init__` (method) `estorides_core/pivot_engine.py:72` `def __init__(self)`
- `ListEventSink.emit` (method) `estorides_core/pivot_engine.py:75` `def emit(self, event)`
- `BufferedEventSink.__init__` (method) `estorides_core/pivot_engine.py:89` `def __init__(self, capacity)`
- `BufferedEventSink.emit` (method) `estorides_core/pivot_engine.py:96` `def emit(self, event)`
- `EntityRunner.run` (method) `estorides_core/pivot_engine.py:122` `def run(self, query)`
- `PivotBudget.time_left` (method) `estorides_core/pivot_engine.py:161` `def time_left(self)` -- Seconds remaining before the global wall-clock deadline.
- `PivotBudget.exhausted` (method) `estorides_core/pivot_engine.py:165` `def exhausted(self)` -- Reason the run must stop, or None while budget remains.
- `PivotEngine.__init__` (method) `estorides_core/pivot_engine.py:204` `def __init__(self, runner, sink)` -- `max_contact` lowers what `grant` allows, never raises it.
- `PivotEngine.run` (method) `estorides_core/pivot_engine.py:280` `def run(self, seed_type, seed_value)` -- Execute the cross-search from `(seed_type, seed_value)`.

## estorides_core/plate.py
Imported by: `estorides_core/entity_extraction.py`, `estorides_core/entity_resolution.py`, `estorides_core/orchestrator.py`, `estorides_core/plate_web.py`, `estorides_core/validation.py`, `tests/properties/test_plate_osint_properties.py`, `tests/test_plate_osint.py`
- `parse_plate` (function) `estorides_core/plate.py:156` `def parse_plate(text)` -- Recognise a plate, explicit country prefix allowed, else auto-detect.
- `detect_plate` (function) `estorides_core/plate.py:197` `def detect_plate(text)` -- Alias kept explicit for callers that read like the detector.
- `normalize_plate` (function) `estorides_core/plate.py:202` `def normalize_plate(text)` -- Canonical compact plate, or empty string when it is not a plate.

## estorides_core/plate_web.py
Depends on: `estorides_core/plate.py`
Imported by: `estorides_core/orchestrator.py`, `tests/test_plate_osint.py`
- `publication_key` (function) `estorides_core/plate_web.py:41` `def publication_key(plate)` -- Official publication key for a Chilean plate (motorcycle padding).
- `publication_url` (function) `estorides_core/plate_web.py:53` `def publication_url(plate)`
- `parse_publication` (function) `estorides_core/plate_web.py:72` `def parse_publication(data, plate, key)` -- Filter one plate out of a ``/p/<prefix>.json`` payload.
- `fetch_publication` (function) `estorides_core/plate_web.py:94` `def fetch_publication(client, plate)` -- Fetch and filter the public publication JSON for a Chilean plate.

## estorides_core/profiles.py
Depends on: `estorides_core/config.py`, `estorides_core/source_loader.py`, `estorides_core/source_schema.py`, `estorides_core/user_catalog.py`
Imported by: `estorides_cli_catalog.py`, `estorides_web.py`, `tests/test_profiles.py`, `tests/test_user_guide.py`
- `Profile.accepts` (method) `estorides_core/profiles.py:58` `def accepts(self, query_type)`
- `load_profiles` (function) `estorides_core/profiles.py:100` `def load_profiles(registry, shipped, user)` -- Every usable profile; a broken file never hides the others.
- `choose` (function) `estorides_core/profiles.py:123` `def choose(name, query_type, registry)` -- The profile for this target, or ProfileUnusable with the reason.
- `engine_options` (function) `estorides_core/profiles.py:135` `def engine_options(profile)` -- Arguments for `PivotEngine` that carry out the profile.

## estorides_core/recon_fusion.py
Depends on: `estorides_core/config.py`, `estorides_core/ids.py`, `estorides_core/reliability_scoring.py`
Imported by: `estorides_core/orchestrator.py`, `tests/properties/test_recon_fusion_properties.py`, `tests/test_recon_fusion.py`, `tests/test_ui_professional.py`
- `RelevanceTier.ordered` (method) `estorides_core/recon_fusion.py:40` `def ordered(cls)` -- Return tiers in canonical display order.
- `GroupedEntity.to_dict` (method) `estorides_core/recon_fusion.py:64` `def to_dict(self)`
- `FusionResult.to_dict` (method) `estorides_core/recon_fusion.py:95` `def to_dict(self)`
- `ReconFusionEngine.__init__` (method) `estorides_core/recon_fusion.py:166` `def __init__(self, config)`
- `ReconFusionEngine.classify` (method) `estorides_core/recon_fusion.py:169` `def classify(self, query, query_type, observations, entities)` -- Classify raw observations and entities into relevance-tiered groups.

## estorides_core/recon_pipeline.py
Depends on: `estorides_core/cloud_asset_discovery.py`, `estorides_core/code_exposure.py`, `estorides_core/pdns_monitor.py`, `estorides_core/people_intel.py`, `estorides_core/supply_chain.py`, `estorides_core/tech_fingerprint.py`, `estorides_core/vuln_correlation.py`
- `run_passive_recon` (function) `estorides_core/recon_pipeline.py:21` `def run_passive_recon(query, headers, html, cookies, employees, code_findings, third_parties, pdns_subdomains...`

## estorides_core/relationship_inference.py
Imported by: `estorides_core/orchestrator.py`, `estorides_core/source_trial.py`, `tests/test_relationship_inference.py`
- `RelationshipInferer.__call__` (method) `estorides_core/relationship_inference.py:56` `def __call__(self, observation, query, kg)`
- `register_inferer` (function) `estorides_core/relationship_inference.py:68` `def register_inferer(source_name)` -- Decorator: register `func` as the inferer for `source_name`.
- `deco` (function) `estorides_core/relationship_inference.py:75` `def deco(func)`
- `record_links` (function) `estorides_core/relationship_inference.py:97` `def record_links(parsed)` -- What the named columns of a record say about its host: open ports, flaws and hardware address.
- `infer_relationship` (function) `estorides_core/relationship_inference.py:123` `def infer_relationship(observation, query, kg)` -- Dispatch an observation to its inferer (if any).

## estorides_core/reliability_scoring.py
Imported by: `estorides_core/change_detection.py`, `estorides_core/fusion_store.py`, `estorides_core/hypothesis_engine.py`, `estorides_core/recon_fusion.py`, `estorides_core/source_loader.py`, `tests/properties/test_reliability_scoring_properties.py`, `tests/test_change_detection.py`, `tests/test_declarative_parser.py`, `tests/test_hypothesis_engine.py`, `tests/test_reliability_scoring.py`
- `declare_source` (function) `estorides_core/reliability_scoring.py:203` `def declare_source(name, reliability, source_type)` -- Record the ratings a source YAML declares.
- `compute_confidence` (function) `estorides_core/reliability_scoring.py:282` `def compute_confidence(inp)` -- Compute the audit-trailed confidence score for one observation.
- `merge_confidence` (function) `estorides_core/reliability_scoring.py:320` `def merge_confidence(existing, new_observation)` -- Merge a new observation's confidence into an existing entity score.
- `reliability_from_name` (function) `estorides_core/reliability_scoring.py:370` `def reliability_from_name(source_name)` -- Look up the reliability for a source by name; never raises.
- `source_type_from_name` (function) `estorides_core/reliability_scoring.py:385` `def source_type_from_name(source_name)` -- Look up the source type hierarchy for a source by name; never raises.
- `reliability_weight` (function) `estorides_core/reliability_scoring.py:400` `def reliability_weight(source_name, overrides)` -- Numeric reliability weight for a source name; never raises.
- `reliability_weight_for_letter` (function) `estorides_core/reliability_scoring.py:422` `def reliability_weight_for_letter(letter)` -- Numeric weight for a reliability letter (A-F); never raises.

## estorides_core/scope.py
Imported by: `estorides_cli.py`, `estorides_core/contact_gate.py`, `static/js/estorides.js`, `tests/test_scope.py`
- `normalise_asset` (function) `estorides_core/scope.py:52` `def normalise_asset(raw)` -- Reduce a raw asset string to a comparable host or IP literal.
- `is_ip` (function) `estorides_core/scope.py:79` `def is_ip(asset)` -- True when `asset` parses as a bare IPv4 or IPv6 address.
- `ScopeRule.matches` (method) `estorides_core/scope.py:93` `def matches(self, asset)` -- True when `asset` (already normalised) is covered by this rule.
- `ScopeRule.describe` (method) `estorides_core/scope.py:97` `def describe(self)` -- Human-readable form of the rule, for reports and audit.
- `WildcardRule.matches` (method) `estorides_core/scope.py:107` `def matches(self, asset)`
- `WildcardRule.describe` (method) `estorides_core/scope.py:112` `def describe(self)`
- `ExactHostRule.matches` (method) `estorides_core/scope.py:122` `def matches(self, asset)`
- `ExactHostRule.describe` (method) `estorides_core/scope.py:125` `def describe(self)`
- `CidrRule.matches` (method) `estorides_core/scope.py:135` `def matches(self, asset)`
- `CidrRule.describe` (method) `estorides_core/scope.py:143` `def describe(self)`
- `RegexRule.matches` (method) `estorides_core/scope.py:153` `def matches(self, asset)`
- `RegexRule.describe` (method) `estorides_core/scope.py:156` `def describe(self)`
- `parse_rule` (function) `estorides_core/scope.py:211` `def parse_rule(line)` -- Parse one rule line into a ScopeRule, or None for blank/comment/invalid.
- `parse_rules` (function) `estorides_core/scope.py:223` `def parse_rules(lines)` -- Parse many rule lines, skipping blanks, comments and invalid entries.
- `ScopeMatcher.__init__` (method) `estorides_core/scope.py:242` `def __init__(self, in_scope, out_of_scope)`
- `ScopeMatcher.in_rules` (method) `estorides_core/scope.py:251` `def in_rules(self)`
- `ScopeMatcher.out_rules` (method) `estorides_core/scope.py:255` `def out_rules(self)`
- `ScopeMatcher.classify` (method) `estorides_core/scope.py:258` `def classify(self, raw_asset)` -- Return IN_SCOPE, OUT_OF_SCOPE or UNKNOWN for a single asset.
- `ScopeMatcher.partition` (method) `estorides_core/scope.py:269` `def partition(self, assets)` -- Bucket many assets, returning sorted, de-duplicated lists.
- `load_rules_file` (function) `estorides_core/scope.py:285` `def load_rules_file(path)` -- Build a matcher from a rules file, honouring the out-of-scope divider.
- `load_assets` (function) `estorides_core/scope.py:303` `def load_assets(path)` -- Read assets from a file: a discover surface JSON or a flat host list.
- `ScopeReport.hosts` (method) `estorides_core/scope.py:352` `def hosts(self)` -- In-scope hostnames (everything in-scope that is not an IP).
- `ScopeReport.ips` (method) `estorides_core/scope.py:357` `def ips(self)` -- In-scope bare IP addresses.
- `ScopeReport.to_dict` (method) `estorides_core/scope.py:361` `def to_dict(self)`
- `build_report` (function) `estorides_core/scope.py:371` `def build_report(matcher, assets)` -- Classify `assets` with `matcher` and return a :class:`ScopeReport`.
- `write_flat_lists` (function) `estorides_core/scope.py:381` `def write_flat_lists(report, out_dir)` -- Write newline-delimited flat lists for piping into active tooling.

## estorides_core/search_telemetry.py
Depends on: `estorides_core/config.py`
Imported by: `estorides_web.py`, `tests/properties/test_search_telemetry_properties.py`, `tests/test_csp_safe_styles.py`, `tests/test_search_telemetry.py`, `tests/test_ui_professional.py`
- `disallowed_brands_in` (function) `estorides_core/search_telemetry.py:75` `def disallowed_brands_in(text)` -- Return the third-party brand tokens found in ``text``.
- `emoji_in` (function) `estorides_core/search_telemetry.py:89` `def emoji_in(text)` -- Return the emoji glyphs found in ``text``, de-duplicated in order.
- `percent_encoded_emoji_in` (function) `estorides_core/search_telemetry.py:103` `def percent_encoded_emoji_in(text)` -- Return percent-encoded supplementary-plane emoji sequences in ``text``.
- `SearchTelemetry.__init__` (method) `estorides_core/search_telemetry.py:223` `def __init__(self, config)`
- `SearchTelemetry.shortcuts` (method) `estorides_core/search_telemetry.py:229` `def shortcuts(self)` -- Return the keyboard-shortcut catalog.
- `SearchTelemetry.tips` (method) `estorides_core/search_telemetry.py:233` `def tips(self)` -- Return the onboarding tips catalog.
- `SearchTelemetry.phases` (method) `estorides_core/search_telemetry.py:237` `def phases(self)` -- Return the search-phase vocabulary.
- `SearchTelemetry.phase` (method) `estorides_core/search_telemetry.py:241` `def phase(self, key)` -- Return the phase for ``key`` or raise :class:`UnknownPhaseError`.
- `SearchTelemetry.progress` (method) `estorides_core/search_telemetry.py:249` `def progress(self, completed, total, phase_key)` -- Compute a clamped, render-ready :class:`ProgressView`.
- `SearchTelemetry.context` (method) `estorides_core/search_telemetry.py:288` `def context(self)` -- Return the JSON-serialisable catalog for template/JS injection.

## estorides_core/socmint.py
Imported by: `estorides_web.py`, `tests/test_socmint.py`
- `ProfileMatch.to_dict` (method) `estorides_core/socmint.py:92` `def to_dict(self)`
- `SocialMediaProfile.to_dict` (method) `estorides_core/socmint.py:119` `def to_dict(self)`
- `SocialMediaInferer.__init__` (method) `estorides_core/socmint.py:214` `def __init__(self)`
- `SocialMediaInferer.resolve` (method) `estorides_core/socmint.py:218` `def resolve(self, username, platforms)` -- Build a SocialMediaProfile for a username across all platforms.
- `SocialMediaInferer.discover_from_text` (method) `estorides_core/socmint.py:311` `def discover_from_text(self, text)` -- Extract social media profiles from a text blob.
- `SocialMediaInferer.platform_list` (method) `estorides_core/socmint.py:344` `def platform_list(self)` -- Return the full platform registry as a serialisable list.

## estorides_core/source_health_monitoring.py
Imported by: `tests/properties/test_source_health_monitoring_properties.py`, `tests/test_source_health_monitoring.py`
- `SourceHealthResult.to_dict` (method) `estorides_core/source_health_monitoring.py:146` `def to_dict(self)`
- `HealthDashboard.to_dict` (method) `estorides_core/source_health_monitoring.py:184` `def to_dict(self)`
- `compute_health` (function) `estorides_core/source_health_monitoring.py:235` `def compute_health(inp, config)` -- Compute the health assessment for a single source.
- `build_dashboard` (function) `estorides_core/source_health_monitoring.py:295` `def build_dashboard(records, config)` -- Build a health dashboard from per-source health inputs.

## estorides_core/source_loader.py
Depends on: `estorides_core/config.py`, `estorides_core/reliability_scoring.py`, `estorides_core/source_schema.py`, `estorides_core/tool_catalog.py`, `estorides_core/user_catalog.py`
Imported by: `estorides_cli_catalog.py`, `estorides_cli_sources.py`, `estorides_core/orchestrator.py`, `estorides_core/profiles.py`, `estorides_core/source_trial.py`, `estorides_web_sources.py`, `tests/properties/test_source_trial_properties.py`, `tests/test_aerospace.py`, `tests/test_declarative_parser.py`, `tests/test_kali_pack.py`, `tests/test_monitoring.py`, `tests/test_opsec_contact.py`, `tests/test_plate_osint.py`, `tests/test_profiles.py`, `tests/test_relationship_inference.py`, `tests/test_security_remediation.py`, `tests/test_socmint.py`, `tests/test_source_loader.py`, `tests/test_source_schema.py`, `tests/test_source_trial.py`, `tests/test_system_app_sources.py`, `tests/test_tool_catalog.py`, `tests/test_user_catalog.py`, `tests/test_user_guide.py`
- `Source.__init__` (method) `estorides_core/source_loader.py:47` `def __init__(self, data)`
- `dump_yaml` (function) `estorides_core/source_loader.py:57` `def dump_yaml(source)` -- Serialise a normalised source the way a person would write it.
- `SourceRegistry.__init__` (method) `estorides_core/source_loader.py:151` `def __init__(self, sources_dir, user_dir)`
- `SourceRegistry.load` (method) `estorides_core/source_loader.py:162` `def load(self)` -- Read both layers, then swap them in: a run never sees half a catalog.
- `report` (function) `estorides_core/source_loader.py:180` `def report(path, name, loaded, issues)`
- `SourceRegistry.get` (method) `estorides_core/source_loader.py:214` `def get(self, name)`
- `SourceRegistry.all` (method) `estorides_core/source_loader.py:217` `def all(self)`
- `SourceRegistry.catalog` (method) `estorides_core/source_loader.py:220` `def catalog(self)` -- Every usable source, disabled ones included, sorted by name.
- `SourceRegistry.by_category` (method) `estorides_core/source_loader.py:225` `def by_category(self, category)`
- `SourceRegistry.categories` (method) `estorides_core/source_loader.py:228` `def categories(self)`
- `SourceRegistry.names` (method) `estorides_core/source_loader.py:231` `def names(self)`
- `SourceRegistry.filter` (method) `estorides_core/source_loader.py:234` `def filter(self)` -- Return sources matching the given predicates.
- `SourceRegistry.origin` (method) `estorides_core/source_loader.py:255` `def origin(self, name)` -- `shipped`, `user`, or `modified` (a user copy of a shipped one).
- `SourceRegistry.check` (method) `estorides_core/source_loader.py:264` `def check(self, data)` -- Everything a save would refuse about `data` itself.
- `SourceRegistry.save` (method) `estorides_core/source_loader.py:273` `def save(self, data)` -- Validate and store a source, then reload.
- `SourceRegistry.set_enabled` (method) `estorides_core/source_loader.py:293` `def set_enabled(self, name, enabled)` -- Turn a source on or off; a shipped one gets a user copy.
- `SourceRegistry.remove` (method) `estorides_core/source_loader.py:298` `def remove(self, name)` -- Delete a user source, or drop its changes when it is a shipped one.
- `SourceRegistry.summary` (method) `estorides_core/source_loader.py:309` `def summary(self)` -- Compact summary used by /api/status.

## estorides_core/source_schema.py
Depends on: `estorides_core/config.py`, `estorides_core/declarative_parser.py`, `estorides_core/parsers.py`, `estorides_core/tool_runner.py`
Imported by: `estorides_cli_sources.py`, `estorides_core/profiles.py`, `estorides_core/source_loader.py`, `estorides_core/user_catalog.py`, `estorides_web_sources.py`, `tests/properties/test_source_schema_properties.py`, `tests/properties/test_source_trial_properties.py`, `tests/properties/test_user_catalog_properties.py`, `tests/test_plate_osint.py`, `tests/test_source_schema.py`, `tests/test_source_trial.py`, `tests/test_tool_catalog.py`, `tests/test_user_catalog.py`
- `SourceIssue.to_dict` (method) `estorides_core/source_schema.py:87` `def to_dict(self)`
- `SourceInvalid.__init__` (method) `estorides_core/source_schema.py:101` `def __init__(self, issues)`
- `check` (function) `estorides_core/source_schema.py:122` `def check(value)`
- `check_name` (function) `estorides_core/source_schema.py:154` `def check_name(value)` -- Names double as file names, for sources and profiles.
- `check_selectors` (function) `estorides_core/source_schema.py:162` `def check_selectors(value)` -- Target types of an ``applies_to`` list.
- `explain` (function) `estorides_core/source_schema.py:416` `def explain(exc, model)` -- The issues of any other file kind validated with an `EntryModel`.
- `check_source` (function) `estorides_core/source_schema.py:422` `def check_source(raw)` -- Validate strictly.
- `repair_source` (function) `estorides_core/source_schema.py:443` `def repair_source(raw)` -- Like `check_source`, but known harmless mistakes get a safe value.
- `compact_source` (function) `estorides_core/source_schema.py:472` `def compact_source(source)` -- The YAML a person would write: no field that just repeats a default.
- `source_json_schema` (function) `estorides_core/source_schema.py:481` `def source_json_schema()` -- JSON Schema, for autocompletion in editors.

## estorides_core/source_trial.py
Depends on: `estorides_core/config.py`, `estorides_core/contact_gate.py`, `estorides_core/declarative_parser.py`, `estorides_core/entity_extraction.py`, `estorides_core/orchestrator.py`, `estorides_core/relationship_inference.py`, `estorides_core/source_loader.py`, `estorides_core/system_app_sources.py`, `estorides_core/tool_runner.py`
Imported by: `estorides_cli_sources.py`, `estorides_web_sources.py`, `tests/properties/test_source_trial_properties.py`, `tests/test_source_trial.py`
- `_Fetcher.fetch_one` (method) `estorides_core/source_trial.py:33` `def fetch_one(self, source, query, limits)`
- `Trial.to_dict` (method) `estorides_core/source_trial.py:51` `def to_dict(self)`
- `read_sample` (function) `estorides_core/source_trial.py:75` `def read_sample(source, text)` -- Read pasted output the way the source would.
- `try_source` (function) `estorides_core/source_trial.py:90` `def try_source(fetcher, source, query, grant)` -- Run the source against a target the person is allowed to contact.

## estorides_core/sqlite_store.py
Imported by: `estorides_core/cases.py`, `estorides_core/entity_store.py`, `estorides_core/fusion_store.py`, `estorides_core/monitoring.py`, `tests/test_sqlite_store.py`
- `SqliteStore.__init__` (method) `estorides_core/sqlite_store.py:50` `def __init__(self, path)`
- `SqliteStore.close` (method) `estorides_core/sqlite_store.py:82` `def close(self)`
- `DictMixin.to_dict` (method) `estorides_core/sqlite_store.py:112` `def to_dict(self)`

## estorides_core/ssrf_guard.py
Imported by: `estorides_core/alerter.py`, `estorides_core/async_client.py`, `estorides_core/feeds.py`, `estorides_core/intel_resolver.py`, `estorides_core/ontology.py`, `estorides_core/osiris_sources.py`, `tests/test_security_remediation.py`
- `check_url` (function) `estorides_core/ssrf_guard.py:194` `def check_url(url)` -- Validate a URL for outbound fetch.
- `assert_safe` (function) `estorides_core/ssrf_guard.py:262` `def assert_safe(url)` -- Raise SSRFError if `url` is not safe to fetch.

## estorides_core/supply_chain.py
Imported by: `estorides_core/recon_pipeline.py`, `tests/test_supply_chain.py`
- `ThirdParty.to_dict` (method) `estorides_core/supply_chain.py:61` `def to_dict(self)`
- `SharedInfra.to_dict` (method) `estorides_core/supply_chain.py:73` `def to_dict(self)`
- `Relationship.to_dict` (method) `estorides_core/supply_chain.py:84` `def to_dict(self)`
- `SupplyChainResult.to_dict` (method) `estorides_core/supply_chain.py:96` `def to_dict(self)`
- `detect_mx_provider` (function) `estorides_core/supply_chain.py:106` `def detect_mx_provider(mx_records)`
- `detect_ns_provider` (function) `estorides_core/supply_chain.py:114` `def detect_ns_provider(ns_records)`
- `detect_cdn` (function) `estorides_core/supply_chain.py:122` `def detect_cdn(cname)`
- `analyse_third_parties` (function) `estorides_core/supply_chain.py:129` `def analyse_third_parties(third_parties, subsidiaries)`
- `detect_shared_infrastructure` (function) `estorides_core/supply_chain.py:140` `def detect_shared_infrastructure(asn)`

## estorides_core/system_app_sources.py
Depends on: `estorides_core/config.py`, `estorides_core/declarative_parser.py`, `estorides_core/tool_catalog.py`, `estorides_core/tool_runner.py`
Imported by: `estorides_core/orchestrator.py`, `estorides_core/source_trial.py`, `tests/properties/test_system_app_sources_properties.py`, `tests/test_kali_pack.py`, `tests/test_source_trial.py`, `tests/test_system_app_sources.py`
- `SystemAppResult.to_dict` (method) `estorides_core/system_app_sources.py:82` `def to_dict(self)`
- `is_system_app` (function) `estorides_core/system_app_sources.py:87` `def is_system_app(source)` -- True when a source dict is a system_app (or has a binary tool).
- `tool_available` (function) `estorides_core/system_app_sources.py:97` `def tool_available(binary)` -- Resolve a binary on the filesystem (shutil.which).
- `render_args` (function) `estorides_core/system_app_sources.py:102` `def render_args(args, query, outdir)` -- Substitute ``{query}``/``{outdir}`` placeholders in an args template.
- `repl` (function) `estorides_core/system_app_sources.py:120` `def repl(m)`
- `parse_tool_output` (function) `estorides_core/system_app_sources.py:151` `def parse_tool_output(source_name, parser, data)` -- Parse tool output with the declared parser; never raises.
- `execute` (function) `estorides_core/system_app_sources.py:181` `def execute(source, query)` -- Execute one system_app source through the tool_runner sandbox.
- `fail` (function) `estorides_core/system_app_sources.py:203` `def fail(code, message)`
- `call` (function) `estorides_core/system_app_sources.py:252` `def call(arguments, seconds)`

## estorides_core/tech_fingerprint.py
Imported by: `estorides_core/recon_pipeline.py`, `tests/test_tech_fingerprint.py`
- `Tech.to_dict` (method) `estorides_core/tech_fingerprint.py:97` `def to_dict(self)`
- `TechFingerprintResult.to_dict` (method) `estorides_core/tech_fingerprint.py:107` `def to_dict(self)`
- `fingerprint` (function) `estorides_core/tech_fingerprint.py:115` `def fingerprint(headers, html, cookies, status)`

## estorides_core/tool_catalog.py
Depends on: `estorides_core/config.py`
Imported by: `estorides_cli_catalog.py`, `estorides_cli_sources.py`, `estorides_core/source_loader.py`, `estorides_core/system_app_sources.py`, `estorides_core/tool_doctor.py`, `estorides_core/tool_install.py`, `estorides_core/tool_runner.py`, `estorides_core/tool_trust.py`, `estorides_web_tools.py`, `tests/properties/test_tool_catalog_properties.py`, `tests/test_kali_pack.py`, `tests/test_system_app_sources.py`, `tests/test_tool_catalog.py`
- `all_args` (function) `estorides_core/tool_catalog.py:64` `def all_args(tool)` -- Every argument a source may pass to its program, in any call.
- `is_general_purpose` (function) `estorides_core/tool_catalog.py:69` `def is_general_purpose(name)` -- True for shells, interpreters, elevators and file tools, any version.
- `ToolSpec.contact_floor` (method) `estorides_core/tool_catalog.py:125` `def contact_floor(self, args)` -- The least exposing class that tells the truth for these arguments.
- `ToolSpec.refused_arg` (method) `estorides_core/tool_catalog.py:131` `def refused_arg(self, args)` -- Why this argument template is refused, or None when it is fine.
- `read_tools` (function) `estorides_core/tool_catalog.py:144` `def read_tools(folder)` -- Every valid tool file of a folder, by binary.
- `tools` (function) `estorides_core/tool_catalog.py:178` `def tools()` -- Every allowed program by binary name; files are re-read when they change.
- `find_tool` (function) `estorides_core/tool_catalog.py:184` `def find_tool(binary)` -- The limits of a program, or None when it is not allowed.
- `below_floor` (function) `estorides_core/tool_catalog.py:189` `def below_floor(contact, floor)` -- True when a source claims to be less exposing than its tool is.

## estorides_core/tool_doctor.py
Depends on: `estorides_core/tool_catalog.py`, `estorides_core/tool_install.py`, `estorides_core/tool_runner.py`
Imported by: `estorides_cli_catalog.py`, `estorides_web_tools.py`, `tests/test_kali_pack.py`
- `tool_help` (function) `estorides_core/tool_doctor.py:68` `def tool_help(binary)` -- The program's own help; some answer to `--help`, some only to `-h`.
- `doctor` (function) `estorides_core/tool_doctor.py:100` `def doctor(sources)` -- Report on every program of the catalog or used by a source.

## estorides_core/tool_install.py
Depends on: `estorides_core/config.py`, `estorides_core/tool_catalog.py`, `estorides_core/tool_runner.py`
Imported by: `estorides_cli_catalog.py`, `estorides_core/tool_doctor.py`, `estorides_web_tools.py`, `tests/test_central_config.py`, `tests/test_kali_pack.py`, `tests/test_tool_install.py`
- `InstallRecipe.has_apt` (method) `estorides_core/tool_install.py:108` `def has_apt(self)`
- `InstallRecipe.has_pipx` (method) `estorides_core/tool_install.py:111` `def has_pipx(self)`
- `InstallRecipe.has_git` (method) `estorides_core/tool_install.py:114` `def has_git(self)`
- `InstallResult.to_dict` (method) `estorides_core/tool_install.py:129` `def to_dict(self)`
- `is_valid_recipe_name` (function) `estorides_core/tool_install.py:187` `def is_valid_recipe_name(name)` -- True when ``name`` is a safe recipe/tool identifier (no separators).
- `is_valid_binary` (function) `estorides_core/tool_install.py:192` `def is_valid_binary(name)` -- True when ``name`` is a plausible bare binary name (no path).
- `load_recipe` (function) `estorides_core/tool_install.py:241` `def load_recipe(name)` -- Load a tool recipe from ``tool_recipes/<name>.yaml`` (or ``None``).
- `recipe_available` (function) `estorides_core/tool_install.py:291` `def recipe_available(name)` -- True when a recipe exists for ``name`` (the UI gates the button on this).
- `tool_available` (function) `estorides_core/tool_install.py:296` `def tool_available(binary)` -- True when the binary resolves on PATH (mirrors system_app_sources).
- `list_recipes` (function) `estorides_core/tool_install.py:307` `def list_recipes()` -- Names of all tool recipe files, the operator's included (sorted).
- `install_tool` (function) `estorides_core/tool_install.py:378` `def install_tool(tool_name)` -- Install a missing tool from its recipe (if any).
- `main` (function) `estorides_core/tool_install.py:482` `def main(argv)` -- Minimal CLI: ``python -m estorides_core.tool_install <tool> [--force]``.

## estorides_core/tool_runner.py
Depends on: `estorides_core/config.py`, `estorides_core/entity_extraction.py`, `estorides_core/tool_catalog.py`
Imported by: `estorides_cli.py`, `estorides_core/lan_runner.py`, `estorides_core/orchestrator.py`, `estorides_core/pivot_engine.py`, `estorides_core/source_schema.py`, `estorides_core/source_trial.py`, `estorides_core/system_app_sources.py`, `estorides_core/tool_doctor.py`, `estorides_core/tool_install.py`, `tests/properties/test_system_app_sources_properties.py`, `tests/properties/test_tool_runner_properties.py`, `tests/test_kali_pack.py`, `tests/test_lan_runner.py`, `tests/test_profiles.py`, `tests/test_source_trial.py`, `tests/test_system_app_sources.py`, `tests/test_tool_runner.py`
- `ToolResult.to_dict` (method) `estorides_core/tool_runner.py:77` `def to_dict(self)`
- `ToolErrorResult.to_dict` (method) `estorides_core/tool_runner.py:89` `def to_dict(self)`
- `run_tool` (function) `estorides_core/tool_runner.py:288` `def run_tool(tool_name, args, target, timeout, max_output_bytes, cwd, should_stop)` -- Run an allowlisted tool.
- `fail` (function) `estorides_core/tool_runner.py:300` `def fail(code, message)`

## estorides_core/tool_trust.py
Depends on: `estorides_core/config.py`, `estorides_core/tool_catalog.py`, `estorides_core/user_catalog.py`
Imported by: `estorides_cli_catalog.py`, `tests/test_tool_catalog.py`
- `trust` (function) `estorides_core/tool_trust.py:40` `def trust(binary)` -- Allow sources to run `binary`.

## estorides_core/transforms.py
Depends on: `estorides_core/config.py`, `estorides_core/intel_resolver.py`
Imported by: `estorides_web.py`, `tests/test_transforms.py`
- `Transform.summary` (method) `estorides_core/transforms.py:85` `def summary(self)`
- `run` (function) `estorides_core/transforms.py:124` `def run(ent_type, value)`
- `TransformRegistry.__init__` (method) `estorides_core/transforms.py:230` `def __init__(self)`
- `TransformRegistry.register` (method) `estorides_core/transforms.py:233` `def register(self, t)`
- `TransformRegistry.for_type` (method) `estorides_core/transforms.py:236` `def for_type(self, ent_type)`
- `TransformRegistry.run` (method) `estorides_core/transforms.py:248` `def run(self, transform_id, ent_type, value)`
- `TransformRegistry.load_yaml_dir` (method) `estorides_core/transforms.py:282` `def load_yaml_dir(self, directory)` -- Register every transform declared in ``*.yaml`` under `directory`.
- `run` (function) `estorides_core/transforms.py:337` `def run(ent_type, value)`
- `sub` (function) `estorides_core/transforms.py:340` `def sub(s, depth)`
- `iter_sse_events` (function) `estorides_core/transforms.py:408` `def iter_sse_events(transform_id, ent_type, value, runner)` -- Yield ``(kind, payload)`` tuples for the SSE stream endpoint.

## estorides_core/transliteration.py
Imported by: `estorides_core/entity_resolution.py`, `tests/test_entity_resolution.py`
- `to_latin` (function) `estorides_core/transliteration.py:86` `def to_latin(text)` -- Return a lowercased, diacritic-free Latin transliteration.
- `consonant_skeleton` (function) `estorides_core/transliteration.py:111` `def consonant_skeleton(text)` -- Return the Latin transliteration with vowels and spaces removed.
- `is_non_latin` (function) `estorides_core/transliteration.py:138` `def is_non_latin(text)` -- True if any character is outside the Basic Latin / Latin-1 range.

## estorides_core/user_catalog.py
Depends on: `estorides_core/source_schema.py`
Imported by: `estorides_cli_sources.py`, `estorides_core/profiles.py`, `estorides_core/source_loader.py`, `estorides_core/tool_trust.py`, `estorides_web_sources.py`, `tests/properties/test_user_catalog_properties.py`, `tests/test_user_catalog.py`
- `yaml_paths` (function) `estorides_core/user_catalog.py:30` `def yaml_paths(folder)` -- Every YAML below `folder`, in a stable order.
- `parse_yaml_documents` (function) `estorides_core/user_catalog.py:35` `def parse_yaml_documents(text)` -- Every document, with lists flattened; SourceInvalid when it is not YAML.
- `read_yaml_documents` (function) `estorides_core/user_catalog.py:50` `def read_yaml_documents(path)` -- `parse_yaml_documents` over a file.
- `YamlFolder.__init__` (method) `estorides_core/user_catalog.py:77` `def __init__(self, path)`
- `YamlFolder.put` (method) `estorides_core/user_catalog.py:80` `def put(self, name, data)` -- Write `data` as ``<name>.yaml``, wherever the entry was before.
- `YamlFolder.remove` (method) `estorides_core/user_catalog.py:92` `def remove(self, name)` -- Remove the entry; other entries of the same file survive.

## estorides_core/validation.py
Depends on: `estorides_core/entity_extraction.py`, `estorides_core/plate.py`
Imported by: `estorides_cli.py`, `estorides_cli_sources.py`, `estorides_web.py`, `estorides_web_sources.py`, `tests/test_kali_pack.py`, `tests/test_plate_osint.py`, `tests/test_tool_runner.py`
- `QueryValidationError.__init__` (method) `estorides_core/validation.py:57` `def __init__(self, reason, message)`
- `validate_query` (function) `estorides_core/validation.py:85` `def validate_query(raw)` -- Validate and normalise a user query string.

## estorides_core/vuln_correlation.py
Imported by: `estorides_core/recon_pipeline.py`, `tests/test_vuln_correlation.py`
- `DefaultCred.to_dict` (method) `estorides_core/vuln_correlation.py:19` `def to_dict(self)`
- `VulnEntry.to_dict` (method) `estorides_core/vuln_correlation.py:38` `def to_dict(self)`
- `VulnCorrelationResult.to_dict` (method) `estorides_core/vuln_correlation.py:52` `def to_dict(self)`
- `lookup_cve_for_tech` (function) `estorides_core/vuln_correlation.py:169` `def lookup_cve_for_tech(tech_name, version)`
- `correlate_technologies` (function) `estorides_core/vuln_correlation.py:202` `def correlate_technologies(technologies)`
- `compute_attack_readiness` (function) `estorides_core/vuln_correlation.py:228` `def compute_attack_readiness(vulnerabilities)`


Next: [API_p3.md](API_p3.md)
