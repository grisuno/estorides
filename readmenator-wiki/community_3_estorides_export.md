# estorides_export

*Community 3 | 22 files | cohesion 0.44*

## Definition

This community groups 22 file(s) rooted at `tests` with dominant language py (cohesion 0.44). Central symbols: `CLUSTER_PALETTE`, `CaseStore`, `CidrRule`, `DictMixin`, `ExactHostRule`, `KnowledgeGraph`, `NoPath`, `RegexRule`. Core file: `static/js/estorides.js` (193 symbols). Documented purpose: estorides CLI.  Usage: estorides "example.com" estorides "8.8.8.8" --include-paid estorides "user@example.com" --only-sources shodan_internetdb,ipapi_free estor.

## Files

### `tests` (8 files)

| File | Language | Layer | Symbols | Doc |
|------|----------|-------|---------|-----|
| `tests/test_case_crypto.py` | py | testing | 5 | yes |
| `tests/test_cli_watch.py` | py | testing | 16 | yes |
| `tests/test_encrypted_export.py` | py | testing | 9 | yes |
| `tests/test_hardening.py` | py | testing | 17 | yes |
| `tests/test_obs_fts.py` | py | testing | 3 | yes |
| `tests/test_recon_report.py` | py | testing | 19 | yes |

### `estorides_core` (6 files)

| File | Language | Layer | Symbols | Doc |
|------|----------|-------|---------|-----|
| `estorides_core/case_crypto.py` | py | utility | 4 | yes |
| `estorides_core/cases.py` | py | utility | 21 | yes |
| `estorides_core/knowledge_graph.py` | py | utility | 19 | yes |
| `estorides_core/monitoring.py` | py | utility | 28 | yes |
| `estorides_core/scope.py` | py | utility | 39 | yes |
| `estorides_core/sqlite_store.py` | py | data_access | 8 | yes |

### `estorides_export` (6 files)

| File | Language | Layer | Symbols | Doc |
|------|----------|-------|---------|-----|
| `estorides_export/__init__.py` | py | utility | 0 | yes |
| `estorides_export/encryption.py` | py | utility | 4 | yes |
| `estorides_export/misp.py` | py | utility | 3 | yes |
| `estorides_export/recon_report.py` | py | utility | 11 | no |
| `estorides_export/report.py` | py | utility | 6 | yes |
| `estorides_export/stix.py` | py | utility | 4 | yes |

### `.` (1 files)

| File | Language | Layer | Symbols | Doc |
|------|----------|-------|---------|-----|
| `estorides_cli.py` | py | utility | 36 | yes |

### `static/js` (1 files)

| File | Language | Layer | Symbols | Doc |
|------|----------|-------|---------|-----|
| `static/js/estorides.js` | js | utility | 193 | yes |

*... and 2 more files in this community.*


## Key Symbols

- `_setup_logging` (function, `estorides_cli.py:48`) `def _setup_logging(verbose, command)`
- `_collect_selectors` (function, `estorides_cli.py:55`) `def _collect_selectors(events, types)` - Group discovered entity values by type for the requested type set.
- `_resolve_proxy` (function, `estorides_cli.py:71`) `def _resolve_proxy(args)` - Resolve the egress proxy from the OPSEC flags.
- `_add_opsec_flags` (function, `estorides_cli.py:84`) `def _add_opsec_flags(parser)` - Attach the shared operator-OPSEC flags to a subcommand parser.
- `cmd_discover` (function, `estorides_cli.py:102`) `def cmd_discover(args)` - v1.2 — fanout the surface from a seed.
- `_PivotPrintSink` (class, `estorides_cli.py:217`) `class _PivotPrintSink` - Collects PivotEvents for JSON output and streams a terse line each.
- `__init__` (method, `estorides_cli.py:220`) `def __init__(self)`
- `emit` (method, `estorides_cli.py:223`) `def emit(self, event)`
- `cmd_pivot` (function, `estorides_cli.py:234`) `def cmd_pivot(args)` - Autonomous recursive OSINT loop (plate -> person -> phone/email/web).
- `ev_pivoted` (function, `estorides_cli.py:295`) `def ev_pivoted(events, entity)` - True when `entity` was also expanded as a pivot lead.
- `cmd_run` (function, `estorides_cli.py:306`) `def cmd_run(args)`
- `_on_done` (function, `estorides_cli.py:326`) `def _on_done(source_name, ok, status, elapsed_ms)`
- `cmd_scope` (function, `estorides_cli.py:388`) `def cmd_scope(args)` - Classify discovered assets against a program's scope rules.
- `cmd_graph_export` (function, `estorides_cli.py:434`) `def cmd_graph_export(args)`
- `cmd_export_stix` (function, `estorides_cli.py:462`) `def cmd_export_stix(args)`
- `cmd_export_misp` (function, `estorides_cli.py:471`) `def cmd_export_misp(args)`
- `cmd_report` (function, `estorides_cli.py:480`) `def cmd_report(args)` - Render a Markdown report for a case.
- `cmd_diff` (function, `estorides_cli.py:521`) `def cmd_diff(args)` - Diff two cases. CLI twin of /api/cases/diff.
- `cmd_status` (function, `estorides_cli.py:549`) `def cmd_status(_)`
- `cmd_fusion` (function, `estorides_cli.py:556`) `def cmd_fusion(args)` - Query the cross-run fusion datastore.
- `cmd_watch_add` (function, `estorides_cli.py:599`) `def cmd_watch_add(args)` - Add a new recurring watch target.
- `_watch_runner_factory` (function, `estorides_cli.py:641`) `def _watch_runner_factory(proxy, passive_only)` - Create an async watch runner wired to the Orchestrator.
- `_run` (function, `estorides_cli.py:649`) `def _run(watch)`
- `cmd_watch_list` (function, `estorides_cli.py:663`) `def cmd_watch_list(args)` - List all watch targets.
- `cmd_watch_remove` (function, `estorides_cli.py:683`) `def cmd_watch_remove(args)` - Delete a watch target.
- `cmd_watch_enable` (function, `estorides_cli.py:695`) `def cmd_watch_enable(args)`
- `cmd_watch_disable` (function, `estorides_cli.py:708`) `def cmd_watch_disable(args)`
- `cmd_watch_history` (function, `estorides_cli.py:720`) `def cmd_watch_history(args)`
- `cmd_alerts_test` (function, `estorides_cli.py:741`) `def cmd_alerts_test(args)`
- `cmd_alerts_channels` (function, `estorides_cli.py:753`) `def cmd_alerts_channels(args)`

## Internal vs External Edges

- Internal resolved imports (EXTRACTED): 53
- Cross-boundary resolved imports (EXTRACTED): 49

## Connections

- [EXTRACTED] depends_on community 3 <-> 6 (strength 0.9): Extracted import edge crosses communities: estorides_cli.py imports estorides_cli_catalog.py.
- [EXTRACTED] depends_on community 3 <-> 2 (strength 0.9): Extracted import edge crosses communities: estorides_cli.py imports estorides_cli_sources.py.
- [EXTRACTED] depends_on community 3 <-> 0 (strength 0.9): Extracted import edge crosses communities: estorides_cli.py imports estorides_core/config.py.
- [EXTRACTED] depends_on community 3 <-> 8 (strength 0.9): Extracted import edge crosses communities: estorides_cli.py imports estorides_core/validation.py.
- [EXTRACTED] depends_on community 3 <-> 5 (strength 0.9): Extracted import edge crosses communities: estorides_cli.py imports estorides_core/fusion_store.py.
- [EXTRACTED] depends_on community 3 <-> 1 (strength 0.9): Extracted import edge crosses communities: estorides_cli.py imports estorides_web.py.

## Risks

- [cycle] `estorides_export/__init__.py` -> `estorides_export/encryption.py` -> `estorides_export/__init__.py`
- [cycle] `estorides_export/__init__.py` -> `estorides_export/encryption.py` -> `estorides_export/__init__.py`
- [layer strict] `tests/test_hardening.py` (testing) -> `estorides_core/web_security.py` (presentation)

## Open Questions

- Why do 1 file(s) lack file-level docs (e.g. `estorides_export/recon_report.py`)? What purpose do they serve?
- Can the cycle `estorides_export/__init__.py` -> `estorides_export/encryption.py` be broken with an interface?
- What would break if the most connected file in estorides_export changed?
- Should estorides_export be split, given cohesion 0.44?

## Sources

- `estorides_cli.py`
- `estorides_core/case_crypto.py`
- `estorides_core/cases.py`
- `estorides_core/knowledge_graph.py`
- `estorides_core/monitoring.py`
- `estorides_core/scope.py`
- `estorides_core/sqlite_store.py`
- `estorides_export/__init__.py`
- `estorides_export/encryption.py`
- `estorides_export/misp.py`
- `estorides_export/recon_report.py`
- `estorides_export/report.py`
- `estorides_export/stix.py`
- `static/js/estorides.js`
- `tests/test_case_crypto.py`
- `tests/test_cli_watch.py`
- `tests/test_encrypted_export.py`
- `tests/test_hardening.py`
- `tests/test_obs_fts.py`
- `tests/test_recon_report.py`
- *... and 2 more*
