# source_schema — One contract for every source YAML

## Purpose

The loader, the web editor, the CLI and the tests each had their own idea of
a valid source. Mistakes were silently reset (`args`), downgraded
(`contact`) or dropped into a log nobody reads. This module is the single
contract, and it explains every problem in terms a person who does not
program can act on: which field, what is wrong, how to fix it.

## Inputs

`check_source(raw: object)` — one YAML document or one JSON body.

Fields: `name`, `description`, `category`, `os`, `kind`, `enabled`,
`requires_key`, `key_env`, `contact`, `logs_queries`, `parser`,
`parse`, `reliability`, `source_type`, `on_request`, `entity_hints`, `applies_to`, `tool`, `pagination`. Anything else is an
error. `tool` is either HTTP (`url`, `method`, `headers`, `params`, `body`)
or a system tool (`binary`, `args`, `output_file`,
`timeout`), never both.

## Outputs

- `SourceCheck { source: dict | None, issues: tuple[SourceIssue, ...] }`.
  `source` is normalised and present only when there are no issues.
- `SourceIssue { field, problem, fix }`, JSON-serialisable, English.
- `repair_source(raw) -> SourceCheck` — for files already on disk: known
  harmless mistakes get a safe value and stay listed as issues; anything
  else leaves `source` as `None`.
- `source_json_schema() -> dict` — JSON Schema for editor autocompletion.

## Table of errors

| Mistake | `check_source` | `repair_source` |
|---|---|---|
| unknown field | issue, names the field | field dropped; `active` if it looks like a misspelt `contact` |
| missing or bad `category` | issue | `00. Misc` |
| unknown `contact` | issue | `active` (fail closed) |
| unknown `kind` / contradicts the tool block | issue | derived from the tool |
| unknown `parser` | issue | `raw_text` |
| bad `parse` block | issue | dropped, the generic reader is used |
| `tool.args` not a list of strings | issue | `[]` |
| `output_file` outside `{outdir}` | issue | dropped, stdout is parsed |
| unknown `{placeholder}` | issue | rejected |
| missing `name`, `tool`, `url`/`binary` | issue | rejected |
| `url` not http(s) | issue | rejected |
| `requires_key` without an allowed `key_env` | issue | rejected |
| unknown `applies_to` type | issue | rejected |
| not a mapping | issue | rejected |

Never raises on any YAML/JSON value.

## Security guarantees

- Fail closed: no repair widens contact, changes a binary, or adds args.
- Issue texts quote user input through `repr` and cap it at 80 characters.
- `key_env` goes through `config.is_allowed_key_env`.

## Out of scope

- Reading or writing files (`source_loader`, `user_catalog`).
- Which binaries and flags are acceptable (`tool_catalog`).
- Network checks.

## Registry contract

`SourceRegistry.problems` lists every file or document with issues:
`{file, name, loaded, issues}`. One bad file never affects the others.
Disabled sources stay out of `all()` and are available in `catalog()`.

## Escenarios BDD

- S1 happy: Given a minimal HTTP source, Then it is normalised with defaults.
- S2 edge: Given a system tool without `kind`, Then `kind` is `system_app`.
- S3 error: Given `conatct: none`, Then the issue names `conatct` and no
  source is returned.
- S4 security: Given a file with `contact: pasive`, When it is repaired,
  Then the source loads as `active` and the issue is listed.
- S5 contract: Given every shipped YAML, Then none has issues and no two
  enabled sources share a name.
- S6 loader: Given one broken and one good file, Then the good one loads and
  the broken one appears in `problems` with its reason.
- S7 edge: Given a disabled source, Then it is in `catalog()`, not `all()`.

## Closing

Closed 2026-12-13. Mutation survivors, all equivalent: the message template
and `include_*` arguments of Pydantic errors (only the context is read),
`n=`/cut length of the suggestion search (only the first match is used), the
30-name limit between the two real list sizes, and values inside the
`_one_of` closures, which are built at import time, out of mutmut's reach.

Shipped YAMLs fixed on the way: six used the parser `pass_through`, which
never existed; `bucket_probe`, `nominatim_reverse` and `timezoneapi` sent a
literal `{bucket}`/`{lat}` (the last two needed coordinates nobody provides
and were removed); `hunter_email` was defined twice; ten declared a
`timeout` that nothing read.
