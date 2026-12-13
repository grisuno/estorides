# declarative_parser — Reading a tool's output from YAML

## Purpose

Every new tool needed a Python function to read its output and two Python
maps to say how much to trust it. A `parse:` block and two fields replace
them, so a source is complete in one YAML file.

## Inputs

```yaml
reliability: B            # A (best) to F; NATO letter
source_type: secondary    # primary, secondary, tertiary
parse:
  format: xml             # lines, regex, json, jsonl, csv, xml
  each: ".//port"         # where each record is (json, xml)
  fields:                 # result name: where its value is
    port: "@portid"
    service: "service/@name"
  require: [port]         # drop records without these
```

| Format | Uses | Result |
|---|---|---|
| `lines` | `match` (regex a line must contain), `strip` (texts removed from its start) | list of texts |
| `regex` | `match` with named groups `(?P<email>...)`, searched in every line | one record per match |
| `json` | `each`, `fields` | one record per item |
| `jsonl` | same, over every line | one record per item |
| `csv` | `delimiter` (default `,`), `header` (default true), `fields` | one record per row |
| `xml` | `each`, `fields` | one record per element |

- JSON paths: names joined by dots; `*` is every item; a number is a
  position; `$key` is the name the record is under. Empty `each` is the
  whole document; a list is walked by itself.
- XML paths: those of ElementTree; a final `@name` is an attribute; `.` the
  text of the element.
- CSV without header: columns are `"0"`, `"1"`...
- Without `fields`, records are returned as they are.
- A path that finds several values gives a list.
- The payload is text, a `{"raw_text": text}` wrapper, or parsed JSON.

Field names are the result names. `email`, `username`, `person`, `org` and
`phone` become entities by name; addresses, domains, URLs and hashes are
recognised wherever they are.

## Outputs

- `ParseSpec` (model), `parse(spec, payload) -> list[Any]`.
- `parser_for(source) -> Callable[[Any], Any]`: the `parse:` block if there
  is one, otherwise the named parser.

## Table of errors

| Situation | Behaviour |
|---|---|
| regex that does not compile, unknown format, bad XPath, `regex` without named groups | refused when validating |
| field not used by the format | refused when validating |
| `parse` together with `parser` | refused when validating |
| output that does not match the format | `[]` |
| regex slower than the budget | what was read until then |

Never raises while reading output.

## Security guarantees

- Operator patterns run in the `regex` library with a shared budget of
  2 s per output, 500 characters per pattern and 4,096 per line: a slow
  pattern cannot stop a run.
- XML through `defusedxml`: no entities, no external DTD.
- At most 5,000 records.
- A path only walks data; nothing is evaluated.

## Out of scope

Arithmetic, joins between records, conditions beyond `require`.

## Escenarios BDD

- S1 happy: Given nmap XML, When `each: .//host`, Then address and ports.
- S2 happy: Given lines with `[+]`, Then noise is dropped and the prefix removed.
- S3 edge: Given an object keyed by site, When `each: "*"`, Then `$key` is the site.
- S4 error: Given output in another format, Then `[]`.
- S5 security: Given `(a+)+$` against a hostile line, Then it ends in time.
- S6 security: Given XML with entity expansion, Then `[]`.
- S7 contract: Given the parsers this replaces, Then same results.
- S8 wiring: Given a source with `reliability: B`, Then fusion weighs it as B.

## Closing

Closed 2026-12-13. The 16 line parsers were compared with their YAML version
over 64,000 random outputs before being deleted: same records, except that
blank ones are no longer returned. Mutation survivors are equivalent: error
identifiers nobody reads, the name of a throwaway element, the exact
instant a budget ends (the mutants that remove it time out), and defaults
of arguments that are overwritten.

Found on the way: `output_format` was accepted but nothing read it, and is
gone. `maigret` writes its JSON to a file and `phoneinfoga` prints text, so
neither parser ever matched; both YAMLs follow their documentation but
were not run (not installed here). `amass` 5 prints no names, keeps
them in its own database and leaves an engine running, so `kali_amass`
ships disabled.
