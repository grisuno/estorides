# kali_pack: the shipped Kali sources and how their state is reported

## Purpose

Cover the reconnaissance tools Kali already has, as YAML sources that need no
Python, and tell the operator which ones work on this machine.
Exploitation and password guessing stay out.

## Inputs

- `sources/20_system_tools/*.yaml` and `tool_recipes/*.yaml`.
- Query types `cidr` (`192.168.1.0/24`) and `mac`, both accepted by
  `validate_query`.
- `tool_doctor.doctor(sources, check=False)`: `sources` is a registry catalog.

## Outputs

`doctor()` returns `{"tools": [...], "summary": {...}}`. Each tool has `name`,
`available`, `recipe`, `installable`, `sources`, `version` and
`unknown_options`. The last two are filled only with `check=True`, which runs
every installed tool a few times (version and help).
`unknown_options` maps a source to the options of its `args` that the tool's
help does not mention. It is a hint: some programs do not list everything.

## Error table

| Condition | Behaviour |
| --- | --- |
| tool does not print a version, fails or takes over 10 s | `version: null`, no unknown options |
| help text empty | no unknown options |
| tool in a source but without a file in the catalog | `recipe: false` |
| a run through a proxy would use local tools | they are left out and the result says which in `skipped_tools` |
| the run has nothing but local tools, with a proxy | error that says why |

## Security guarantees

- Tools that connect to the target are `active`, so contact consent and scope
  apply (`spec/contact_gate.md`).
- **A proxied run starts no local tool.** Programs do not honour the proxy of
  Estorides, so they would show the address the operator wanted hidden.
- A range or a MAC address only goes to sources that name that type. Sources
  for `any` are skipped, which keeps internal ranges from public services.
- `nuclei` excludes intrusive, denial-of-service, fuzzing and password
  templates, does not call interactsh and is limited to 50 requests a second.
- `doctor` runs only programs of the catalog, with fixed arguments.

## Out of scope

`sqlmap` and brute force; installing tools; SpiderFoot: its passive scan of
`example.com` had printed nothing after 290 s, and it queries services
Estorides already has; `getallurls` (gau): the packaged 1.0.7 cannot read what
the Wayback Machine answers today.

## BDD scenarios

- **S1** Given real output of each tool, when its source reads it, then the
  expected fields come out.
- **S2** Given `10.0.0.0/24`, when it is validated, then its type is `cidr` and
  only sources that accept ranges are selected.
- **S3** Given a MAC address, then it is accepted and goes to vendor lookups only.
- **S4** Given `--proxy` or `--tor`, when a run selects local tools, then none
  starts and the result lists them.
- **S5** Given a source whose option the installed tool does not know, when
  `doctor(check=True)` runs, then that option is listed.
- **S6** Given the shipped pack, then every binary has a catalog file, every
  tool that reaches the target is `active` and no source guesses passwords.

## Closing

Closed 2026-12-13. Every source ran for real against a local server,
`example.com` or the local Exploit-DB, and its output is a test fixture,
except `nbtscan`, `snmpwalk`, `onesixtyone` and `enum4linux` (nothing answers
those protocols here) and `nuclei`: those are tested with the format their
documentation shows. `subfinder` and `dnstwist` ran from their Kali packages
without installing them.

Mutation on `tool_doctor`: two survivors, both equivalent (a colour code
replaced by other text, and the size of the thread pool).
