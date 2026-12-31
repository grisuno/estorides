# estorides_core: config

*Community 0 | 32 files | cohesion 0.35*

## Definition

This community groups 32 file(s) rooted at `estorides_core` with dominant language py (cohesion 0.35). Central symbols: `AlertDispatcher`, `AnthropicBackend`, `AsyncClient`, `BufferedEventSink`, `CacheConfig`, `CircuitBreaker`, `DiscoverJob`, `EntityResolver`. Core file: `tests/test_security_remediation.py` (73 symbols). Documented purpose: estorides_core.alerter.

## Files

### `estorides_core` (17 files)

| File | Language | Layer | Symbols | Doc |
|------|----------|-------|---------|-----|
| `estorides_core/alerter.py` | py | utility | 15 | yes |
| `estorides_core/async_client.py` | py | infrastructure | 21 | yes |
| `estorides_core/config.py` | py | infrastructure | 29 | yes |
| `estorides_core/discoverer.py` | py | utility | 21 | yes |
| `estorides_core/event_bus.py` | py | infrastructure | 9 | yes |
| `estorides_core/graph_kuzu.py` | py | utility | 11 | yes |
| `estorides_core/intel_resolver.py` | py | utility | 26 | yes |
| `estorides_core/lan_bundle.py` | py | utility | 8 | yes |

### `tests` (11 files)

| File | Language | Layer | Symbols | Doc |
|------|----------|-------|---------|-----|
| `tests/test_async_client.py` | py | testing | 15 | yes |
| `tests/test_config_env.py` | py | testing | 13 | yes |
| `tests/test_contact_gate.py` | py | testing | 34 | yes |
| `tests/test_event_bus.py` | py | testing | 6 | yes |
| `tests/test_monitoring.py` | py | testing | 35 | yes |
| `tests/test_observation_models.py` | py | testing | 28 | yes |
| `tests/test_opsec_contact.py` | py | testing | 14 | yes |
| `tests/test_pagination.py` | py | testing | 38 | yes |

### `estorides_llm` (3 files)

| File | Language | Layer | Symbols | Doc |
|------|----------|-------|---------|-----|
| `estorides_llm/__init__.py` | py | utility | 0 | yes |
| `estorides_llm/intelligence_prompts.py` | py | utility | 1 | yes |
| `estorides_llm/manager.py` | py | utility | 22 | yes |

### `tests/properties` (1 files)

| File | Language | Layer | Symbols | Doc |
|------|----------|-------|---------|-----|
| `tests/properties/test_observation_models_properties.py` | py | testing | 7 | yes |

*... and 12 more files in this community.*


## Key Symbols

- `_check_cooldown` (function, `estorides_core/alerter.py:42`) `def _check_cooldown(channel)`
- `_NoRedirectHandler` (class, `estorides_core/alerter.py:53`) `class _NoRedirectHandler(HTTPRedirectHandler)` - Refuse every HTTP redirect.
- `redirect_request` (method, `estorides_core/alerter.py:64`) `def redirect_request(self, req, fp, code, msg, headers, newurl)`
- `_http_post` (function, `estorides_core/alerter.py:77`) `def _http_post(url, payload)` - POST JSON payload to URL, return True on success.
- `_send_slack` (function, `estorides_core/alerter.py:111`) `def _send_slack(webhook_url, title, body, severity)` - Send a Slack message via Incoming Webhook.
- `_send_discord` (function, `estorides_core/alerter.py:126`) `def _send_discord(webhook_url, title, body, severity)` - Send a Discord embed via Webhook.
- `_send_telegram` (function, `estorides_core/alerter.py:141`) `def _send_telegram(bot_token, chat_id, title, body, severity)` - Send a Telegram message via Bot API.
- `_send_email` (function, `estorides_core/alerter.py:156`) `def _send_email(smtp_host, smtp_port, smtp_user, smtp_pass, from_addr, to_addr,` - Send an email alert via SMTP.
- `_send_webhook` (function, `estorides_core/alerter.py:177`) `def _send_webhook(webhook_url, title, body, severity)` - Send a generic webhook POST.
- `AlertDispatcher` (class, `estorides_core/alerter.py:194`) `class AlertDispatcher` - Central alert dispatcher: routes alerts to configured channels.
- `send` (method, `estorides_core/alerter.py:201`) `def send(self, channel, title, body, severity)` - Send an alert to a single channel. Returns True on success.
- `send_watch_alert` (method, `estorides_core/alerter.py:260`) `def send_watch_alert(self, watch, entity_count, obs_count, new_entities)` - Send alerts for a completed watch run to all configured channels.
- `test` (method, `estorides_core/alerter.py:280`) `def test(self, channel)` - Send a test alert to verify channel configuration.
- `available_channels` (method, `estorides_core/alerter.py:290`) `def available_channels(self)` - Return list of configured channels with their status.
- `_fmt_time` (function, `estorides_core/alerter.py:314`) `def _fmt_time(ts)`
- `_is_socks` (function, `estorides_core/async_client.py:49`) `def _is_socks(proxy)` - True when the proxy URL is a SOCKS proxy (e.g. Tor).
- `_redact_proxy` (function, `estorides_core/async_client.py:54`) `def _redact_proxy(proxy)` - Strip any `user:pass@` credentials from a proxy URL before logging.
- `CircuitBreaker` (class, `estorides_core/async_client.py:64`) `class CircuitBreaker` - Per-host circuit breaker.
- `allow` (method, `estorides_core/async_client.py:69`) `def allow(self, host)`
- `record_success` (method, `estorides_core/async_client.py:75`) `def record_success(self, host)`
- `record_failure` (method, `estorides_core/async_client.py:79`) `def record_failure(self, host)`
- `ResponseCache` (class, `estorides_core/async_client.py:86`) `class ResponseCache` - SQLite-backed response cache. Key = (url + method + body hash).
- `__init__` (method, `estorides_core/async_client.py:95`) `def __init__(self, path)`
- `_conn` (method, `estorides_core/async_client.py:109`) `def _conn(self)` - Short-lived connection that is always closed.
- `_init_db` (method, `estorides_core/async_client.py:123`) `def _init_db(self)`
- `_key` (method, `estorides_core/async_client.py:136`) `def _key(method, url, body)`
- `get` (method, `estorides_core/async_client.py:145`) `def get(self, method, url, body)`
- `set` (method, `estorides_core/async_client.py:161`) `def set(self, method, url, body, value)`
- `AsyncClient` (class, `estorides_core/async_client.py:172`) `class AsyncClient` - Async HTTP client with retries, backoff, circuit breaker, cache.
- `__init__` (method, `estorides_core/async_client.py:175`) `def __init__(self)`

## Internal vs External Edges

- Internal resolved imports (EXTRACTED): 76
- Cross-boundary resolved imports (EXTRACTED): 119

## Connections

- [EXTRACTED] depends_on community 3 <-> 0 (strength 0.9): Extracted import edge crosses communities: estorides_cli.py imports estorides_core/config.py.
- [EXTRACTED] depends_on community 6 <-> 0 (strength 0.9): Extracted import edge crosses communities: estorides_cli_catalog.py imports estorides_core/config.py.
- [EXTRACTED] depends_on community 2 <-> 0 (strength 0.9): Extracted import edge crosses communities: estorides_cli_sources.py imports estorides_core/config.py.
- [EXTRACTED] depends_on community 4 <-> 0 (strength 0.9): Extracted import edge crosses communities: estorides_core/__init__.py imports estorides_core/config.py.
- [EXTRACTED] depends_on community 1 <-> 0 (strength 0.9): Extracted import edge crosses communities: estorides_core/audit.py imports estorides_core/config.py.
- [EXTRACTED] depends_on community 8 <-> 0 (strength 0.9): Extracted import edge crosses communities: estorides_core/entity_extraction.py imports estorides_core/config.py.
- [EXTRACTED] depends_on community 9 <-> 0 (strength 0.9): Extracted import edge crosses communities: estorides_core/feeds.py imports estorides_core/config.py.
- [EXTRACTED] depends_on community 5 <-> 0 (strength 0.9): Extracted import edge crosses communities: estorides_core/fusion_store.py imports estorides_core/config.py.

## Risks

- [taint medium] `estorides_core/alerter.py` -> `estorides_core/alerter.py` via `urllib.request` (0 hops)
- [taint medium] `estorides_core/alerter.py` -> `estorides_core/ssrf_guard.py` via `urllib.request` (1 hops)
- [taint medium] `estorides_core/alerter.py` -> `estorides_core/alerter.py` via `urllib.request` (0 hops)
- [taint medium] `estorides_core/alerter.py` -> `estorides_core/ssrf_guard.py` via `urllib.request` (1 hops)
- [taint medium] `estorides_core/async_client.py` -> `estorides_core/async_client.py` via `requests` (0 hops)
- [taint medium] `estorides_core/async_client.py` -> `estorides_core/config.py` via `requests` (1 hops)
- [taint medium] `estorides_core/async_client.py` -> `estorides_core/ssrf_guard.py` via `requests` (1 hops)
- [taint medium] `estorides_core/feeds.py` -> `estorides_core/ssrf_guard.py` via `requests` (1 hops)
- [taint medium] `estorides_core/feeds.py` -> `estorides_core/config.py` via `requests` (1 hops)
- [taint medium] `estorides_core/feeds.py` -> `estorides_core/ssrf_guard.py` via `requests` (1 hops)
- [taint medium] `estorides_core/feeds.py` -> `estorides_core/config.py` via `requests` (1 hops)
- [layer strict] `tests/test_contact_gate.py` (testing) -> `estorides_web.py` (presentation)
- [layer strict] `tests/test_contact_gate.py` (testing) -> `estorides_web.py` (presentation)
- [layer strict] `tests/test_contact_gate.py` (testing) -> `estorides_web.py` (presentation)
- [layer strict] `tests/test_security_remediation.py` (testing) -> `estorides_core/web_security.py` (presentation)

## Open Questions

- Why do 1 file(s) lack file-level docs (e.g. `tests/test_security_remediation.py`)? What purpose do they serve?
- Is the dangerous import `urllib.request` in `estorides_core/alerter.py` still required, or can it be isolated?
- What would break if the most connected file in estorides_core: config changed?
- Should estorides_core: config be split, given cohesion 0.35?

## Sources

- `estorides_core/alerter.py`
- `estorides_core/async_client.py`
- `estorides_core/config.py`
- `estorides_core/discoverer.py`
- `estorides_core/event_bus.py`
- `estorides_core/graph_kuzu.py`
- `estorides_core/intel_resolver.py`
- `estorides_core/lan_bundle.py`
- `estorides_core/mitre_attack.py`
- `estorides_core/observation_models.py`
- `estorides_core/ontology.py`
- `estorides_core/orchestrator.py`
- `estorides_core/osiris_sources.py`
- `estorides_core/pagination.py`
- `estorides_core/pivot_engine.py`
- `estorides_core/ssrf_guard.py`
- `estorides_core/transforms.py`
- `estorides_llm/__init__.py`
- `estorides_llm/intelligence_prompts.py`
- `estorides_llm/manager.py`
- *... and 12 more*
