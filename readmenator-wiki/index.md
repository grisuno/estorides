# Second Brain

*Last synthesized: 2026-12-31 | 228 files | 13 concept pages | offline, zero tokens*

> Raw sources -> readmenator wiki -> links (Karpathy LLM Wiki Pattern, deterministic).
> Start here, then open one community page. Prefer grep over full reads.

## Vault Overview

The codebase centres on `config.py`, `estorides_web.py`, `orchestrator.py`. Architecturally it is 6 layers, dominant testing (111 files) across 13 import-based communities. Recorded risk surface: 0 security findings and 4 dependency cycles.

Surprising tissue lives between estorides_core: config, estorides_core: estorides_web, estorides_core: source_schema: 20 extracted cross-community imports and 0 inferred bridges. Follow `connections.json` sorted by strength before refactoring.

Open work clusters around documentation (89% file coverage), 0 security findings, 20 taint paths, and 5 suggested exploration questions in `queries.md`.

## Stats

| Metric | Value |
|--------|-------|
| Files | 228 |
| Symbols | 4175 |
| Resolved imports | 634 |
| Languages | js, py, sh |
| Communities | 13 |
| Doc coverage | 89% (204/228 files) |
| Security findings | 0 |
| Estimated read cost | ~79689 tokens (chars/4, offline so $0) |

## Reading Order

1. Skim Stats and God Nodes below for blast radius.
2. Open the largest community page first, then follow Connections.
3. Use `queries.md` for the next question; log the answer there.

```
grep -rn '<keyword>' index.md community_*.md
readmenator query "<question>" --target estorides
```

## Concept Wiki

- [estorides_core: config (32 files, cohesion 0.35)](./community_0_estorides_core_config.md)
- [estorides_core: estorides_web (26 files, cohesion 0.39)](./community_1_estorides_core_estorides_web.md)
- [estorides_core: source_schema (23 files, cohesion 0.39)](./community_2_estorides_core_source_schema.md)
- [estorides_export (22 files, cohesion 0.44)](./community_3_estorides_export.md)
- [estorides_core: graph_bundle (21 files, cohesion 0.57)](./community_4_estorides_core_graph_bundle.md)
- [estorides_core: hypothesis_engine (19 files, cohesion 0.62)](./community_5_estorides_core_hypothesis_engine.md)
- [estorides_core: tool_install (16 files, cohesion 0.39)](./community_6_estorides_core_tool_install.md)
- [estorides_core: people_intel (15 files, cohesion 1.00)](./community_7_estorides_core_people_intel.md)
- [estorides_core: entity_resolution (14 files, cohesion 0.39)](./community_8_estorides_core_entity_resolution.md)
- [estorides_core: parsers (10 files, cohesion 0.46)](./community_9_estorides_core_parsers.md)
- [estorides_core: source_health_monitoring (3 files, cohesion 1.00)](./community_10_estorides_core_source_health_monitoring.md)
- [static/js (2 files, cohesion 1.00)](./community_11_static_js.md)
- [orphans (25 files, cohesion 0.00)](./community_12_orphans.md)

## God Nodes

| File | Score |
|------|-------|
| `estorides_core/config.py` | 120.9 |
| `estorides_web.py` | 103.3 |
| `estorides_core/orchestrator.py` | 82.4 |
| `estorides_core/source_loader.py` | 60.9 |
| `estorides_core/__init__.py` | 52.0 |

## Strongest Connections

- 3 -> 6: depends_on (strength 0.9, EXTRACTED)
- 3 -> 2: depends_on (strength 0.9, EXTRACTED)
- 3 -> 0: depends_on (strength 0.9, EXTRACTED)
- 3 -> 8: depends_on (strength 0.9, EXTRACTED)
- 3 -> 5: depends_on (strength 0.9, EXTRACTED)
- 3 -> 1: depends_on (strength 0.9, EXTRACTED)
- 6 -> 0: depends_on (strength 0.9, EXTRACTED)
- 6 -> 2: depends_on (strength 0.9, EXTRACTED)
- 2 -> 0: depends_on (strength 0.9, EXTRACTED)
- 2 -> 8: depends_on (strength 0.9, EXTRACTED)

## Navigation Tips

- Obsidian Graph View works: every community page links back here.
- `connections.json` is machine-readable for GraphRAG pipelines.
- `REPORT.md` states what was extracted vs inferred and current limits.
- Regenerate offline: `readmenator . --rebuild` (no network, no tokens).
