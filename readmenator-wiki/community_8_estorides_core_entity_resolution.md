# estorides_core: entity_resolution

*Community 8 | 14 files | cohesion 0.39*

## Definition

This community groups 14 file(s) rooted at `estorides_core` with dominant language py (cohesion 0.39). Central symbols: `CanonicalEntity`, `Entity`, `EntityResolver`, `EntityStore`, `IdentityStore`, `MatchScore`, `PlateInfo`, `Query`. Core file: `tests/test_tool_runner.py` (70 symbols). Documented purpose: estorides_core.entity_extraction.

## Files

| File | Language | Layer | Symbols | Doc |
|------|----------|-------|---------|-----|
| `estorides_core/entity_extraction.py` | py | business_logic | 23 | yes |
| `estorides_core/entity_resolution.py` | py | business_logic | 39 | yes |
| `estorides_core/entity_store.py` | py | business_logic | 5 | yes |
| `estorides_core/plate.py` | py | utility | 9 | yes |
| `estorides_core/plate_web.py` | py | utility | 6 | yes |
| `estorides_core/transliteration.py` | py | utility | 4 | yes |
| `estorides_core/validation.py` | py | utility | 6 | yes |
| `tests/properties/test_plate_osint_properties.py` | py | testing | 2 | yes |
| `tests/test_entity_extraction.py` | py | testing | 8 | yes |
| `tests/test_entity_resolution.py` | py | testing | 68 | yes |
| `tests/test_plate_osint.py` | py | testing | 30 | yes |
| `tests/test_query_intent.py` | py | testing | 8 | yes |
| `tests/test_source_routing.py` | py | testing | 8 | yes |
| `tests/test_tool_runner.py` | py | testing | 70 | yes |

## Key Symbols

- `Entity` (class, `estorides_core/entity_extraction.py:25`) `class Entity`
- `to_dict` (method, `estorides_core/entity_extraction.py:37`) `def to_dict(self)`
- `_looks_like_phone` (function, `estorides_core/entity_extraction.py:54`) `def _looks_like_phone(query)` - True for E.164-ish numbers with 7-15 digits (never hashes or addresses).
- `normalize_query` (function, `estorides_core/entity_extraction.py:62`) `def normalize_query(query)` - Return the routing form of raw operator input.
- `coordinates` (function, `estorides_core/entity_extraction.py:111`) `def coordinates(text)` - Latitude and longitude of a point such as `48.8584, 2.2945`.
- `_is_network` (function, `estorides_core/entity_extraction.py:119`) `def _is_network(text)` - True for an address with a prefix length, such as 192.168.1.0/24.
- `detect_query_type` (function, `estorides_core/entity_extraction.py:130`) `def detect_query_type(query)` - Return the detected type of a free-form query.
- `_is_valid_domain` (function, `estorides_core/entity_extraction.py:169`) `def _is_valid_domain(candidate)`
- `_context` (function, `estorides_core/entity_extraction.py:182`) `def _context(text, start, end, window)`
- `extract_from_text` (function, `estorides_core/entity_extraction.py:188`) `def extract_from_text(text, source)` - Find every recognised entity in a raw text blob.
- `_ip_in_textual_context` (function, `estorides_core/entity_extraction.py:242`) `def _ip_in_textual_context(text, idx)` - Heuristic: only count a numeric match as an IP if it isn't part of a
- `extract_from_json` (function, `estorides_core/entity_extraction.py:252`) `def extract_from_json(payload, source)` - Pull entities out of a JSON-like structure.
- `_clean_scalar` (function, `estorides_core/entity_extraction.py:332`) `def _clean_scalar(value)` - Return a stripped string for a scalar leaf, or None for non-scalars.
- `_looks_like_person` (function, `estorides_core/entity_extraction.py:342`) `def _looks_like_person(value)` - True when a value reads like a human name (has a space, mostly letters).
- `_looks_like_username` (function, `estorides_core/entity_extraction.py:353`) `def _looks_like_username(value)` - True when a value reads like a handle (no spaces, handle charset).
- `_classify_keyed_value` (function, `estorides_core/entity_extraction.py:360`) `def _classify_keyed_value(key, value)` - Map a (key, scalar value) pair to a human-selector entity type, or None.
- `extract_structured` (function, `estorides_core/entity_extraction.py:386`) `def extract_structured(payload, source)` - Extract human selectors (email, username, person, org, phone) by key.
- `visit` (function, `estorides_core/entity_extraction.py:400`) `def visit(node, key)`
- `merge` (function, `estorides_core/entity_extraction.py:443`) `def merge()` - Deduplicate by (type, value) and merge sources / contexts.
- `_fuzzy_cluster` (function, `estorides_core/entity_extraction.py:536`) `def _fuzzy_cluster(entities)` - Group entities of the same type by string similarity and merge.
- `find` (function, `estorides_core/entity_extraction.py:559`) `def find(x, parent)`
- `union` (function, `estorides_core/entity_extraction.py:565`) `def union(a, b, parent)`
- `norm` (function, `estorides_core/entity_extraction.py:570`) `def norm(v)`
- `jaro` (function, `estorides_core/entity_resolution.py:86`) `def jaro(s1, s2)` - Return the Jaro similarity of two strings in ``[0, 1]``.
- `jaro_winkler` (function, `estorides_core/entity_resolution.py:129`) `def jaro_winkler(s1, s2, prefix_weight)` - Jaro-Winkler similarity: Jaro with a shared-prefix bonus.
- `_soundex` (function, `estorides_core/entity_resolution.py:149`) `def _soundex(token)` - Return a 4-character Soundex code for a Latin token.
- `_normalize_domain` (function, `estorides_core/entity_resolution.py:181`) `def _normalize_domain(value)`
- `_normalize_name` (function, `estorides_core/entity_resolution.py:190`) `def _normalize_name(value)` - Order-independent transliterated key for persons and orgs.
- `normalize_value` (function, `estorides_core/entity_resolution.py:209`) `def normalize_value(etype, value)` - Return the canonical normalised form of an entity value.
- `canonical_id` (function, `estorides_core/entity_resolution.py:253`) `def canonical_id(etype, normalized)` - Stable, content-addressed id for a normalised entity.

## Internal vs External Edges

- Internal resolved imports (EXTRACTED): 25
- Cross-boundary resolved imports (EXTRACTED): 40

## Connections

- [EXTRACTED] depends_on community 3 <-> 8 (strength 0.9): Extracted import edge crosses communities: estorides_cli.py imports estorides_core/validation.py.
- [EXTRACTED] depends_on community 2 <-> 8 (strength 0.9): Extracted import edge crosses communities: estorides_cli_sources.py imports estorides_core/validation.py.
- [EXTRACTED] depends_on community 8 <-> 0 (strength 0.9): Extracted import edge crosses communities: estorides_core/entity_extraction.py imports estorides_core/config.py.
- [EXTRACTED] depends_on community 8 <-> 5 (strength 0.9): Extracted import edge crosses communities: estorides_core/entity_resolution.py imports estorides_core/ids.py.
- [EXTRACTED] depends_on community 6 <-> 8 (strength 0.9): Extracted import edge crosses communities: estorides_core/tool_runner.py imports estorides_core/entity_extraction.py.

## Risks

- No scoped security, taint, cycle, or layer risks.

## Open Questions

- What would break if the most connected file in estorides_core: entity_resolution changed?
- Should estorides_core: entity_resolution be split, given cohesion 0.39?

## Sources

- `estorides_core/entity_extraction.py`
- `estorides_core/entity_resolution.py`
- `estorides_core/entity_store.py`
- `estorides_core/plate.py`
- `estorides_core/plate_web.py`
- `estorides_core/transliteration.py`
- `estorides_core/validation.py`
- `tests/properties/test_plate_osint_properties.py`
- `tests/test_entity_extraction.py`
- `tests/test_entity_resolution.py`
- `tests/test_plate_osint.py`
- `tests/test_query_intent.py`
- `tests/test_source_routing.py`
- `tests/test_tool_runner.py`
