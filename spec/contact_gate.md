# contact_gate — Consent and scope for target-touching sources

## Purpose

Some sources connect to the target's own infrastructure (`contact: active`:
whatweb, dnsrecon, nmap...). The web routes launched them on every run
without asking, and the recursive pivot launched them against every host it
discovered, including third parties the operator never named. This module
answers one question: *given what the operator typed and consented to, how
far may a source go against this particular target?*

## Inputs

- `ContactGrant(active, scope)` — immutable.
  - `active: bool` — the operator explicitly allowed active sources.
  - `scope: ScopeMatcher | None` — assets that consent covers.
- `seed_scope(seed: str) -> ScopeMatcher | None` — consent scope of a seed.
  - IP or CIDR: that network. Host, URL or email: the host and its
    subdomains. Anything else (username, phone, empty): `None`.
- `grant_for_seed(seed: str, allowed: object) -> ContactGrant`.
- `grant_from_request(body: object, seed: str, lan_ceiling: str | None)`
  - `body["active_consent"]` must be the JSON literal `true`.
  - `lan_ceiling` — `max_contact` decided by `lan_web.guard` for LAN runs.
    When present it is authoritative and `active_consent` is ignored, so
    the LAN triple gate cannot be bypassed.

## Outputs

`ContactGrant.ceiling_for(target: str) -> "broker" | "active"`.
`active` only when the grant is active **and** the target is in scope.

## Table of errors

| Condition | Behaviour |
|---|---|
| `active_consent` missing, `"true"`, `1` | no consent: ceiling `broker` |
| body is not a dict | no consent |
| target outside the seed scope | `broker` for that target |
| seed without a network scope (username...) | `broker` |
| LAN run with ceiling `none` | `broker`, `active_consent` ignored |

Never raises.

## Security guarantees

- Fail closed: every malformed or unknown input resolves to `broker`.
- Seeds are never parsed with the scope rule grammar, so a seed such as
  `re:.*` or `*.com` cannot widen the scope.
- `passive_only` and `ESTORIDES_PASSIVE_ONLY` still win: the orchestrator
  takes the lower of both ceilings.

## Out of scope

- LAN consent (`lan_policy`, `lan_web`).
- Operator scope files; they arrive with profiles.
- The single-target CLI `run`, where naming the target is the consent and
  `--passive-only` is the brake. CLI `discover` does use the grant, so its
  pivots stay in scope.

## Escenarios BDD

- S1 happy: Given seed `example.com` with consent, When the pivot reaches
  `api.example.com`, Then the ceiling is `active`.
- S2 security: Given the same grant, When the pivot reaches
  `cdn.thirdparty.net`, Then the ceiling is `broker`.
- S3 default: Given a web run without `active_consent`, Then no active
  source is selected.
- S4 edge: Given `active_consent` is `"true"` or `1`, Then no consent.
- S5 security: Given seed `re:.*`, Then no other asset is in scope.
- S6 LAN: Given a LAN run with ceiling `none` and `active_consent: true`,
  Then the ceiling is `broker`.
- S7 look-alike: Given seed `example.com`, When the target is
  `notexample.com`, Then the ceiling is `broker`.
- S8 precedence: Given `passive_only` and an active grant, Then only
  `contact: none` sources run.

## Closing

Closed 2026-12-12. Mutation: 0 survivors.
