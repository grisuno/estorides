---
name: estorides-source-author
description: Create, feed, modify, improve, and maintain Estorides source and tool YAMLs (HTTP APIs, system_app Kali tools, LAN discovery tools). Use when adding a new OSINT origin, wiring a Kali binary, changing contact class, parser, applies_to, or category.
---

# Estorides source author

Every YAML becomes a `Source` through `SourceRegistry`
(`estorides_core/source_loader.py`) after `source_schema.check_source`. A new
source needs no Python. Two layers: `sources/` ships with the project;
`~/.config/estorides/sources/` belongs to the person and wins by name. Put a
source for everybody in the first one, a personal one in the second.

User guide, in Spanish: `docs/crear_tu_fuente.md`.

## 1. Pick the kind

- Website or API: `tool.url`, `tool.method`, `tool.params`.
- Program: `tool.binary` and `tool.args`, with `{query}` and `{outdir}`.

Start from the closest file in `templates/` or with
`estorides source new <name> --tool <binary>`.

## 2. Fields

- `name` equals the file name: `sources/<NN_category>/<name>.yaml`.
- `contact`: `none` (the target sees nothing), `broker` (a third party
  contacts it), `active` (we do). A tool has a floor in its recipe and the
  YAML cannot go below it. When in doubt, `active`.
- `applies_to`: the types in `source_schema.SELECTOR_TYPES`. `cidr` and `mac`
  reach only sources that name them.
- `parse`: how to read the answer (`lines`, `regex`, `json`, `jsonl`, `csv`,
  `xml`), see `spec/declarative_parser.md`. Prefer the tool's structured
  output. Field names such as `domain`, `ipv4`, `email` and `username` are what
  the entity extractor recognises. Use `parser:` only for a reader that already
  exists in `parsers.py`.
- `reliability` (A to F) and `source_type`.
- `on_request: true` for slow or noisy tools: they run only when a profile or
  `--only-sources` names them.
- Keys: `requires_key: true` and `key_env`, either a variable the shipped
  catalog already uses for that same host, or `ESTORIDES_SRC_<NAME>`. Never a
  key in the file.

## 3. A program that is not in the catalog

Add `tool_recipes/<tool>.yaml` with `binary`, `min_contact`, `forbidden_args`
(anything that runs code, reads a list of targets or writes outside
`{outdir}`) and `web_authorable`. See `spec/tool_catalog.md`. For one machine
only: `estorides tool trust <binary>`.

## 4. Check

```bash
estorides source validate sources/<dir>/<name>.yaml
estorides source test <name> <a target you may contact> --raw
estorides tool doctor --check
python3 -m pytest tests/test_source_schema.py tests/test_kali_pack.py -q
```

Record a fixture of the real output in `tests/fixtures/kali/`, with
documentation addresses (203.0.113.0/24, example.com) instead of real ones.

## 5. Maintain

- Improve a weak `parse:` before adding a second source for the same thing.
- A dead endpoint gets `enabled: false`.
- Lowering `contact` is a security change and needs an explicit review.
