# tool_catalog — What each local tool may do, in one YAML per tool

## Purpose

Adding a tool meant editing a Python set, and the set only knew names: a
source could declare nmap as "never touches the target", or pass a tool an
option that runs commands. `tool_recipes/*.yaml` becomes the single place
that says which programs exist, how exposing they are, and which options
are off limits. The operator adds programs locally, without code.

## Inputs

One YAML per tool, in `tool_recipes/` (shipped) or
`~/.config/estorides/tools/` (the operator's):

| Field | Meaning | Default |
|---|---|---|
| `name` | unique name | required |
| `binary` | program, without path | `name` |
| `description` | what it does, for the wizard | `""` |
| `min_contact` | least exposing class a source may declare | `active` |
| `active_args` | options that make an otherwise passive tool touch the target | `[]` |
| `forbidden_args` | options no source may use | `[]` |
| `web_authorable` | the web editor may create sources with it | `false` |
| `version_args` | how to ask its version | `["--version"]` |
| `apt`, `pipx`, `git`, `os` | installation, see `tool_install` | — |

`ESTORIDES_TOOL_ALLOWLIST` still replaces the whole list. A program that is
only there has the defaults above.

## Outputs

- `ToolSpec`, `tools() -> dict[binary, ToolSpec]`, `find_tool(binary) -> ToolSpec | None`.
- `ToolSpec.contact_floor(args) -> str`.
- `ToolSpec.refused_arg(args) -> str | None`: why the template is refused.
- `tool_trust.trust(binary, ...) -> ToolSpec` (`estorides tool trust <bin>`).

Files are read again when they change, so a tool trusted in the terminal
works in a running server.

## Table of errors

| Situation | Behaviour |
|---|---|
| broken tool file | skipped and logged; the others load |
| operator file for a shipped binary | ignored: shipped limits cannot be loosened |
| source with an unknown binary | saving is refused; a file on disk is listed with the fix `estorides tool trust X` and fails at run time with `TOOL_NOT_ALLOWED` |
| contact below the floor | saving is refused; on disk it is raised and listed |
| refused argument | saving is refused; on disk the source does not load; at run time `ARG_NOT_ALLOWED` |
| binary not `web_authorable` from the web | refused |
| `trust` of a shell, interpreter, elevator or file tool | refused |
| `trust` of a file others can modify | refused |

## Security guarantees

- Trusting a program is a local act: no web route writes `tools/`. Holding
  the web token does not give arbitrary commands.
- Shells, interpreters, editors, elevators and file tools are never a tool,
  even written by hand, and also when reached through a symlink.
- Arguments may not name a path outside `{outdir}` or `/usr/share`, climb
  with `..`, use `~`, or use a URL other than http(s).
- Options are compared the way getopt and argparse read them: one or two
  dashes, abbreviations, `=value`, glued values and grouped letters. It
  over-blocks rather than under-blocks.
- The same check runs when saving and right before executing.

## Out of scope

Sandboxing the program itself (it runs as the operator), and vetting a
program the operator decides to trust.

## Escenarios BDD

- S1 happy: Given the shipped recipes, Then every tool states its contact
  floor and its description, and every shipped source complies.
- S2 security: Given a source with nmap and `contact: none`, Then it is
  refused, and on disk it loads as `active`.
- S3 security: Given `--os-sh`, `-oz cmd` or `--input-cmd=x` for a tool that
  forbids them, Then they are refused.
- S4 security: Given `-o /home/me/.bashrc` or `file:///etc/passwd`, Then refused.
- S5 happy: Given a trusted program, Then a source can use it at once.
- S6 error: Given `trust bash` or a link to it, Then refused.
- S7 web: Given the API, When it saves a source with msfconsole or an
  untrusted program, Then 400.

## Closing

Closed 2026-12-13. Mutation survivors, all equivalent: log and encoding
spellings, characters no name can contain, and the race where a file
disappears while its date is read.

`trust` accepts programs owned by root or by the operator, so tools
installed with `pipx` work: whoever can change those files already runs as
the operator.
