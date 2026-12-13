# user_catalog — The operator's YAMLs, layered over the shipped ones

## Purpose

Editing a source used to rewrite the shipped catalog: an upgrade lost the
change, a delete lost the source, and an installed wheel could not be
edited at all. The operator's files now live in their own folder and win
over the shipped ones, which are never written.

## Inputs

- `ESTORIDES_USER_DIR` (default `$XDG_CONFIG_HOME/estorides`, normally
  `~/.config/estorides`), with `sources/`, `transforms/`, `tools/` and
  `profiles/`. Nothing is created until the first save.
- Any file layout below those folders: one document per file, several, or a
  list.

## Outputs

- `YamlFolder(path)`: `put(name, data) -> Path`, `remove(name) -> bool`.
- `read_yaml_documents(path) -> list`, or `SourceInvalid`.
- `SourceRegistry(sources_dir, user_dir)`:
  - `save(data, replaces=None) -> Source`, `remove(name) -> "deleted" |
    "restored"`, `set_enabled(name, enabled) -> Source`.
  - `origin(name)`: `shipped`, `user`, or `modified` (a user copy of a
    shipped source).

## Table of errors

| Situation | Behaviour |
|---|---|
| save with problems | `SourceInvalid`, nothing written |
| save under a name already taken | `SourceInvalid` on `name` |
| rename a shipped or modified source | `SourceInvalid` on `name` |
| remove a shipped source | `SourceInvalid`: disable it instead |
| unknown name | `KeyError` |
| broken user copy of a shipped source | shipped one stays in use, problem listed |

## Security guarantees

- A user source may read a shipped API key (`VT_API_KEY`, `{google_api_key}`)
  only to talk to a host the shipped catalog already uses with that key. Any
  other key must be named `ESTORIDES_SRC_*`. This stops a pasted YAML from
  sending a secret somewhere else.
- Writes are atomic, files are private to the user (0600), and the previous
  content is kept as `<name>.yaml.bak`.
- File names come from the validated `name`, never from a path in the input.
- Reloading swaps the catalog at once: a run never sees it half empty.

## Web API (`estorides_web_sources.py`, all behind auth)

| Route | Does |
|---|---|
| `GET /admin/sources` | page |
| `GET /api/sources/yaml` | every source with `origin`, plus `problems` |
| `POST /api/sources/yaml` | create; body is a source or `{"yaml": text}` |
| `PUT /api/sources/yaml/<name>` | replace; a different `name` renames |
| `DELETE /api/sources/yaml/<name>` | delete, or restore the shipped one |
| `POST /api/sources/yaml/<name>/enabled` | `{"enabled": bool}` |
| `GET /api/sources/yaml/<name>/export` | YAML text |
| `POST /api/sources/validate` | `{ok, issues, yaml}`, writes nothing |
| `GET /api/sources/schema` | JSON Schema |

Invalid bodies answer 400 with `issues`.

## Out of scope

Which binaries are acceptable (`tool_catalog`), sync between machines,
and history beyond one backup.

## Escenarios BDD

- S1 happy: Given a shipped source, When it is saved with changes, Then the
  user copy is used and the shipped file is unchanged.
- S2 happy: Given a modified source, When it is removed, Then the shipped
  one is back.
- S3 edge: Given a shipped source, When it is disabled, Then it leaves the
  runs, stays in the catalog, and can be enabled again.
- S4 edge: Given a file with three sources, When one is removed, Then the
  other two survive.
- S5 edge: Given a user source, When it is renamed, Then only the new name
  exists.
- S6 error: Given an invalid edit, Then nothing changes on disk.
- S7 security: Given a user source that sends `VT_API_KEY` to another host,
  Then it is refused, also when the file was placed by hand.
- S8 web: Given the API, Then errors name the field and no route works
  without the token.

## Closing

Closed 2026-12-13. Mutation survivors, all equivalent: log texts, the text of
programmer errors (`KeyError`, `AttributeError`, unsafe name), the spelling
and default of encodings, defaults for fields the schema always fills, and
the name, place and cleanup flags of the temporary file (it is renamed or
removed before anyone can see it; `/tmp` on the same filesystem in the test).
