# source_trial: try a source before saving it

## Purpose

Writing a source without seeing what it does is guesswork. This module runs
one source, saved or not, against one target and shows the output, the records
read from it and the entities that would reach the graph. It is what the
`/admin/sources` page and `estorides source` use.

## Inputs

- `read_sample(source, text)`: a valid source and output pasted by the person.
- `try_source(orchestrator, source, query, grant)`: a valid source, a target
  and what the person consented to.

## Outputs

`Trial`: `ok`, `error` (code or null), `message`, `output` (first 20,000
characters), `records` (first 50), `record_count`, `entities` (first 100 of
`{type, value}`), `seconds`.

Surfaces:

| | |
| --- | --- |
| `POST /api/sources/preview` | `{source or yaml, sample}`; runs nothing |
| `POST /api/sources/test` | `{source or yaml, query, active_consent}` |
| `GET /api/tools/catalog` | programs a web source may use, with description, contact floor and whether installed |
| `GET /api/tools/<binary>/help` | the program's own help text |
| `estorides source new NAME --tool BIN` | writes a commented YAML to fill in |
| `estorides source validate [FILE...]` | problems with field and fix; the whole catalog without files |
| `estorides source test NAME_OR_FILE TARGET` | a trial in the terminal |
| `estorides source list [--mine]` | what there is, and whose |

## Error table

| Condition | Result |
| --- | --- |
| the source has problems | 400 with `issues`, nothing runs |
| the target is not a valid query | 400 |
| the source does not take this type of target | `error: wrong-target` |
| the source is active and there is no consent, or the target is out of scope | `error: consent-needed` |
| a LAN target without the LAN gate | same refusal as a run |
| a proxy is set and the source is a local tool | `error: proxy` |
| over 60 s | the tool is killed; what it printed is shown with `TOOL_TIMEOUT` |

## Security guarantees

- A trial passes the same checks as saving from the web and the same contact
  and scope checks as a run. It is never a way around them.
- The help route runs catalog programs only, with `--help` or `-h`.
- The page builds every text with `textContent`; no inline style or script.
- The CLI trusts the person at the terminal: `test` is consent for its target.

## Out of scope

Guessing the `parse:` block; keeping the results of a trial.

## BDD scenarios

- **S1** Given a pasted `nmap` XML, when it is previewed, then records and
  entities are shown and no process starts.
- **S2** Given an unsaved source, when it is tested on an allowed target, then
  its real output comes back and nothing is saved.
- **S3** Given an active source, when tested without consent, then nothing runs.
- **S4** Given a source with `binary: bash` or a forbidden option, then 400 with
  the field and the fix.
- **S5** Given a domain source and a username, then `wrong-target`.
- **S6** Given `source new scan --tool nmap`, then the file loads without
  problems and a second call does not overwrite it.
- **S7** Given the page, then it has no inline style, script or HTML built from
  data, and lists only types the schema accepts.
- **S8** Given a shipped source edited on the page, then it shows as modified and
  can be restored; a disabled one can be turned on again.

## Closing notes (2026-12-13)

- Driven with a real browser: create an `nmap` source, read the refusal without
  consent, test it on 127.0.0.1, save, break an argument, turn off and restore
  a shipped source, and edit the YAML by hand.
- Found on the way: an IPv4 of seven or more digits (`192.168.1.10`) was taken
  for a phone number, so no IP source ran on it. `detect_query_type` now tells
  them apart.
- A profile is never dropped: if streaming is unavailable the page says so
  instead of running every source.
- Mutation: the survivors are equivalent (source names the trial does not show,
  decimals of `seconds`, `fuzzy=None`, reading an empty result).
