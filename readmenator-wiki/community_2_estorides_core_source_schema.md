# estorides_core: source_schema

*Community 2 | 23 files | cohesion 0.39*

## Definition

This community groups 23 file(s) rooted at `estorides_core` with dominant language py (cohesion 0.39). Central symbols: `ContactGrant`, `EntryModel`, `Fetcher`, `ParseSpec`, `Profile`, `ProfileSet`, `ProfileUnusable`, `RelationshipInferer`. Core file: `tests/test_source_trial.py` (62 symbols). Documented purpose: estorides_cli_sources.

## Files

### `estorides_core` (8 files)

| File | Language | Layer | Symbols | Doc |
|------|----------|-------|---------|-----|
| `estorides_core/contact_gate.py` | py | utility | 5 | yes |
| `estorides_core/declarative_parser.py` | py | utility | 26 | yes |
| `estorides_core/profiles.py` | py | utility | 9 | yes |
| `estorides_core/relationship_inference.py` | py | utility | 18 | yes |
| `estorides_core/source_loader.py` | py | utility | 29 | yes |
| `estorides_core/source_schema.py` | py | utility | 39 | yes |
| `estorides_core/source_trial.py` | py | utility | 8 | yes |

### `tests` (8 files)

| File | Language | Layer | Symbols | Doc |
|------|----------|-------|---------|-----|
| `tests/test_declarative_parser.py` | py | testing | 33 | yes |
| `tests/test_profiles.py` | py | testing | 43 | yes |
| `tests/test_relationship_inference.py` | py | testing | 5 | yes |
| `tests/test_source_loader.py` | py | testing | 12 | yes |
| `tests/test_source_schema.py` | py | testing | 40 | yes |
| `tests/test_source_trial.py` | py | testing | 62 | yes |

### `tests/properties` (5 files)

| File | Language | Layer | Symbols | Doc |
|------|----------|-------|---------|-----|
| `tests/properties/test_contact_gate_properties.py` | py | testing | 2 | yes |
| `tests/properties/test_declarative_parser_properties.py` | py | testing | 2 | yes |
| `tests/properties/test_source_schema_properties.py` | py | testing | 2 | yes |
| `tests/properties/test_source_trial_properties.py` | py | testing | 1 | yes |
| `tests/properties/test_user_catalog_properties.py` | py | testing | 2 | yes |

### `.` (2 files)

| File | Language | Layer | Symbols | Doc |
|------|----------|-------|---------|-----|
| `estorides_cli_sources.py` | py | utility | 8 | yes |
| `estorides_web_sources.py` | py | presentation | 20 | yes |

*... and 3 more files in this community.*


## Key Symbols

- `_registry` (function, `estorides_cli_sources.py:64`) `def _registry()`
- `_print_issues` (function, `estorides_cli_sources.py:70`) `def _print_issues(where, issues)`
- `cmd_list` (function, `estorides_cli_sources.py:75`) `def cmd_list(args)`
- `cmd_validate` (function, `estorides_cli_sources.py:87`) `def cmd_validate(args)` - Problems of the files given, or of the whole catalog.
- `cmd_new` (function, `estorides_cli_sources.py:111`) `def cmd_new(args)`
- `_find` (function, `estorides_cli_sources.py:135`) `def _find(registry, name)` - A source by name, or the one inside a file.
- `cmd_test` (function, `estorides_cli_sources.py:151`) `def cmd_test(args)`
- `add_parsers` (function, `estorides_cli_sources.py:181`) `def add_parsers(sub)` - Attach the ``source`` command tree to the main parser.
- `seed_scope` (function, `estorides_core/contact_gate.py:23`) `def seed_scope(seed)` - Scope covered by consent on `seed`, or None when it names no network.
- `ContactGrant` (class, `estorides_core/contact_gate.py:43`) `class ContactGrant` - What the operator allowed, and against which assets.
- `ceiling_for` (method, `estorides_core/contact_gate.py:49`) `def ceiling_for(self, target)` - Highest contact class permitted against `target`.
- `grant_for_seed` (function, `estorides_core/contact_gate.py:56`) `def grant_for_seed(seed, allowed)` - Grant active contact on `seed` and its subdomains when allowed.
- `grant_from_request` (function, `estorides_core/contact_gate.py:63`) `def grant_from_request(body, seed, lan_ceiling)` - Build the grant for a web run from its JSON body.
- `_bad` (function, `estorides_core/declarative_parser.py:55`) `def _bad(problem, fix)`
- `_split_attribute` (function, `estorides_core/declarative_parser.py:59`) `def _split_attribute(path)` - ``service/@name`` -> (``service``, ``name``).
- `_check_xpath` (function, `estorides_core/declarative_parser.py:65`) `def _check_xpath(path)`
- `ParseSpec` (class, `estorides_core/declarative_parser.py:73`) `class ParseSpec(BaseModel)` - The ``parse:`` block. Checks everything that can fail before running.
- `_belongs_to_the_format` (method, `estorides_core/declarative_parser.py:93`) `def _belongs_to_the_format(cls, value, info)`
- `_pattern` (method, `estorides_core/declarative_parser.py:102`) `def _pattern(cls, value, info)`
- `_each_path` (method, `estorides_core/declarative_parser.py:115`) `def _each_path(cls, value, info)`
- `_field_paths` (method, `estorides_core/declarative_parser.py:122`) `def _field_paths(cls, value, info)`
- `_text` (function, `estorides_core/declarative_parser.py:130`) `def _text(payload)`
- `_searches` (function, `estorides_core/declarative_parser.py:136`) `def _searches(pattern, lines)` - (line, match) pairs until the output or the time budget ends.
- `_lines` (function, `estorides_core/declarative_parser.py:154`) `def _lines(payload)`
- `_read_lines` (function, `estorides_core/declarative_parser.py:158`) `def _read_lines(spec, payload)`
- `_read_regex` (function, `estorides_core/declarative_parser.py:169`) `def _read_regex(spec, payload)`
- `_load_json` (function, `estorides_core/declarative_parser.py:174`) `def _load_json(text)` - JSON from a tool, also when log lines come before it. None if there is none.
- `_walk` (function, `estorides_core/declarative_parser.py:189`) `def _walk(node, path, key)` - (key, value) of everything a dotted path reaches.
- `_one_or_many` (function, `estorides_core/declarative_parser.py:207`) `def _one_or_many(values)`
- `_json_records` (function, `estorides_core/declarative_parser.py:212`) `def _json_records(spec, data)`

## Internal vs External Edges

- Internal resolved imports (EXTRACTED): 49
- Cross-boundary resolved imports (EXTRACTED): 87

## Connections

- [EXTRACTED] depends_on community 3 <-> 2 (strength 0.9): Extracted import edge crosses communities: estorides_cli.py imports estorides_cli_sources.py.
- [EXTRACTED] depends_on community 6 <-> 2 (strength 0.9): Extracted import edge crosses communities: estorides_cli_catalog.py imports estorides_core/contact_gate.py.
- [EXTRACTED] depends_on community 2 <-> 0 (strength 0.9): Extracted import edge crosses communities: estorides_cli_sources.py imports estorides_core/config.py.
- [EXTRACTED] depends_on community 2 <-> 8 (strength 0.9): Extracted import edge crosses communities: estorides_cli_sources.py imports estorides_core/validation.py.
- [EXTRACTED] depends_on community 2 <-> 9 (strength 0.9): Extracted import edge crosses communities: estorides_core/declarative_parser.py imports estorides_core/parsers.py.
- [EXTRACTED] depends_on community 2 <-> 5 (strength 0.9): Extracted import edge crosses communities: estorides_core/source_loader.py imports estorides_core/reliability_scoring.py.
- [EXTRACTED] depends_on community 1 <-> 2 (strength 0.9): Extracted import edge crosses communities: estorides_web.py imports estorides_core/contact_gate.py.

## Risks

- [cycle] `estorides_web.py` -> `estorides_web_sources.py` -> `estorides_web.py`
- [layer strict] `tests/test_profiles.py` (testing) -> `estorides_web.py` (presentation)
- [layer strict] `tests/test_source_trial.py` (testing) -> `estorides_web.py` (presentation)
- [layer strict] `tests/test_source_trial.py` (testing) -> `estorides_web_tools.py` (presentation)
- [layer strict] `tests/test_source_trial.py` (testing) -> `estorides_web.py` (presentation)
- [layer strict] `tests/test_user_catalog.py` (testing) -> `estorides_web.py` (presentation)

## Open Questions

- Can the cycle `estorides_web.py` -> `estorides_web_sources.py` be broken with an interface?
- What would break if the most connected file in estorides_core: source_schema changed?
- Should estorides_core: source_schema be split, given cohesion 0.39?

## Sources

- `estorides_cli_sources.py`
- `estorides_core/contact_gate.py`
- `estorides_core/declarative_parser.py`
- `estorides_core/profiles.py`
- `estorides_core/relationship_inference.py`
- `estorides_core/source_loader.py`
- `estorides_core/source_schema.py`
- `estorides_core/source_trial.py`
- `estorides_core/user_catalog.py`
- `estorides_web_sources.py`
- `tests/properties/test_contact_gate_properties.py`
- `tests/properties/test_declarative_parser_properties.py`
- `tests/properties/test_source_schema_properties.py`
- `tests/properties/test_source_trial_properties.py`
- `tests/properties/test_user_catalog_properties.py`
- `tests/test_declarative_parser.py`
- `tests/test_profiles.py`
- `tests/test_relationship_inference.py`
- `tests/test_source_loader.py`
- `tests/test_source_schema.py`
- *... and 3 more*
