"""Public Chilean plate publication lookup (PatentesChile public data).

``https://patenteschile.cl/p/<prefix>.json`` is the same static JSON the
site's own search uses for the Registro Civil proactive-transparency
publication. It has no key and no owner data; the query is filtered here
so only the requested plate reaches the graph. See ``spec/plate_osint.md``.
"""
from __future__ import annotations

import re
from typing import Any

from .plate import parse_plate

PUBLICATION_SOURCE: dict[str, Any] = {
    "name": "patenteschile_publicacion",
    "category": "22. Vehicles",
    "description": "Patentes Chile — Registro Civil current publication by plate (keyless)",
    "parser": "vehicle",
    "applies_to": ["plate"],
    "requires_key": False,
    "contact": "none",
    "tool": {},
}

_CL_PLATE_RE = re.compile(
    r"^(?:[A-Z]{4}\d{2}|[A-Z]{2}\d{4}|[A-Z]{3}\d{3}|[A-Z]{2}\d{3}|[A-Z]{3}\d{2})$",
    re.ASCII,
)
_PREFIX_RE = re.compile(r"^[A-Z0-9]{3}$", re.ASCII)
_BASE_URL = "https://patenteschile.cl/p/"


def _clean(plate: str) -> str:
    info = parse_plate(plate)
    if info is not None:
        return info.normalized
    return re.sub(r"[\s.\-]+", "", str(plate or "").strip().upper())


def publication_key(plate: str) -> str | None:
    """Official publication key for a Chilean plate (motorcycle padding)."""
    p = _clean(plate)
    if not _CL_PLATE_RE.fullmatch(p):
        return None
    if re.fullmatch(r"[A-Z]{3}\d{2}", p, re.ASCII):
        p = p[:3] + "0" + p[3:]
    elif re.fullmatch(r"[A-Z]{2}\d{3}", p, re.ASCII):
        p = p[:2] + "0" + p[2:]
    return p


def publication_url(plate: str) -> str | None:
    key = publication_key(plate)
    if key is None:
        return None
    prefix = key[:3]
    if not _PREFIX_RE.fullmatch(prefix):
        return None
    return f"{_BASE_URL}{prefix}.json"


def _at(values: Any, index: Any) -> str:
    if not isinstance(values, list) or not isinstance(index, int) or isinstance(index, bool):
        return ""
    if index < 0 or index >= len(values):
        return ""
    value = values[index]
    return str(value)[:200] if isinstance(value, (str, int, float)) else ""


def parse_publication(data: Any, plate: str, key: str) -> dict[str, Any]:
    """Filter one plate out of a ``/p/<prefix>.json`` payload."""
    source_plate = _clean(plate)
    result: dict[str, Any] = {"plate": source_plate, "plate_key": key}
    if not isinstance(data, dict):
        return {**result, "found": False}
    result["corte"] = str(data.get("c") or "")[:80]
    records = data.get("r")
    entry = records.get(key) if isinstance(records, dict) else None
    if not isinstance(entry, list) or len(entry) < 5:
        return {**result, "found": False}
    result.update({
        "found": True,
        "tipo": _at(data.get("t"), entry[0]),
        "marca": _at(data.get("m"), entry[1]),
        "modelo": _at([entry[2]], 0),
        "anio": _at([entry[3]], 0),
        "primera": _at([entry[4]], 0),
    })
    return {k: v for k, v in result.items() if v != "" or k in ("modelo", "anio", "primera")}


async def fetch_publication(client: Any, plate: str) -> tuple[dict[str, Any], Any, Any, dict[str, Any]] | None:
    """Fetch and filter the public publication JSON for a Chilean plate."""
    key = publication_key(plate)
    url = publication_url(plate)
    if key is None or url is None:
        return None
    source = dict(PUBLICATION_SOURCE)
    data, meta = await client.fetch(
        "GET", url,
        headers={"User-Agent": "Estorides/1.0", "Accept": "application/json"},
        use_cache=True,
    )
    meta = {"source": source["name"], "page": 1, **meta}
    if meta.get("error"):
        return source, None, None, meta
    parsed = parse_publication(data, plate, key)
    return source, parsed, data, meta
