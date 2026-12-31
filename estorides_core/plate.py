"""Vehicle plate (patente) normalisation and multi-country detection.

Pure module: no I/O, no network, no code execution. See ``spec/plate_osint.md``.
"""
from __future__ import annotations

import re
from collections.abc import Mapping
from dataclasses import dataclass

__all__ = ["SUPPORTED_COUNTRIES", "PlateInfo", "detect_plate", "normalize_plate", "parse_plate"]

_MAX_INPUT = 64
_MAX_PLATE = 10
_SEPARATORS = re.compile(r"[\s.\-]+")
_EXPLICIT_RE = re.compile(r"^([A-Za-z]{2})(?::|=|-|\s+)(.+)$")
_PLATE_PREFIX_RE = re.compile(r"^plate\s*[:=]\s*", re.IGNORECASE)


def _rx(pattern: str) -> re.Pattern[str]:
    return re.compile(pattern, re.ASCII)


_FORMATS: Mapping[str, tuple[tuple[str, re.Pattern[str]], ...]] = {
    "CL": (
        ("cl_4l2d", _rx(r"[A-Z]{4}\d{2}")),
        ("cl_2l4d", _rx(r"[A-Z]{2}\d{4}")),
        ("cl_3l3d", _rx(r"[A-Z]{3}\d{3}")),
    ),
    "AR": (
        ("ar_mercosur", _rx(r"[A-Z]{2}\d{3}[A-Z]{2}")),
        ("ar_old", _rx(r"[A-Z]{3}\d{3}")),
    ),
    "BR": (
        ("br_mercosur", _rx(r"[A-Z]{3}\d[A-Z]\d{2}")),
        ("br_old", _rx(r"[A-Z]{3}\d{4}")),
    ),
    "MX": (
        ("mx_state", _rx(r"[A-Z]{3}\d{3}[A-Z]")),
        ("mx_new", _rx(r"[A-Z]{3}\d{4}")),
        ("mx_old", _rx(r"[A-Z]{3}\d{3}")),
    ),
    "CO": (
        ("co_private", _rx(r"[A-Z]{3}\d{3}")),
        ("co_moto", _rx(r"[A-Z]{3}\d{2}[A-Z]")),
    ),
    "PE": (
        ("pe_new", _rx(r"[A-Z]{3}\d{3}")),
        ("pe_old", _rx(r"[A-Z]{2}\d{4}")),
    ),
    "EC": (
        ("ec_vehicle", _rx(r"[A-Z]{3}\d{4}")),
        ("ec_moto", _rx(r"[A-Z]{2}\d{3}[A-Z]")),
    ),
    "UY": (
        ("uy_mercosur", _rx(r"[A-Z]{3}\d[A-Z]\d{2}")),
        ("uy_old", _rx(r"[A-Z]{3}\d{4}")),
    ),
    "PY": (
        ("py_vehicle", _rx(r"[A-Z]{3}\d{3}")),
        ("py_old", _rx(r"[A-Z]{3}\d{4}")),
    ),
    "BO": (
        ("bo_vehicle", _rx(r"[A-Z]{2}\d{5}")),
        ("bo_old", _rx(r"[A-Z]{3}\d{3}")),
    ),
    "VE": (
        ("ve_vehicle", _rx(r"[A-Z]{2}\d{3}[A-Z]{2}")),
        ("ve_old", _rx(r"[A-Z]{3}\d{2}[A-Z]")),
    ),
    "ES": (
        ("es_modern", _rx(r"\d{4}[A-Z]{3}")),
        ("es_old", _rx(r"[A-Z]{1,2}\d{4}[A-Z]{1,2}")),
    ),
    "FR": (("fr_siv", _rx(r"[A-Z]{2}\d{3}[A-Z]{2}")),),
    "IT": (("it_modern", _rx(r"[A-Z]{2}\d{3}[A-Z]{2}")),),
    "DE": (("de_plate", _rx(r"[A-Z]{1,3}[A-Z]{0,2}\d{1,4}[A-Z]?")),),
    "PT": (
        ("pt_modern", _rx(r"[A-Z]{2}\d{2}[A-Z]{2}")),
        ("pt_old", _rx(r"\d{2}[A-Z]{2}\d{2}")),
    ),
    "GB": (("gb_current", _rx(r"[A-Z]{2}\d{2}[A-Z]{3}")),),
    "NL": (
        ("nl_plate", _rx(r"[A-Z]{2}\d{3}[A-Z]")),
        ("nl_old", _rx(r"[A-Z]{2}\d{4}")),
    ),
    "US": (("us_generic", _rx(r"[A-Z0-9]{4,8}")),),
    "CA": (("ca_generic", _rx(r"[A-Z0-9]{4,8}")),),
    "AU": (("au_plate", _rx(r"[A-Z]{2,3}\d{2,3}[A-Z]?")),),
}

_AUTO_FORMATS: frozenset[str] = frozenset({
    "cl_4l2d", "cl_2l4d", "pe_old",
    "br_mercosur", "uy_mercosur",
    "es_modern", "gb_current",
    "ar_mercosur", "fr_siv", "it_modern", "ve_vehicle",
    "pt_modern", "co_moto", "bo_vehicle",
})

_LOOSE_COUNTRIES: frozenset[str] = frozenset({"US", "CA"})

SUPPORTED_COUNTRIES: tuple[str, ...] = tuple(sorted(_FORMATS))


@dataclass(frozen=True)
class PlateInfo:
    """Canonical form of a recognised vehicle plate."""

    raw: str
    normalized: str
    country: str
    format: str


def _clean(raw: str) -> str:
    if not isinstance(raw, str):
        return ""
    if len(raw) > _MAX_INPUT:
        return ""
    cleaned = _SEPARATORS.sub("", raw.strip().upper())
    if not (4 <= len(cleaned) <= _MAX_PLATE):
        return ""
    if not re.fullmatch(r"[A-Z0-9]+", cleaned, re.ASCII):
        return ""
    if not any(ch.isalpha() for ch in cleaned):
        return ""
    return cleaned


def _has_digit(value: str) -> bool:
    return any(ch.isdigit() for ch in value)


def _match_country(country: str, cleaned: str) -> str | None:
    for name, pattern in _FORMATS.get(country, ()):
        if pattern.fullmatch(cleaned):
            return name
    return None


def _auto_match(cleaned: str) -> tuple[str, str] | None:
    hits: list[tuple[str, str]] = []
    for country, entries in _FORMATS.items():
        for name, pattern in entries:
            if name in _AUTO_FORMATS and pattern.fullmatch(cleaned):
                hits.append((country, name))
    if not hits:
        return None
    countries = sorted({country for country, _ in hits})
    names = sorted({name for _, name in hits})
    country = countries[0] if len(countries) == 1 else "XX"
    fmt = names[0] if len(names) == 1 else "ambiguous"
    return country, fmt


def parse_plate(text: object) -> PlateInfo | None:
    """Recognise a plate, explicit country prefix allowed, else auto-detect."""
    if not isinstance(text, str):
        return None
    raw = text.strip()
    if not raw or len(raw) > _MAX_INPUT:
        return None
    stripped = _PLATE_PREFIX_RE.sub("", raw).strip()
    if not stripped or len(stripped) > _MAX_INPUT:
        return None

    explicit: str | None = None
    body = stripped
    match = _EXPLICIT_RE.fullmatch(stripped)
    if match is not None:
        candidate = match.group(1).upper()
        if candidate in _FORMATS:
            explicit = candidate
            body = match.group(2)

    cleaned = _clean(body)
    if not cleaned:
        return None

    if explicit is not None:
        if explicit not in _LOOSE_COUNTRIES and not _has_digit(cleaned):
            return None
        fmt = _match_country(explicit, cleaned)
        if fmt is None:
            return None
        return PlateInfo(raw=raw, normalized=cleaned, country=explicit, format=fmt)

    if not _has_digit(cleaned):
        return None
    auto = _auto_match(cleaned)
    if auto is None:
        return None
    country, fmt = auto
    return PlateInfo(raw=raw, normalized=cleaned, country=country, format=fmt)


def detect_plate(text: object) -> PlateInfo | None:
    """Alias kept explicit for callers that read like the detector."""
    return parse_plate(text)


def normalize_plate(text: object) -> str:
    """Canonical compact plate, or empty string when it is not a plate."""
    info = parse_plate(text)
    return info.normalized if info is not None else ""
