# Changelog

## Unreleased

### Changed (behaviour)
- Web runs no longer launch sources that connect to the target
  (`contact: active`: whatweb, wafw00f, dnsrecon, dnsenum, fierce,
  metagoofil) unless **Active tools** is ticked. API clients send
  `"active_consent": true`. CLI `run` is unchanged.
- Pivots (web and CLI `discover`) run active sources only against the seed
  and its subdomains, never against third parties found on the way.
- CLI tools no longer inherit the whole environment. Name extra variables in
  `ESTORIDES_TOOL_ENV` (comma-separated).
- A source `key_env` must be one the shipped catalog uses or start with
  `ESTORIDES_SRC_`.
- Install recipes use `pipx` instead of `pip install` on cloned repos.
- Source YAMLs are validated against one schema. Saving one with a mistake is
  refused, naming the field and the fix; files on disk are repaired to the
  safest value and listed in `/api/status` (`problems`).
- Sources created or edited from the web live in `~/.config/estorides/sources`
  (`ESTORIDES_USER_DIR`) and override the shipped ones, which are no longer
  written. `DELETE` on an edited shipped source restores it; on an untouched
  one it answers 400 (disable it instead). `PUT` with another `name` renames.
- A personal source may use a shipped API key only with the site the shipped
  catalog already sends it to.
- Allowed tools come from `tool_recipes/*.yaml`. A source cannot claim to be
  less exposing than its tool, use an option that runs commands, or name
  files outside its private folder. `estorides tool trust <program>` adds a
  program; `estorides tool list` shows them. `pyinstaller` was dropped.
- Sources describe their output with `parse:` and rate themselves with
  `reliability` and `source_type`. The per-tool parsers (`sherlock_text` and
  the like) and `tool.output_format` are gone.
- New dependency: `regex`.
- `kali_amass` ships disabled: amass 5 prints no results and leaves an engine
  running in the background.
- Kali sources: nmap, nbtscan, snmpwalk, onesixtyone, enum4linux, ike-scan,
  httpx, sslscan, sslyze, nuclei, nikto, gobuster, whois, searchsploit,
  subfinder and dnstwist. Network ranges and MAC addresses are valid queries.
- `estorides tool doctor [--check]` and `estorides tool install`.
- A run through a proxy or Tor leaves local tools out and lists them in
  `skipped_tools`: they ignore the proxy and would reveal the real address.
- Removed `estorides_core/active_recon.py`, which nothing used.
- Profiles: `estorides run <target> --profile dominio_pasivo`, `estorides profile
  list`, and `profile` in `/api/run/stream/start`.
- CLI `run` waits for local tools up to `--deadline` and then kills them, keeping
  what they printed. Before, the process hung until they ended and lost it.
- Stopping a web run also stops its local tools.
- `on_request: true` marks sources that run only when named: nuclei, nikto,
  gobuster, nmap services, enum4linux and sslyze.
- **Source editor** at `/admin/sources`: local programs and websites, the real YAML, problems next to each field, try before saving, import, export, turn off and restore.
- **`estorides source new|validate|test|list`**, and a profile selector on the main page.
- **Guide** in Spanish to write your own sources: `docs/crear_tu_fuente.md`. Its examples are tested.

### Fixed
- Queries such as `--script=evil.example.com` reached the tool as options.
- Saving a source with an unknown `contact` stored it as passive.
- Public IPs (`8.8.8.8`) were refused by the web as LAN scans.
- Tools: output was capped only after being loaded in memory, children
  survived a timeout, and interactive tools hung until the timeout.
- The usufy, mailfy, phonefy and searchfy recipes installed sherlock; they
  now install `osrframework`.
- Six sources used a parser that never existed; three sent an unreplaced
  placeholder such as `{bucket}` to the remote service.
- Duplicate `hunter_email` and the never-working `nominatim_reverse` and
  `timezoneapi` sources removed.
- Disabled sources vanished from the manager, renaming kept the old one,
  deleting could remove a whole multi-source file, and reloading left the
  catalog empty for an instant.
- The maigret and phoneinfoga sources could not read the output of their tool.
- A tool that found nothing no longer reports the addresses in its own banner.
- `Node.js` and `index.html` are no longer taken for domains.
- An IPv4 address of seven or more digits, such as `192.168.1.10`, was detected as a phone number, so no IP source ran on it.
- The bundle view failed with an error before the first graph.
