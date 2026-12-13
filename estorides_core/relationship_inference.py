"""
estorides_core.relationship_inference
=====================================
Strategy registry for deriving higher-level knowledge-graph edges
from raw observations.

The orchestrator's old `_infer_relationships()` was a chain of
hard-coded `if src == "foo": ...` blocks — every new source that
wanted to contribute edges meant editing the central orchestrator.
This module replaces that with a registry: a `RelationshipInferer`
is a small callable that knows how to translate one observation
into graph edges, and the orchestrator walks the registry.

Add a new inferer by:
  1. Writing a function `def my_inferer(observation, query, kg) -> None`
  2. Decorating it with `@register_inferer("source_name")`

The orchestrator picks the right inferer by the observation's
`source` field, so the source name and inferer name must match.

An inferer is a NO-OP if the observation has nothing useful to
contribute (returns None), or raises a `ValueError` if the
observation is malformed in a way the orchestrator should log
and skip.
"""
from __future__ import annotations

import logging
import re
from collections.abc import Callable
from typing import Any, Protocol, runtime_checkable

log = logging.getLogger("estorides.inferers")

_CVE_RE = re.compile(r"CVE-\d{4}-\d{4,7}", re.IGNORECASE)
_MAC_RE = re.compile(r"([0-9A-Fa-f]{2}[:-]){5}[0-9A-Fa-f]{2}")


# ----------------------------------------------------------------- protocol
@runtime_checkable
class RelationshipInferer(Protocol):
    """Translate a single observation into one or more knowledge-graph edges.

    Args:
        observation: the structured observation dict produced by the
            orchestrator. Has keys: source, category, parsed, raw, meta.
        query: the user's original query string. Useful for edges that
            connect a finding back to the pivot (e.g. "domain X
            resolved to IP Y for query X").
        kg: the KnowledgeGraph to mutate. The inferer adds nodes and
            edges via the existing `add_relationship()` API.

    Returns:
        None. Side effects only: writes to the knowledge graph.
    """
    def __call__(
        self,
        observation: dict[str, Any],
        query: str,
        kg: Any,
    ) -> None: ...


# ----------------------------------------------------------------- registry
INFERERS: dict[str, RelationshipInferer] = {}


def register_inferer(source_name: str) -> Callable[[RelationshipInferer], RelationshipInferer]:
    """Decorator: register `func` as the inferer for `source_name`.

    Re-registration is a debug log + overwrite; the orchestrator picks
    the LAST registered inferer for a given source name, so a test
    can monkey-patch an inferer without monkey-patching the source.
    """
    def deco(func: RelationshipInferer) -> RelationshipInferer:
        if source_name in INFERERS:
            log.debug("re-registering inferer for source %r", source_name)
        INFERERS[source_name] = func
        return func
    return deco


Link = tuple[str, str, str, str, str]  # type, value, relation, type, value
_MAX_LINKS = 500


def _values(record: dict[str, Any], *keys: str) -> list[str]:
    found = []
    for key in keys:
        value = record.get(key)
        for item in value if isinstance(value, list) else [value]:
            if isinstance(item, (str, int)) and not isinstance(item, bool) and str(item).strip():
                found.append(str(item).strip())
    return found


def record_links(parsed: Any) -> list[Link]:
    """What the named columns of a record say about its host: open ports,
    flaws and hardware address. This is what a `parse:` source gets without
    any code."""
    links: dict[Link, None] = {}
    for record in parsed if isinstance(parsed, list) else [parsed]:
        if not isinstance(record, dict):
            continue
        hosts = [(kind, value) for kind in ("ipv4", "ipv6", "domain") for value in _values(record, kind)]
        if not hosts:
            continue
        kind, host = hosts[0]
        for port in _values(record, "port", "ports"):
            if port.isascii() and port.isdigit() and 0 < int(port[:6]) < 65536:
                links[(kind, host, "exposes_port", "port", str(int(port)))] = None
        for cve in _values(record, "cve", "cves"):
            if _CVE_RE.fullmatch(cve):
                links[(kind, host, "has_cve", "cve", cve.upper())] = None
        for mac in _values(record, "mac"):
            if _MAC_RE.fullmatch(mac) and set(mac) - set("0:-"):
                links[(kind, host, "has_mac", "mac", mac.lower())] = None
        if len(links) >= _MAX_LINKS:
            break
    return list(links)[:_MAX_LINKS]


def infer_relationship(
    observation: dict[str, Any],
    query: str,
    kg: Any,
) -> bool:
    """Dispatch an observation to its inferer (if any).

    Returns True if an inferer ran, False otherwise. An inferer that
    raises is logged at WARNING and returns False; the orchestrator
    keeps going so one bad source doesn't poison the whole run.
    """
    src = observation.get("source", "")
    fn = INFERERS.get(src)
    if fn is None:
        links = record_links(observation.get("parsed"))
        for link in links:
            kg.add_relationship(*link, source=src)
        return bool(links)
    try:
        fn(observation, query, kg)
    except Exception as e:
        log.warning("inferer for source %r failed: %s", src, e)
        return False
    return True


# ----------------------------------------------------------------- builtins
@register_inferer("dns_google")
@register_inferer("dns_cloudflare")
def _infer_dns(observation: dict[str, Any], query: str, kg: Any) -> None:
    parsed = observation.get("parsed") or {}
    records = parsed.get("records") or {}
    for ip in records.get("1", []):
        kg.add_relationship("domain", query.lower(), "resolves_to",
                             "ipv4", ip, source=observation["source"])


@register_inferer("crt_sh_certificates")
def _infer_crtsh(observation: dict[str, Any], query: str, kg: Any) -> None:
    parsed = observation.get("parsed") or {}
    for sub in (parsed.get("subdomains") or [])[:30]:
        kg.add_relationship("domain", query.lower(), "has_subdomain",
                             "domain", sub, source=observation["source"])


@register_inferer("shodan_internetdb")
def _infer_shodan(observation: dict[str, Any], query: str, kg: Any) -> None:
    parsed = observation.get("parsed") or {}
    ip = parsed.get("ip")
    if not ip:
        return
    for cve in parsed.get("cves", [])[:30]:
        kg.add_relationship("ipv4", ip, "has_cve", "cve", cve, source=observation["source"])
    for port in parsed.get("ports", []):
        kg.add_relationship("ipv4", ip, "exposes_port", "port", str(port), source=observation["source"])


@register_inferer("greynoise_community")
def _infer_greynoise(observation: dict[str, Any], query: str, kg: Any) -> None:
    parsed = observation.get("parsed") or {}
    ip = parsed.get("ip")
    if ip and parsed.get("classification"):
        kg.add_relationship("ipv4", ip, "classified_as", "classification",
                             parsed["classification"], source=observation["source"])


@register_inferer("abuseipdb_check")
def _infer_abuseipdb(observation: dict[str, Any], query: str, kg: Any) -> None:
    parsed = observation.get("parsed") or {}
    ip = parsed.get("ip")
    if ip and parsed.get("abuseConfidenceScore") is not None:
        kg.add_relationship("ipv4", ip, "abuse_score", "score",
                             str(parsed["abuseConfidenceScore"]), source=observation["source"])


@register_inferer("hackertarget_whois")
def _infer_whois(observation: dict[str, Any], query: str, kg: Any) -> None:
    whois = observation.get("parsed") or {}
    if not isinstance(whois, dict):
        return
    for key, val in whois.items():
        if key.lower() in ("registrant email", "admin email", "tech email") and val:
            kg.add_relationship("domain", query.lower(), "registered_with_email",
                                 "email", val, source=observation["source"])


@register_inferer("urlscan_public")
def _infer_urlscan(observation: dict[str, Any], query: str, kg: Any) -> None:
    parsed = observation.get("parsed") or {}
    for r in (parsed.get("results") or [])[:10]:
        for tech in (r.get("technologies") or []):
            if tech:
                kg.add_relationship("domain", r.get("domain") or query.lower(),
                                     "uses_technology", "technology", tech,
                                     source=observation["source"])


@register_inferer("phonebook_email")
@register_inferer("phonebook_domain")
def _infer_phonebook(observation: dict[str, Any], query: str, kg: Any) -> None:
    parsed = observation.get("parsed") or {}
    for r in (parsed.get("results") or [])[:30]:
        email = r.get("email") or r.get("domain")
        if r.get("name") and email:
            kind = "email" if "@" in str(email) else "domain"
            kg.add_relationship(kind, str(email), "associated_with_person",
                                 "person", r["name"], source=observation["source"])


@register_inferer("ipapi_free")
def _infer_ipapi(observation: dict[str, Any], query: str, kg: Any) -> None:
    parsed = observation.get("parsed") or {}
    ip = parsed.get("ip")
    if ip and parsed.get("country"):
        kg.add_relationship("ipv4", ip, "located_in", "country",
                             parsed["country"], source=observation["source"])


@register_inferer("alienvault_otx")
def _infer_otx(observation: dict[str, Any], query: str, kg: Any) -> None:
    parsed = observation.get("parsed") or {}
    for p in (parsed.get("pulses") or [])[:20]:
        adv = p.get("adversary")
        if adv:
            kg.add_relationship("indicator", query, "linked_to_threat_actor",
                                 "threat_actor", adv, source=observation["source"])
        for attack_id in (p.get("attack_ids") or []):
            kg.add_relationship("indicator", query, "mapped_to_technique",
                                 "mitre_technique", attack_id, source=observation["source"])


@register_inferer("nvd_cve")
def _infer_nvd(observation: dict[str, Any], query: str, kg: Any) -> None:
    parsed = observation.get("parsed") or {}
    for item in (parsed.get("items") or [])[:20]:
        cve = item.get("cve")
        if cve:
            kg.add_relationship("indicator", query, "matches_cve",
                                 "cve", cve, source=observation["source"])
