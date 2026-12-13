# profiles: ready-made investigations in YAML

## Purpose

Choosing among 170 sources and their limits takes experience. A profile is a
short YAML that names the sources, how far to follow what they find, and how
long to take. It is used by name: `estorides run example.com --profile
dominio_pasivo`.

## Inputs

```yaml
name: infra_activa
description: What a company exposes, checked against its servers
applies_to: [domain, ipv4]
contact: active          # highest contact it asks for; default none
sources: [kali_subfinder, kali_httpx, kali_nuclei]
depth: 1                 # jumps from the target, 1 to 4; default 1
max_targets: 10          # 1 looks only at the target; 1 to 200; default 10
deadline: 3600           # seconds for everything, 10 to 14400; default 300
```

Shipped profiles live in `profiles/`, the operator's in
`~/.config/estorides/profiles/`; one with the same name replaces the shipped.

## Outputs

- `load_profiles(registry, shipped, user) -> ProfileSet(profiles, problems)`.
  `problems` has the shape of `SourceRegistry.problems`.
- `engine_options(profile) -> dict`: arguments for `PivotEngine`.
- `GET /api/profiles`, the `profile` field of `/api/run/stream/start`,
  `estorides run --profile` and `estorides profile list`.

## Error table

| Condition | Result |
| --- | --- |
| file is not valid YAML or a field is wrong | not loaded, listed in `problems` |
| names a source that does not exist or is disabled | loaded, listed in `problems` |
| a source needs more contact than the profile asks | same; that source will not run |
| a tool may take longer than the deadline | same; it would be cut |
| unknown profile, or target of another type | refused before anything runs (CLI exit 2, web 400) |

## Time limits of a run

`ToolLimits(wait_s, should_stop)` goes from the engine to the tool process.
With `wait_s` the run waits for local tools up to that time, uses their
results, and **kills the process when time is over or the run is stopped**.
What the tool printed until then is kept. Without `wait_s` (web runs with no
profile) slow tools keep running behind and their results are streamed, as before.

A source with `on_request: true` runs only when a profile or `--only-sources`
names it. The noisy ones are marked: nuclei, nikto, gobuster, nmap services,
enum4linux and sslyze.

## Security guarantees

- **A profile never grants contact.** It only lowers the ceiling: consent and
  scope still come from the person (`spec/contact_gate.md`).
- Profiles hold names and numbers, no commands.

## Out of scope

Conditions, loops, and giving one source's output as arguments to another:
sources are chained by the type of what they find.

## BDD scenarios

- **S1** Given the shipped profiles, when they load, then there are no problems.
- **S2** Given `infra_activa` without consent, when it runs, then no active
  source is allowed; with consent, active ones run only inside the scope.
- **S3** Given a profile with a wrong field, when profiles load, then the others
  work and the problem says field and fix.
- **S4** Given a tool slower than the deadline, when the run ends, then the
  process is dead and what it had printed is in the result.
- **S5** Given a run that is stopped, then its tool dies within two seconds.
- **S6** Given a profile, when a domain leads to subdomains, then they are
  searched with the same sources, up to `depth` and `max_targets`.
- **S7** Given a normal run, then sources marked `on_request` stay out.
- **S8** Given a username for a profile of domains, then it is refused.

## Closing

Closed 2026-12-13. `red_local` ran for real against this machine. Mutation
survivors (`profiles`, `tool_runner`) are equivalent: type names given to
`cast`, arguments of exceptions that nobody reads, and comparisons that
differ only at an exact instant.
