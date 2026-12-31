# estorides_core: tool_install

*Community 6 | 16 files | cohesion 0.39*

## Definition

This community groups 16 file(s) rooted at `estorides_core` with dominant language py (cohesion 0.39). Central symbols: `InstallRecipe`, `InstallResult`, `LanScanResult`, `OptionInjectionError`, `SystemAppResult`, `TestArguments`, `TestCatalogFiles`, `TestDoctorSurfaces`. Core file: `tests/test_system_app_sources.py` (55 symbols). Documented purpose: estorides_cli_catalog.

## Files

| File | Language | Layer | Symbols | Doc |
|------|----------|-------|---------|-----|
| `estorides_cli_catalog.py` | py | utility | 11 | yes |
| `estorides_core/lan_runner.py` | py | utility | 8 | yes |
| `estorides_core/system_app_sources.py` | py | utility | 13 | yes |
| `estorides_core/tool_catalog.py` | py | utility | 15 | yes |
| `estorides_core/tool_doctor.py` | py | utility | 8 | yes |
| `estorides_core/tool_install.py` | py | utility | 26 | yes |
| `estorides_core/tool_runner.py` | py | utility | 25 | yes |
| `estorides_core/tool_trust.py` | py | utility | 3 | yes |
| `estorides_web_tools.py` | py | presentation | 7 | yes |
| `tests/properties/test_system_app_sources_properties.py` | py | testing | 8 | yes |
| `tests/properties/test_tool_catalog_properties.py` | py | testing | 4 | yes |
| `tests/properties/test_tool_runner_properties.py` | py | testing | 3 | yes |
| `tests/test_kali_pack.py` | py | testing | 35 | yes |
| `tests/test_system_app_sources.py` | py | testing | 55 | yes |
| `tests/test_tool_catalog.py` | py | testing | 40 | yes |
| `tests/test_tool_install.py` | py | testing | 40 | yes |

## Key Symbols

- `cmd_tool_list` (function, `estorides_cli_catalog.py:28`) `def cmd_tool_list(_args)`
- `cmd_tool_trust` (function, `estorides_cli_catalog.py:34`) `def cmd_tool_trust(args)`
- `_registry` (function, `estorides_cli_catalog.py:44`) `def _registry()`
- `cmd_tool_doctor` (function, `estorides_cli_catalog.py:50`) `def cmd_tool_doctor(args)`
- `cmd_tool_install` (function, `estorides_cli_catalog.py:65`) `def cmd_tool_install(args)`
- `_PrintSink` (class, `estorides_cli_catalog.py:71`) `class _PrintSink` - Shows a run on stderr and keeps every event for the JSON.
- `__init__` (method, `estorides_cli_catalog.py:74`) `def __init__(self)`
- `emit` (method, `estorides_cli_catalog.py:77`) `def emit(self, event)`
- `run_profile` (function, `estorides_cli_catalog.py:88`) `def run_profile(args, query_type, proxy)` - `estorides run --profile`: naming the target is the consent for it.
- `cmd_profile_list` (function, `estorides_cli_catalog.py:114`) `def cmd_profile_list(_args)`
- `add_parsers` (function, `estorides_cli_catalog.py:124`) `def add_parsers(sub)` - Attach the ``tool`` command tree to the main parser.
- `LanScanResult` (class, `estorides_core/lan_runner.py:41`) `class LanScanResult` - Outcome of a LAN scan. Refusals and errors are values.
- `to_dict` (method, `estorides_core/lan_runner.py:56`) `def to_dict(self)`
- `read_arp_table` (function, `estorides_core/lan_runner.py:60`) `def read_arp_table()` - Read the local neighbor table. Fail-soft, no probes sent.
- `read_dhcp_leases` (function, `estorides_core/lan_runner.py:81`) `def read_dhcp_leases()` - Read the first readable dnsmasq lease file. Fail-soft.
- `_default_runner` (function, `estorides_core/lan_runner.py:93`) `def _default_runner()`
- `_attempt` (function, `estorides_core/lan_runner.py:99`) `def _attempt(runner, tool, args, scope_cidr, timeout)` - One sandboxed tool attempt. Stdout on success, None otherwise.
- `run_active_scan` (function, `estorides_core/lan_runner.py:122`) `def run_active_scan(scope_cidr)` - Run gated active discovery. Returns (tool, stdout).
- `scan` (function, `estorides_core/lan_runner.py:147`) `def scan(scope_cidr)` - Execute a LAN scan. Never raises; refusals are values.
- `OptionInjectionError` (class, `estorides_core/system_app_sources.py:55`) `class OptionInjectionError(ValueError)` - The query would be read by the tool as a command-line option.
- `SystemAppResult` (class, `estorides_core/system_app_sources.py:61`) `class SystemAppResult` - Normalised outcome of one system_app tool invocation.
- `to_dict` (method, `estorides_core/system_app_sources.py:82`) `def to_dict(self)`
- `is_system_app` (function, `estorides_core/system_app_sources.py:87`) `def is_system_app(source)` - True when a source dict is a system_app (or has a binary tool).
- `tool_available` (function, `estorides_core/system_app_sources.py:97`) `def tool_available(binary)` - Resolve a binary on the filesystem (shutil.which).
- `render_args` (function, `estorides_core/system_app_sources.py:102`) `def render_args(args, query, outdir)` - Substitute ``{query}``/``{outdir}`` placeholders in an args template.
- `repl` (function, `estorides_core/system_app_sources.py:120`) `def repl(m)`
- `_output_path` (function, `estorides_core/system_app_sources.py:132`) `def _output_path(template, query, outdir)` - Resolve `output_file`, or None unless it is a file inside `outdir`.
- `_read_capped` (function, `estorides_core/system_app_sources.py:140`) `def _read_capped(path, cap)` - Read a file, capped at ``cap`` bytes, UTF-8 with replacement.
- `parse_tool_output` (function, `estorides_core/system_app_sources.py:151`) `def parse_tool_output(source_name, parser, data)` - Parse tool output with the declared parser; never raises.
- `execute` (function, `estorides_core/system_app_sources.py:181`) `def execute(source, query)` - Execute one system_app source through the tool_runner sandbox.

## Internal vs External Edges

- Internal resolved imports (EXTRACTED): 40
- Cross-boundary resolved imports (EXTRACTED): 60

## Connections

- [EXTRACTED] depends_on community 3 <-> 6 (strength 0.9): Extracted import edge crosses communities: estorides_cli.py imports estorides_cli_catalog.py.
- [EXTRACTED] depends_on community 6 <-> 0 (strength 0.9): Extracted import edge crosses communities: estorides_cli_catalog.py imports estorides_core/config.py.
- [EXTRACTED] depends_on community 6 <-> 2 (strength 0.9): Extracted import edge crosses communities: estorides_cli_catalog.py imports estorides_core/contact_gate.py.
- [EXTRACTED] depends_on community 6 <-> 8 (strength 0.9): Extracted import edge crosses communities: estorides_core/tool_runner.py imports estorides_core/entity_extraction.py.

## Risks

- [cycle] `estorides_web.py` -> `estorides_web_tools.py` -> `estorides_web.py`
- [layer strict] `tests/test_kali_pack.py` (testing) -> `estorides_web.py` (presentation)
- [layer strict] `tests/test_source_trial.py` (testing) -> `estorides_web_tools.py` (presentation)

## Open Questions

- Can the cycle `estorides_web.py` -> `estorides_web_tools.py` be broken with an interface?
- What would break if the most connected file in estorides_core: tool_install changed?
- Should estorides_core: tool_install be split, given cohesion 0.39?

## Sources

- `estorides_cli_catalog.py`
- `estorides_core/lan_runner.py`
- `estorides_core/system_app_sources.py`
- `estorides_core/tool_catalog.py`
- `estorides_core/tool_doctor.py`
- `estorides_core/tool_install.py`
- `estorides_core/tool_runner.py`
- `estorides_core/tool_trust.py`
- `estorides_web_tools.py`
- `tests/properties/test_system_app_sources_properties.py`
- `tests/properties/test_tool_catalog_properties.py`
- `tests/properties/test_tool_runner_properties.py`
- `tests/test_kali_pack.py`
- `tests/test_system_app_sources.py`
- `tests/test_tool_catalog.py`
- `tests/test_tool_install.py`
