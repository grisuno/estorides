"""Links the graph gets from named columns, and dead inferers."""
from __future__ import annotations

from typing import Any

import pytest

from estorides_core.config import SOURCES_DIR
from estorides_core.knowledge_graph import KnowledgeGraph
from estorides_core.relationship_inference import INFERERS, infer_relationship, record_links
from estorides_core.source_loader import SourceRegistry

IP = ("ipv4", "203.0.113.7")


def test_every_inferer_has_a_source(tmp_path: Any) -> None:
    registry = SourceRegistry(SOURCES_DIR, tmp_path)
    registry.load()
    known = {source["name"] for source in registry.catalog()}
    assert [name for name in INFERERS if name not in known] == []


@pytest.mark.parametrize(("record", "expected"), [
    ({"ipv4": "203.0.113.7", "ports": ["22", 443, "22"]},
     [(*IP, "exposes_port", "port", "22"), (*IP, "exposes_port", "port", "443")]),
    ({"ipv4": ["203.0.113.7"], "port": 80}, [(*IP, "exposes_port", "port", "80")]),
    ({"domain": "example.com", "port": "8080"}, [("domain", "example.com", "exposes_port", "port", "8080")]),
    ({"ipv6": "2001:db8::1", "port": "1"}, [("ipv6", "2001:db8::1", "exposes_port", "port", "1")]),
    ({"ipv4": "203.0.113.7", "cve": ["cve-2024-3094", "x"]}, [(*IP, "has_cve", "cve", "CVE-2024-3094")]),
    ({"ipv4": "203.0.113.7", "mac": "AA:BB:CC:00:11:22"}, [(*IP, "has_mac", "mac", "aa:bb:cc:00:11:22")]),
    ({"ports": ["22"]}, []),
    ({"ipv4": "203.0.113.7", "ports": ["0", "65536", "-1", "22/tcp", "\u0662", True, None, {}, "9" * 5000]}, []),
    ({"ipv4": "203.0.113.7", "mac": ["<b>", "00:00:00:00:00:00"]}, []),
    ("text", []), (None, []), ([None, 3], []),
])
def test_record_links(record: Any, expected: list[Any]) -> None:
    assert record_links(record) == expected


def test_links_are_bounded() -> None:
    assert len(record_links([{"ipv4": "203.0.113.7", "ports": list(range(1, 2000))}] * 3)) == 500


def test_they_reach_the_graph() -> None:
    kg = KnowledgeGraph()
    seen = {"source": "my_own_scan", "parsed": [{"ipv4": "203.0.113.7", "ports": ["22"]}]}
    assert infer_relationship(seen, "203.0.113.7", kg) is True
    (_, port, data), = kg.graph.edges(data=True)
    assert kg.graph.nodes[port]["value"] == "22"
    assert data == {"relation": "exposes_port", "source": "my_own_scan"}
    assert infer_relationship({"source": "other", "parsed": None}, "x", kg) is False


def test_subdomains_of_certificates_are_linked() -> None:
    kg = KnowledgeGraph()
    infer_relationship({"source": "crt_sh_certificates", "parsed": {"subdomains": ["a.example.com"]}},
                       "example.com", kg)
    assert kg.graph.number_of_edges() == 1
