"""
estorides_core.contact_gate
===========================
Consent and scope for sources that touch the target (`contact: active`).

The seed the operator typed defines what their consent covers. A pivot that
wanders off to a third party keeps running, but only with sources that never
connect to that third party. Pure, fail-closed: see ``spec/contact_gate.md``.
"""
from __future__ import annotations

import ipaddress
import re
from dataclasses import dataclass
from typing import Any

from .config import CONTACT_ACTIVE, CONTACT_BROKER
from .scope import IN_SCOPE, CidrRule, ScopeMatcher, ScopeRule, WildcardRule, normalise_asset

_HOST_RE = re.compile(r"(?:[a-z0-9_](?:[a-z0-9_-]{0,61}[a-z0-9_])?\.)+[a-z0-9-]{2,63}")


def seed_scope(seed: str) -> ScopeMatcher | None:
    """Scope covered by consent on `seed`, or None when it names no network.

    Rules are built directly instead of through ``scope.parse_rule`` so a
    seed can never be read as a regex or wildcard rule."""
    text = seed.strip()
    host = normalise_asset(text)
    rule: ScopeRule | None = None
    for candidate in (text, host):
        try:
            rule = CidrRule(ipaddress.ip_network(candidate, strict=False))
            break
        except ValueError:
            continue
    if rule is None and _HOST_RE.fullmatch(host):
        rule = WildcardRule(host)
    return ScopeMatcher([rule]) if rule is not None else None


@dataclass(frozen=True)
class ContactGrant:
    """What the operator allowed, and against which assets."""

    active: bool = False
    scope: ScopeMatcher | None = None

    def ceiling_for(self, target: str) -> str:
        """Highest contact class permitted against `target`."""
        if self.active and self.scope is not None and self.scope.classify(target) == IN_SCOPE:
            return CONTACT_ACTIVE
        return CONTACT_BROKER


def grant_for_seed(seed: str, allowed: object) -> ContactGrant:
    """Grant active contact on `seed` and its subdomains when allowed."""
    if allowed is not True:
        return ContactGrant()
    return ContactGrant(active=True, scope=seed_scope(seed))


def grant_from_request(
    body: Any, seed: str, lan_ceiling: str | None = None,
) -> ContactGrant:
    """Build the grant for a web run from its JSON body.

    For LAN runs `lan_ceiling` (decided by the LAN triple gate) replaces the
    body flag, so consenting to one gate never opens the other."""
    if lan_ceiling is not None:
        return grant_for_seed(seed, lan_ceiling == CONTACT_ACTIVE)
    consent = body.get("active_consent") if isinstance(body, dict) else None
    return grant_for_seed(seed, consent)
