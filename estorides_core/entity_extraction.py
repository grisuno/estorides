"""
estorides_core.entity_extraction
================================
Single source of truth for finding entities (IPs, domains, emails, CVEs,
crypto addresses, etc.) anywhere in any JSON / text response.

This is the function that turns a wall of OSINT JSON into nodes
the knowledge graph can wire up.
"""
from __future__ import annotations

import ipaddress
import json
import logging
import re
from collections.abc import Iterable
from dataclasses import asdict, dataclass, field
from typing import Any

from .config import DOMAIN_BLACKLIST, ENTITY_MAX_PER_TYPE, ENTITY_MAX_SCAN_CHARS, ENTITY_REGEX
from .plate import parse_plate


@dataclass
class Entity:
    type: str
    value: str
    source: str                # the OSINT source that produced it
    context: str = ""          # ~80 chars of surrounding text
    confidence: float = 1.0
    attributes: dict[str, Any] = field(default_factory=dict)
    # New field: a list of source names that have observed this entity.
    # Populated by `merge()` to make "seen in N places" a first-class
    # property of the entity instead of a hidden side-channel.
    sources: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


# Pre-compile every pattern once.
log = logging.getLogger("estorides.entity_extraction")

_COMPILED: dict[str, re.Pattern[str]] = {
    name: re.compile(pat) for name, pat in ENTITY_REGEX.items()
}


_PHONE_RE: re.Pattern[str] = re.compile(r"^\+?[0-9][0-9()\s.\-]{5,20}[0-9]$")
_MAC_RE: re.Pattern[str] = re.compile(r"^([0-9A-Fa-f]{2}[:-]){5}[0-9A-Fa-f]{2}$")
_HANDLE_RE: re.Pattern[str] = re.compile(r"^@[A-Za-z0-9][A-Za-z0-9._-]{0,38}$")


def _looks_like_phone(query: str) -> bool:
    """True for E.164-ish numbers with 7-15 digits (never hashes or addresses)."""
    if not _PHONE_RE.match(query) or _COMPILED["ipv4"].fullmatch(query):
        return False
    digits = re.sub(r"\D", "", query)
    return 7 <= len(digits) <= 15


def normalize_query(query: str) -> str:
    """Return the routing form of raw operator input.

    URLs reduce to their lowercased host (userinfo, port, path, query
    and fragment stripped); `@handles` reduce to the bare handle;
    everything else is trimmed verbatim.
    """
    q = (query or "").strip()
    if not q:
        return ""
    if _HANDLE_RE.match(q):
        return q[1:]
    low = q.lower()
    if low.startswith("http://") or low.startswith("https://"):
        try:
            from urllib.parse import urlsplit

            host = urlsplit(q if "://" in q else f"//{q}").hostname or ""
            return host.lower().strip(".")
        except ValueError:
            return q
    plate = parse_plate(q)
    if plate is not None:
        return plate.normalized
    return q


# Type detection of a free-form query — used to auto-skip sources that
# cannot meaningfully process the target. This is the difference between
# "national state level" and "fire 90 sources blindly".
_QUERY_TYPE_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("ipv4", re.compile(r"^(?:\d{1,3}\.){3}\d{1,3}$")),
    ("ipv6", re.compile(r"^[0-9a-fA-F:]+::?[\w:]+$")),
    ("url", re.compile(r"^https?://", re.IGNORECASE)),
    ("email", re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")),
    ("btc_address", re.compile(r"^(?:[13][a-km-zA-HJ-NP-Z1-9]{25,34}|bc1[ac-hj-np-z02-9]{11,71})$", re.IGNORECASE)),
    ("eth_address", re.compile(r"^0x[a-fA-F0-9]{40}$")),
    ("md5", re.compile(r"^[a-fA-F0-9]{32}$")),
    ("sha1", re.compile(r"^[a-fA-F0-9]{40}$")),
    ("sha256", re.compile(r"^[a-fA-F0-9]{64}$")),
    ("cve", re.compile(r"^CVE-\d{4}-\d{4,7}$", re.IGNORECASE)),
    ("asn", re.compile(r"^AS\d+$", re.IGNORECASE)),
    ("user_agent", re.compile(r"^Mozilla/\d", re.IGNORECASE)),
]


_COORDINATES_RE: re.Pattern[str] = re.compile(r"([+-]?[0-9]{1,2}\.[0-9]{1,15})\s*,\s*([+-]?[0-9]{1,3}\.[0-9]{1,15})")


def coordinates(text: str) -> tuple[str, str] | None:
    """Latitude and longitude of a point such as `48.8584, 2.2945`."""
    match = _COORDINATES_RE.fullmatch(text.strip())
    if match is None or abs(float(match[1])) > 90 or abs(float(match[2])) > 180:
        return None
    return match[1].lstrip("+"), match[2].lstrip("+")


def _is_network(text: str) -> bool:
    """True for an address with a prefix length, such as 192.168.1.0/24."""
    if "/" not in text:
        return False
    try:
        ipaddress.ip_network(text, strict=False)
    except ValueError:
        return False
    return text.rpartition("/")[2].isdecimal()


def detect_query_type(query: str) -> str:
    """Return the detected type of a free-form query.

    Falls back to 'domain' for anything that looks like a hostname
    (contains a dot, no spaces), and to 'keyword' for everything else."""
    q = (query or "").strip()
    if not q:
        return "empty"
    if _HANDLE_RE.match(q):
        return "username"
    if _MAC_RE.match(q):
        return "mac"
    if coordinates(q):
        return "coordinates"
    if _looks_like_phone(q):
        return "phone"
    if parse_plate(q) is not None:
        return "plate"
    for type_name, pat in _QUERY_TYPE_PATTERNS:
        if pat.match(q):
            return type_name
    if " " in q:
        return "keyword"
    if _is_network(q):
        return "cidr"
    if "." in q:
        return "domain"
    return "username"


_VALID_DOMAIN_RE: re.Pattern[str] = re.compile(r"^[a-z0-9-]+(\.[a-z0-9-]+)+$")


# File endings that are no top-level domain: `Node.js`, `index.html`.
_FILE_ENDINGS: frozenset[str] = frozenset(
    "asp aspx conf css dll doc docx exe gif htm html ini jpeg jpg js json jsp log pdf php png svg txt "
    "xml yaml yml".split())


def _is_valid_domain(candidate: str) -> bool:
    cand = candidate.lower().rstrip(".")
    if cand in DOMAIN_BLACKLIST:
        return False
    # all-numeric labels with one dot = IPv4 misfire
    parts = cand.split(".")
    if len(parts) == 2 and all(p.isdigit() for p in parts):
        return False
    if parts[-1] in _FILE_ENDINGS or not _VALID_DOMAIN_RE.match(cand):
        return False
    return True


def _context(text: str, start: int, end: int, window: int = 40) -> str:
    a = max(0, start - window)
    b = min(len(text), end + window)
    return text[a:b].replace("\n", " ").strip()


def extract_from_text(
    text: str,
    source: str,
    *,
    types: list[str] | None = None,
) -> list[Entity]:
    """Find every recognised entity in a raw text blob.

    `types` optionally restricts which kinds of entity to look for.
    """
    if not text:
        return []
    # Hard cap on how much text any single pattern scans. A 5 MB crt.sh dump
    # multiplied by 17 patterns plus per-match validation is what used to pin a
    # core for ~80 seconds; truncation makes the stage bounded and predictable.
    if len(text) > ENTITY_MAX_SCAN_CHARS:
        text = text[:ENTITY_MAX_SCAN_CHARS]
    out: list[Entity] = []
    # `types=None` means "all patterns"; an explicit empty list means
    # "extract nothing" (passing `[]` must not silently scan everything).
    active = list(_COMPILED.keys()) if types is None else list(types)
    seen: set[tuple[str, str]] = set()

    for ent_type in active:
        pat = _COMPILED.get(ent_type)
        if pat is None:
            continue
        kept = 0
        for m in pat.finditer(text):
            if kept >= ENTITY_MAX_PER_TYPE:
                break
            raw = m.group(0)
            if ent_type == "domain" and not _is_valid_domain(raw):
                continue
            if ent_type in ("ipv4", "ipv6") and not _ip_in_textual_context(text, m.start()):
                # avoid matching version numbers and timestamps
                continue
            key = (ent_type, raw.lower())
            if key in seen:
                continue
            seen.add(key)
            kept += 1
            out.append(
                Entity(
                    type=ent_type,
                    value=raw,
                    source=source,
                    context=_context(text, m.start(), m.end()),
                    sources=[source],
                )
            )
    return out


def _ip_in_textual_context(text: str, idx: int) -> bool:
    """Heuristic: only count a numeric match as an IP if it isn't part of a
    version number or timestamp (preceded/followed by `version`, `v`, or `:`)."""
    before = text[max(0, idx - 12):idx]
    after = text[idx:idx + 32]
    bad_before = re.search(r"v(?:ersion)?[\s=:_-]?$", before, re.IGNORECASE)
    bad_after = re.match(r"^\d{1,2}:\d{2}:\d{2}", after)  # timestamp
    return not (bad_before or bad_after)


def extract_from_json(
    payload: Any,
    source: str,
    *,
    types: list[str] | None = None,
) -> list[Entity]:
    """Pull entities out of a JSON-like structure.

    Earlier this recursed into every string and ran all patterns on each one,
    so a response with thousands of entries (crt.sh subdomains, wayback URLs)
    triggered hundreds of thousands of regex passes. We now flatten the payload
    to a single capped string and scan it once; entities span keys and values
    just as well, and the cost is bounded by `extract_from_text`."""
    if payload is None:
        return []
    if isinstance(payload, (int, float, bool)):
        return []
    if isinstance(payload, str):
        text = payload
    else:
        try:
            text = json.dumps(payload, ensure_ascii=False, default=str)
        except (TypeError, ValueError):
            text = str(payload)
    return extract_from_text(text, source, types=types)


# ---------------------------------------------------------------------------
# Structured (key-aware) extraction of human selectors.
#
# Regex over flattened text reliably finds emails but cannot find usernames
# or person names — those have no lexical signature. The signal lives in the
# *key* a value sits under (a GitHub login, a Reddit author, a profile's
# real name). These curated maps turn well-known keys into typed selectors
# so an investigation has people to pivot on, not just infrastructure.
# Keys are matched case-insensitively against the leaf key of each path.
# ---------------------------------------------------------------------------
_EMAIL_KEYS = frozenset({
    "email", "mail", "email_address", "e_mail", "contact_email", "emailaddress",
    "correo", "correo_electronico", "correo_electrónico",
})
_USERNAME_KEYS = frozenset({
    "login", "username", "user_name", "screen_name", "handle", "nick", "nickname",
    "account", "slug", "user_login", "uid", "user_id",
})
_PERSON_KEYS = frozenset({
    "full_name", "real_name", "display_name", "fullname", "displayname",
    "given_name", "family_name", "person", "contact_name",
    "propietario", "titular", "nombre", "nombre_completo",
})
# Keys that may carry either a handle or a real name; disambiguated by shape
# (a value with an internal space is treated as a person, else a username).
_AMBIGUOUS_PERSON_KEYS = frozenset({"name", "author", "owner", "creator", "reporter", "maintainer"})
_PHONE_KEYS = frozenset({
    "phone", "tel", "telephone", "mobile", "phone_number", "msisdn", "cell",
    "telefono", "teléfono", "celular", "movil", "móvil", "fono", "whatsapp",
})
_ORG_KEYS = frozenset({
    "org", "organization", "organisation", "company", "employer", "org_name",
    "affiliation", "company_name", "razon_social", "razón_social", "empresa",
})
_PLATE_KEYS = frozenset({
    "plate", "patente", "ppu", "license_plate", "licence_plate",
    "plate_number", "matricula", "matrícula", "placa", "numero_patente",
    "número_patente",
})

_USERNAME_RE: re.Pattern[str] = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{1,38}$")
_PERSON_RE: re.Pattern[str] = re.compile(r"^[\w'\u2019.\- ]{3,80}$", re.UNICODE)
_EMAIL_VALUE_RE: re.Pattern[str] = re.compile(ENTITY_REGEX["email"])
_PHONE_VALUE_RE: re.Pattern[str] = re.compile(r"^\+?[0-9][0-9()\s.\-]{5,20}[0-9]$")
# Tokens that are structurally a key match but semantically worthless as a
# person/username (placeholders, anonymised authors, system accounts).
_SELECTOR_STOPWORDS = frozenset({
    "", "none", "null", "n/a", "na", "unknown", "anonymous", "anon", "admin",
    "root", "user", "test", "example", "deleted", "[deleted]", "bot", "system",
    "guest", "nobody", "default",
})


def _clean_scalar(value: Any) -> str | None:
    """Return a stripped string for a scalar leaf, or None for non-scalars."""
    if isinstance(value, str):
        v = value.strip()
        return v or None
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return str(value)
    return None


def _looks_like_person(value: str) -> bool:
    """True when a value reads like a human name (has a space, mostly letters)."""
    if value.lower() in _SELECTOR_STOPWORDS:
        return False
    if " " not in value:
        return False
    if "@" in value or "/" in value or "http" in value.lower():
        return False
    return bool(_PERSON_RE.match(value))


def _looks_like_username(value: str) -> bool:
    """True when a value reads like a handle (no spaces, handle charset)."""
    if value.lower() in _SELECTOR_STOPWORDS or value.isdigit():
        return False
    return bool(_USERNAME_RE.match(value))


def _classify_keyed_value(key: str, value: str) -> str | None:
    """Map a (key, scalar value) pair to a human-selector entity type, or None."""
    k = key.strip().lower()
    if k in _PLATE_KEYS:
        return "plate" if parse_plate(value) is not None else None
    if k in _EMAIL_KEYS or (("email" in k or "mail" in k or "correo" in k) and "@" in value):
        return "email" if _EMAIL_VALUE_RE.match(value) else None
    if k in _ORG_KEYS:
        return "org" if value.lower() not in _SELECTOR_STOPWORDS and len(value) >= 2 else None
    if k in _PHONE_KEYS:
        return "phone_e164" if _PHONE_VALUE_RE.match(value) else None
    if k in _PERSON_KEYS:
        return "person" if _looks_like_person(value) or _looks_like_username(value) else None
    if k in _USERNAME_KEYS:
        return "username" if _looks_like_username(value) else None
    if k in _AMBIGUOUS_PERSON_KEYS:
        if _looks_like_person(value):
            return "person"
        # A dotted token under a generic key is almost always a filename or
        # path (README.md, config.json), not a handle — reject it here even
        # though an explicit username key would accept dotted handles.
        if "." not in value and _looks_like_username(value):
            return "username"
    return None


def extract_structured(payload: Any, source: str) -> list[Entity]:
    """Extract human selectors (email, username, person, org, phone) by key.

    Walks the JSON structure and types values by the key they sit under,
    which is the only reliable way to recover usernames and person names
    (they have no lexical signature for a regex to catch). Bounded by
    `ENTITY_MAX_PER_TYPE` per type and a node-visit cap so a pathological
    response cannot turn this into a CPU stall."""
    out: list[Entity] = []
    seen: set[tuple[str, str]] = set()
    per_type: dict[str, int] = {}
    visits = 0
    max_visits = ENTITY_MAX_SCAN_CHARS  # reuse the scan budget as a node ceiling

    def visit(node: Any, key: str | None) -> None:
        nonlocal visits
        if visits >= max_visits:
            return
        visits += 1
        if isinstance(node, dict):
            for k, v in node.items():
                visit(v, k if isinstance(k, str) else None)
        elif isinstance(node, list):
            for item in node:
                visit(item, key)
        elif key is not None:
            scalar = _clean_scalar(node)
            if scalar is None or len(scalar) > 120:
                return
            ent_type = _classify_keyed_value(key, scalar)
            if ent_type is None:
                return
            if ent_type == "plate":
                info = parse_plate(scalar)
                if info is None:
                    return
                scalar = info.normalized
            dedup_key = (ent_type, scalar.lower())
            if dedup_key in seen:
                return
            if per_type.get(ent_type, 0) >= ENTITY_MAX_PER_TYPE:
                return
            seen.add(dedup_key)
            per_type[ent_type] = per_type.get(ent_type, 0) + 1
            out.append(Entity(
                type=ent_type, value=scalar, source=source,
                context=f"{key}={scalar}"[:120], sources=[source],
            ))

    try:
        visit(payload, None)
    except RecursionError:
        # Deeply nested hostile payload — return whatever we gathered.
        pass
    return out


def merge(*entity_lists: Iterable[Entity], fuzzy: bool = True) -> list[Entity]:
    """Deduplicate by (type, value) and merge sources / contexts.

    Two entities with the same (type, value) collapse into a single
    record. Their `sources` lists are unioned (preserving the first
    seen order), `context` is concatenated up to a 200-char window,
    and `confidence` is bumped by 0.1 for each extra observation
    (capped at 1.0) — a simple "corroboration bonus".

    The `sources` field is the canonical "all the places this was
    seen" record. The previous implementation stored it in a
    private attribute (`_src`) that was never serialised and broke
    `asdict()` (TypeError on `dataclasses.asdict` for non-dataclass
    attributes). This version is a real, declared field.

    v1.1: After exact-key dedup, run a second pass with
    `difflib.SequenceMatcher` to catch near-misses like
    `EvilCorp.com` vs `evil-corp.com`. Anything above the
    `FUZZY_THRESHOLD` ratio collapses into a single record.
    Returns the deduped list, with cluster groups available via
    `fuzzy_clusters` if the caller wants them.

    v1.4: pass ``fuzzy=False`` to do exact-key dedup only. The
    orchestrator does this when the canonical identity layer
    (`entity_resolution`) is active, so the resolver owns every fuzzy
    decision instead of inheriting a coarser difflib pre-merge that would,
    for example, silently fuse two distinct domain registrations the
    resolver intends to keep separate and merely *link*.
    """
    by_key: dict[tuple[str, str], Entity] = {}
    for lst in entity_lists:
        for e in lst:
            key = (e.type, e.value.lower())
            if key not in by_key:
                # Fresh entity: copy the source list so the original
                # isn't aliased into the deduped record.
                cloned_sources = list(e.sources) if e.sources else [e.source]
                by_key[key] = Entity(
                    type=e.type,
                    value=e.value,
                    source=e.source,
                    context=e.context,
                    confidence=e.confidence,
                    attributes=dict(e.attributes),
                    sources=cloned_sources,
                )
                continue

            cur = by_key[key]
            # Union the source names into the canonical sources list.
            new_seen = e.sources if e.sources else [e.source]
            for s in new_seen:
                if s not in cur.sources:
                    cur.sources.append(s)
            # Corroboration bonus: each duplicate observation nudges
            # confidence up by 0.1, capped at 1.0.
            cur.confidence = min(1.0, cur.confidence + 0.1)
            # Concatenate unique context snippets, capped at 200 chars.
            if e.context and e.context not in cur.context:
                combined = (cur.context + " | " + e.context).strip(" |")
                cur.context = combined[:200]

    # Cross-source observations are a "you can trust this" signal —
    # expose the source list as an attribute for consumers that
    # serialise via to_dict() and don't want to walk `sources`
    # themselves.
    for e in by_key.values():
        if len(e.sources) > 1:
            e.attributes["also_seen_in"] = list(e.sources)

    # ---- Fuzzy second pass (v1.1) ----
    # Group entities of the same type by close-string similarity
    # using stdlib difflib so we don't add a hard dep on rapidfuzz.
    # The threshold is conservative: catches `EvilCorp.com` vs
    # `evilcorp.com` (ratio = 1.0 case-insensitive) and
    # `EvilCorp.com` vs `evil-corp.com` (ratio ~ 0.92) but not
    # `evilcorp.com` vs `apple.com` (ratio ~ 0.42).
    out: list[Entity] = list(by_key.values())
    if fuzzy:
        try:
            out = _fuzzy_cluster(out)
        except Exception as exc:
            # Best effort: an exact-key dedup is still a valid result.
            log.debug("fuzzy merge skipped: %s", exc)
    return out


# v1.1 — fuzzy clustering threshold. 0.85 catches typos and
# hyphen/underscore variants without collapsing distinct
# organisations.
FUZZY_THRESHOLD: float = 0.85


def _fuzzy_cluster(entities: list[Entity]) -> list[Entity]:
    """Group entities of the same type by string similarity and merge.

    Uses `difflib.SequenceMatcher.ratio()`. We compare normalised
    (lowercased, hyphen-stripped) forms so `evil-corp.com` and
    `evilcorp.com` collide cleanly. Only domain / email / person /
    org types are eligible — IPs, hashes, and CVEs have exact
    semantics where fuzzy would be a bug, not a feature."""
    import difflib
    eligible_types = {"domain", "email", "person", "org"}
    by_type: dict[str, list[Entity]] = {}
    for e in entities:
        if e.type in eligible_types:
            by_type.setdefault(e.type, []).append(e)
    non_fuzzy = [e for e in entities if e.type not in eligible_types]

    merged: list[Entity] = []
    for _ent_type, items in by_type.items():
        # Union-find by ratio. `parent` is bound as a default arg so the
        # closure captures this iteration's dict rather than the loop cell
        # (the loop rebinds `parent` on every pass).
        parent: dict[int, int] = {i: i for i in range(len(items))}

        def find(x: int, parent: dict[int, int] = parent) -> int:
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        def union(a: int, b: int, parent: dict[int, int] = parent) -> None:
            ra, rb = find(a), find(b)
            if ra != rb:
                parent[ra] = rb

        def norm(v: str) -> str:
            return v.lower().replace("-", "").replace("_", "").replace(".", "")

        keys = [norm(e.value) for e in items]
        # O(n^2) is fine for the per-run entity list (cap ~hundreds).
        # The orchestrator's co-occurrence cap keeps each run small.
        n = len(keys)
        for i in range(n):
            for j in range(i + 1, n):
                if not keys[i] or not keys[j]:
                    continue
                r = difflib.SequenceMatcher(None, keys[i], keys[j]).ratio()
                if r >= FUZZY_THRESHOLD:
                    union(i, j)
        # Collapse by cluster.
        clusters: dict[int, list[int]] = {}
        for i in range(n):
            clusters.setdefault(find(i), []).append(i)
        for ids in clusters.values():
            if len(ids) == 1:
                merged.append(items[ids[0]])
                continue
            # Merge: keep the most-observed value as canonical, breaking
            # ties on the shortest spelling. Negating the source count is
            # essential — the previous `min(len(sources), ...)` picked the
            # *least*-observed variant as the canonical name.
            canon = min((items[i] for i in ids),
                        key=lambda e: (-len(e.sources), len(e.value)))
            seen_sources: list[str] = []
            for i in ids:
                for s in (items[i].sources or [items[i].source]):
                    if s not in seen_sources:
                        seen_sources.append(s)
            canon.sources = seen_sources
            canon.confidence = min(1.0, canon.confidence + 0.05 * (len(ids) - 1))
            # Record what got collapsed so the analyst can audit.
            merged_aliases = sorted({items[i].value for i in ids if items[i].value != canon.value})
            if merged_aliases:
                canon.attributes["fuzzy_aliases"] = merged_aliases
            merged.append(canon)
    return merged + non_fuzzy
