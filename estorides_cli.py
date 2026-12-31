#!/usr/bin/env python3
"""
estorides CLI.

Usage:
  estorides "example.com"
  estorides "8.8.8.8" --include-paid
  estorides "user@example.com" --only-sources shodan_internetdb,ipapi_free
  estorides graph --export graphml
  estorides report --query "example.com" --out report.md
  estorides stix --out bundle.json
  estorides serve --port 5050
"""
from __future__ import annotations

import argparse
import asyncio
import json
import logging
import sys
import time
from collections.abc import Callable
from dataclasses import asdict
from pathlib import Path
from typing import TYPE_CHECKING, Any

from estorides_cli_catalog import add_parsers as add_catalog_parsers
from estorides_cli_catalog import run_profile
from estorides_cli_sources import add_parsers as add_source_parsers
from estorides_core.config import DATASET_PATH, FLASK_HOST, FLASK_PORT, GRAPH_PATH, PIVOT, REPORTS_DIR
from estorides_core.knowledge_graph import KnowledgeGraph
from estorides_core.orchestrator import Orchestrator
from estorides_core.tool_runner import ToolLimits
from estorides_core.validation import QueryValidationError, validate_query
from estorides_export import export_misp, export_stix

if TYPE_CHECKING:
    from estorides_core.monitoring import WatchTarget


TOR_DEFAULT_PROXY = "socks5://127.0.0.1:9050"


# Commands whose output is meant to be read, not followed.
_QUIET_COMMANDS = frozenset({"source", "tool", "profile"})


def _setup_logging(verbose: bool, command: str = "") -> None:
    level = logging.DEBUG if verbose else logging.ERROR if command in _QUIET_COMMANDS else logging.INFO
    logging.basicConfig(level=level,
                        format="%(asctime)s [%(name)s] %(levelname)s: %(message)s",
                        datefmt="%H:%M:%S")


def _collect_selectors(events: list[dict[str, Any]], types: tuple[str, ...]) -> dict[str, list[str]]:
    """Group discovered entity values by type for the requested type set.

    Used to surface the human selectors (emails, usernames, persons, orgs,
    phones) a discover run found, separately from the infrastructure list."""
    buckets: dict[str, set[str]] = {t: set() for t in types}
    for ev in events:
        if ev.get("type") != "node_found":
            continue
        ent = ev.get("entity") or {}
        et = ent.get("type")
        if et in buckets and ent.get("value"):
            buckets[et].add(ent["value"])
    return {t: sorted(v) for t, v in buckets.items() if v}


def _resolve_proxy(args: argparse.Namespace) -> str | None:
    """Resolve the egress proxy from the OPSEC flags.

    `--tor` is a convenience alias for the default local Tor SOCKS port;
    an explicit `--proxy` wins over it. Returns None when neither is set,
    in which case the engine still honours the env-configured proxy pool."""
    if getattr(args, "proxy", None):
        return str(args.proxy)
    if getattr(args, "tor", False):
        return TOR_DEFAULT_PROXY
    return None


def _add_opsec_flags(parser: argparse.ArgumentParser) -> None:
    """Attach the shared operator-OPSEC flags to a subcommand parser."""
    parser.add_argument(
        "--passive-only", action="store_true",
        help="only query sources that never touch the target (contact=none); "
             "excludes third-party broker probes such as traceroute/ping/header fetch",
    )
    parser.add_argument(
        "--proxy", default=None,
        help="route all egress through this proxy, e.g. socks5://127.0.0.1:9050 "
             "or http://127.0.0.1:8080 (SOCKS needs the aiohttp_socks package)",
    )
    parser.add_argument(
        "--tor", action="store_true",
        help=f"shorthand for --proxy {TOR_DEFAULT_PROXY}",
    )


async def cmd_discover(args: argparse.Namespace) -> int:
    """v1.2 — fanout the surface from a seed.

    Mirrors the /api/discover/start endpoint but as a CLI subcommand
    so an operator can drop a seed in a terminal and walk away.
    Streams progress to stdout. The final case is dumped to
    --out-json if provided.
    """
    from estorides_core.cases import store as case_store
    from estorides_core.contact_gate import grant_for_seed
    from estorides_core.discoverer import start_discover
    seed_type = args.type
    if seed_type == "auto":
        from estorides_core.entity_extraction import detect_query_type
        seed_type = detect_query_type(args.query) or "domain"
    log = logging.getLogger("estorides.cli.discover")
    log.info(
        "starting background discover seed=%s:%s max_depth=%d max_steps=%d",
        seed_type, args.query, args.max_depth, args.max_steps,
    )
    proxy = _resolve_proxy(args)
    if args.passive_only:
        log.info("opsec: passive-only — target-touching sources excluded")
    if proxy:
        log.info("opsec: egress via proxy %s", proxy)
    job = await start_discover(
        seed_type=seed_type,
        seed_value=args.query,
        max_depth=args.max_depth,
        max_steps=args.max_steps,
        max_entities=args.max_entities,
        deadline_s=args.deadline,
        parallel=args.parallel,
        passive_only=args.passive_only,
        proxy=proxy,
        # Naming the seed is the consent; pivots stay inside its scope.
        grant=grant_for_seed(args.query, True),
    )
    # Poll the job's event buffer until the worker ends, printing
    # a one-line summary per event so the operator sees the surface
    # grow in real time.
    last_emit = 0.0
    while True:
        s = job.status
        if s in ("done", "error", "stopped"):
            break
        if time.time() - last_emit > 1.0 and job.events:
            # Show only the most recent N events since the last print
            # to keep the terminal readable.
            for ev in job.events[-8:]:
                t = ev.get("type")
                if t == "node_found":
                    e = ev.get("entity") or {}
                    src = (ev.get("from") or {}).get("value", "")
                    log.info("  + %s = %s  (from %s, depth %d)",
                             e.get("type"), e.get("value"), src, ev.get("depth"))
                elif t == "step_done":
                    log.info("  step %d done · +%d new in queue · %d remaining",
                             ev.get("step"), ev.get("new_to_queue", 0), ev.get("queue_remaining", 0))
            last_emit = time.time()
        await asyncio.sleep(0.5)
    # Final summary + dump.
    log.info("done · %d steps · %d entities seen · %d events",
             job.steps_done, job.entities_seen, len(job.events))
    # Pull the final case so the operator gets a stable artifact.
    case = case_store.get_case(job.case_id) or {}
    # Build a minimal surface JSON: seed + every domain/ip entity
    # the discoverer recorded.
    surface: dict[str, Any] = {
        "seed": {"type": job.seed_type, "value": job.seed_value},
        "case_id": job.case_id,
        "steps_done": job.steps_done,
        "entities_seen": job.entities_seen,
        "domains": sorted({
            e.get("value", "")
            for ev in job.events
            if ev.get("type") == "node_found"
            for e in [ev.get("entity") or {}]
            if e.get("type") in ("domain", "ipv4", "ipv6")
        }),
        "people": _collect_selectors(job.events, ("email", "username", "person", "org", "phone_e164")),
        "case_summary": case,
    }
    if args.out_json:
        with open(args.out_json, "w") as f:
            json.dump(surface, f, ensure_ascii=False, indent=2, default=str)
        log.info("wrote surface to %s", args.out_json)
    # Friendly stdout summary so the operator can eyeball the
    # size of the discovered surface.
    print(
        f"\n=== Discover summary ===\n"
        f"  seed        : {job.seed_type}:{job.seed_value}\n"
        f"  case_id     : {job.case_id}\n"
        f"  status      : {job.status}\n"
        f"  steps       : {job.steps_done}\n"
        f"  entities    : {job.entities_seen}\n"
        f"  domains     : {len(surface['domains'])}\n"
    )
    if surface['domains']:
        sample = surface['domains'][:15]
        for d in sample:
            print(f"    - {d}")
        if len(surface['domains']) > 15:
            print(f"    … and {len(surface['domains']) - 15} more")
    people: dict[str, list[str]] = surface.get("people") or {}
    if people:
        total = sum(len(v) for v in people.values())
        print(f"\n  people/selectors ({total}):")
        for sel_type, values in people.items():
            shown = ", ".join(values[:8])
            more = f" … +{len(values) - 8}" if len(values) > 8 else ""
            print(f"    {sel_type:<11}: {shown}{more}")
    return 0 if job.status == "done" else 1


class _PivotPrintSink:
    """Collects PivotEvents for JSON output and streams a terse line each."""

    def __init__(self) -> None:
        self.events: list[dict[str, Any]] = []

    def emit(self, event: Any) -> None:
        self.events.append({"type": event.type, **event.data})
        if event.type == "target_start":
            target = (event.data or {}).get("target") or {}
            print(f"  -> {target.get('type')}:{target.get('value')} (depth {event.data.get('depth')})",
                  file=sys.stderr)
        elif event.type == "entity" and event.data.get("pivoted"):
            ent = event.data.get("entity") or {}
            print(f"     + pivot {ent.get('type')}:{ent.get('value')}", file=sys.stderr)


async def cmd_pivot(args: argparse.Namespace) -> int:
    """Autonomous recursive OSINT loop (plate -> person -> phone/email/web)."""
    from estorides_core.config import PIVOT_POLICY_FULL
    from estorides_core.contact_gate import grant_for_seed
    from estorides_core.pivot_engine import PivotEngine

    try:
        q = validate_query(args.query)
    except QueryValidationError as exc:
        print(f"error: invalid query ({exc.reason}): {exc}", file=sys.stderr)
        return 2
    seed_type = args.type if args.type and args.type != "auto" else q.type
    orchestrator = Orchestrator()
    sink = _PivotPrintSink()
    case_id: str | None = None
    case_store: Any = None
    try:
        from estorides_core.cases import store as _case_store

        case_store = _case_store
        if case_store is not None:
            case_id = case_store.create_case(
                query=q.normalised, query_type=seed_type,
                notes=f"pivot seed={seed_type}:{q.normalised}",
            )
    except Exception:
        case_store = None
        case_id = None
    engine = PivotEngine(
        orchestrator, sink, config=PIVOT, policy=PIVOT_POLICY_FULL,
        max_depth=args.max_depth, max_steps=args.max_steps,
        max_entities=args.max_entities, deadline_seconds=args.deadline,
        per_target_timeout=args.target_timeout, parallel=args.parallel,
        case_id=case_id, persist=case_store is not None,
        passive_only=args.passive_only,
        proxy=_resolve_proxy(args), grant=grant_for_seed(q.normalised, True),
        source_names=[s.strip() for s in args.only_sources.split(",") if s.strip()]
        if args.only_sources else None,
    )
    result = await engine.run(seed_type, q.normalised)
    entities = [ev["entity"] for ev in sink.events if ev["type"] == "entity"]
    for ent in entities[:80]:
        mark = "*" if ev_pivoted(sink.events, ent) else " "
        print(f" {mark} {ent.get('type', ''):<14} {ent.get('value', '')}")
    if len(entities) > 80:
        print(f"   … and {len(entities) - 80} more")
    print(
        f"{len(entities)} entities from {result.steps_done} target(s)"
        + (f"; stopped at {result.stop_reason}" if result.stop_reason else "")
    )
    if args.out_json:
        payload = {
            "query": q.normalised, "query_type": seed_type, "case_id": case_id,
            "result": asdict(result), "events": sink.events,
        }
        Path(args.out_json).write_text(
            json.dumps(payload, indent=2, ensure_ascii=False, default=str), encoding="utf-8")
        print(f"Full JSON: {args.out_json}")
    return 0 if result.error is None else 1


def ev_pivoted(events: list[dict[str, Any]], entity: dict[str, Any]) -> bool:
    """True when `entity` was also expanded as a pivot lead."""
    key = (entity.get("type"), str(entity.get("value", "")).lower())
    return any(
        (ev.get("entity") or {}).get("type") == key[0]
        and str((ev.get("entity") or {}).get("value", "")).lower() == key[1]
        and bool(ev.get("pivoted"))
        for ev in events if ev.get("type") == "entity"
    )


async def cmd_run(args: argparse.Namespace) -> int:
    # Validate the query the same way the web layer does. A failure here
    # surfaces a clean error to the operator instead of a half-built run.
    try:
        q = validate_query(args.query)
    except QueryValidationError as e:
        print(f"error: invalid query ({e.reason}): {e}", file=sys.stderr)
        return 2
    args.query = q.normalised

    if args.profile:
        return await run_profile(args, q.type, _resolve_proxy(args))

    orch = Orchestrator()
    sources = None
    if args.only_sources:
        sources = [s.strip() for s in args.only_sources.split(",") if s.strip()]

    # Per-source progress on stderr so the user can see what's happening.
    import sys as _sys
    def _on_done(source_name: str, ok: bool, status: Any, elapsed_ms: float) -> None:
        mark = "OK" if ok else "--"
        print(f"  [{mark}] {source_name:<28} status={status}  ({elapsed_ms:.0f}ms)", file=_sys.stderr, flush=True)

    proxy = _resolve_proxy(args)
    if args.passive_only:
        print("  [opsec] passive-only: target-touching sources excluded", file=_sys.stderr)
    if proxy:
        print(f"  [opsec] egress via proxy: {proxy}", file=_sys.stderr)
    result = await orch.run(
        args.query,
        query_type=q.type,
        source_names=sources,
        include_paid=args.include_paid,
        parallel=args.parallel,
        timeout=args.timeout,
        deadline=args.deadline,
        on_source_done=_on_done,
        passive_only=args.passive_only,
        proxy=proxy,
        tool_limits=ToolLimits(wait_s=args.deadline),
    )
    if "error" in result and not result.get("observations"):
        print(json.dumps(result, indent=2))
        return 2

    # print summary
    s = result.get("graph", {}).get("summary", {})
    print("\n=== Estorides Report ===")
    print(f"Query: {result['query']}")
    print(f"Sources queried: {result['sources_queried']} | succeeded: {result['sources_succeeded']}")
    print(f"Entities: {len(result['entities'])} | Graph: {s.get('node_count',0)} nodes / {s.get('edge_count',0)} edges")

    # top entities
    if result.get("graph", {}).get("top_entities"):
        print("\nTop entities (by degree):")
        for top_ent in result["graph"]["top_entities"][:15]:
            etype = top_ent.get("type") or "?"
            value = str(top_ent.get("value") or "")
            score = top_ent.get("score") or 0
            print(f"  {etype:<14} {value:<50} score={score:.1f}")

    if result.get("analysis"):
        print("\n=== LLM Analysis ===")
        a = result["analysis"]
        print(f"(backend={a.get('backend')}, model={a.get('model')})")
        print(a.get("content", ""))

    # write json
    if args.out_json:
        out_json = args.out_json
    else:
        ts = result.get("generated_at") or time.time()
        out_json = f"estorides_result_{int(ts)}.json"
    Path(out_json).write_text(json.dumps(result, indent=2, ensure_ascii=False, default=str),
                              encoding="utf-8")
    print(f"\nFull JSON: {out_json}")
    print(f"Dataset:   {DATASET_PATH}")
    print(f"Graph:     {GRAPH_PATH}")
    return 0


def cmd_scope(args: argparse.Namespace) -> int:
    """Classify discovered assets against a program's scope rules.

    Reads assets (a `discover --out-json` surface or a flat host list),
    applies the in/out-of-scope rules, and emits the in-scope host/IP
    lists an operator pipes into the active phase. Out-of-scope assets are
    surfaced explicitly so they are never targeted by accident."""
    from estorides_core.scope import build_report, load_assets, load_rules_file, write_flat_lists

    assets_path = Path(args.assets)
    scope_path = Path(args.scope)
    if not assets_path.exists():
        print(f"error: assets file not found: {assets_path}", file=sys.stderr)
        return 2
    if not scope_path.exists():
        print(f"error: scope rules file not found: {scope_path}", file=sys.stderr)
        return 2

    matcher = load_rules_file(scope_path)
    assets = load_assets(assets_path)
    report = build_report(matcher, assets)

    print("\n=== Scope classification ===")
    print(f"  assets read   : {len(assets)}")
    print(f"  in-scope      : {len(report.in_scope)}  ({len(report.hosts)} hosts / {len(report.ips)} IPs)")
    print(f"  out-of-scope  : {len(report.out_of_scope)}")
    print(f"  unknown       : {len(report.unknown)}")
    if report.out_of_scope:
        print("\n  Out-of-scope (do NOT target):")
        for a in report.out_of_scope[:15]:
            print(f"    ! {a}")
        if len(report.out_of_scope) > 15:
            print(f"    … and {len(report.out_of_scope) - 15} more")

    if args.out:
        Path(args.out).write_text(
            json.dumps(report.to_dict(), indent=2, ensure_ascii=False), encoding="utf-8"
        )
        print(f"\n  report JSON   : {args.out}")
    if args.flat_dir:
        written = write_flat_lists(report, Path(args.flat_dir))
        for label, path in written.items():
            print(f"  {label:<14}: {path}")
    return 0


def cmd_graph_export(args: argparse.Namespace) -> int:
    kg = KnowledgeGraph()
    # The orchestrator only persists via the dataset, not the graph.
    # For now, we re-load the latest graphml if it exists; otherwise return empty.
    if GRAPH_PATH.exists():
        kg = KnowledgeGraph.load(GRAPH_PATH)
        print(f"Loaded {kg.graph.number_of_nodes()} nodes / {kg.graph.number_of_edges()} edges")
    else:
        print("No graph found — run a query first.")
        return 1
    if args.format == "graphml":
        p = kg.export_graphml(GRAPH_PATH)
    elif args.format == "json":
        p = Path("estorides_graph.json")
        p.write_text(json.dumps(kg.export_json(), indent=2, ensure_ascii=False), encoding="utf-8")
    elif args.format == "lazyown":
        import time as _time
        p = Path("estorides_lazyown.json")
        payload = kg.export_lazyown()
        payload["exported_at"] = _time.time()
        p.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    else:
        print(f"Unknown format {args.format}")
        return 2
    print(f"Exported: {p}")
    return 0


def cmd_export_stix(args: argparse.Namespace) -> int:
    kg = KnowledgeGraph()
    if GRAPH_PATH.exists():
        kg = KnowledgeGraph.load(GRAPH_PATH)
    p = export_stix(kg, path=Path(args.out))
    print(f"STIX bundle: {p}")
    return 0


def cmd_export_misp(args: argparse.Namespace) -> int:
    kg = KnowledgeGraph()
    if GRAPH_PATH.exists():
        kg = KnowledgeGraph.load(GRAPH_PATH)
    p = export_misp(kg, path=Path(args.out))
    print(f"MISP event: {p}")
    return 0


def cmd_report(args: argparse.Namespace) -> int:
    """Render a Markdown report for a case.

    Reads from the case store (so the report reflects what was persisted,
    not the volatile in-memory graph). When `--diff <other_id>` is given,
    the report also includes a "what's new" section vs the other case.
    """
    from estorides_core.cases import store as case_store
    from estorides_export.report import render_markdown_report

    case = case_store.get_case(args.case_id)
    if not case:
        print(f"error: case {args.case_id} not found", file=sys.stderr)
        return 2
    full = case_store.get_case(args.case_id) or {}
    full["observations"] = case_store.list_observations(args.case_id)
    entities = case_store.list_entities(args.case_id)
    diff = None
    if args.diff:
        other = case_store.get_case(args.diff)
        if not other:
            print(f"error: diff baseline case {args.diff} not found", file=sys.stderr)
            return 2
        diff = case_store.diff_entities(args.diff, args.case_id)
    # Source counts come from observations (one row per source hit).
    obs = full["observations"]
    sources_queried = len({o.get("source", "") for o in obs})
    sources_succeeded = sum(1 for o in obs if o.get("parser"))
    md = render_markdown_report(
        full, entities=entities,
        sources_queried=sources_queried,
        sources_succeeded=sources_succeeded,
        diff=diff,
    )
    out_path = Path(args.out) if args.out else REPORTS_DIR / f"report_{args.case_id}.md"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(md, encoding="utf-8")
    print(f"Report: {out_path}  ({len(md)} bytes, {len(entities)} entities)")
    return 0


def cmd_diff(args: argparse.Namespace) -> int:
    """Diff two cases. CLI twin of /api/cases/diff."""
    from estorides_core.cases import store as case_store
    a = case_store.get_case(args.a)
    b = case_store.get_case(args.b)
    if not a:
        print(f"error: case {args.a} not found", file=sys.stderr)
        return 2
    if not b:
        print(f"error: case {args.b} not found", file=sys.stderr)
        return 2
    d = case_store.diff_entities(args.a, args.b)
    print(f"=== Case diff: {args.a} → {args.b} ===")
    print(f"  added   : {d['added_count']}")
    print(f"  removed : {d['removed_count']}")
    print(f"  common  : {d['common_count']}")
    if d.get("by_type", {}).get("added"):
        print("  added by type:")
        for t, n in sorted(d["by_type"]["added"].items(), key=lambda x: -x[1]):
            print(f"    {t:<14} {n}")
    if args.out:
        Path(args.out).write_text(
            json.dumps(d, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        print(f"\n  JSON: {args.out}")
    return 0


def cmd_status(_: argparse.Namespace) -> int:
    orch = Orchestrator()
    summary = orch.registry.summary()
    print(json.dumps(summary, indent=2))
    return 0


def cmd_fusion(args: argparse.Namespace) -> int:
    """Query the cross-run fusion datastore.

    Subactions:
      stats              size of the fused fact base
      sources            YAML catalogue with fetch/ok counters
      entities [TERM]    search fused entities (``--type``, ``--min-sources``)
      entity ID          full fused view of one entity (provenance + props)
    """
    from estorides_core.fusion_store import open_store
    store = open_store()
    if store is None:
        print(json.dumps({"error": "fusion store unavailable"}))
        return 1
    action = args.action
    if action == "stats":
        out: Any = store.stats()
    elif action == "sources":
        out = store.list_sources(limit=args.limit)
    elif action == "entities":
        out = store.search_entities(
            args.term or "", args.type or "",
            min_sources=args.min_sources, limit=args.limit,
        )
    elif action == "entity":
        if not args.term:
            print(json.dumps({"error": "entity id required"}))
            return 2
        entity = store.get_entity(args.term)
        if entity is None:
            print(json.dumps({"error": "not found"}))
            return 3
        entity["corroborated"] = store.corroborated_properties(args.term, args.min_sources or 2)
        out = entity
    else:
        print(json.dumps({"error": f"unknown action: {action}"}))
        return 2
    print(json.dumps(out, indent=2, default=str))
    return 0


# ================================================================ watch commands

def cmd_watch_add(args: argparse.Namespace) -> int:
    """Add a new recurring watch target."""
    from estorides_core.entity_extraction import detect_query_type
    from estorides_core.monitoring import (
        SCHEDULER_ENABLED,
        WatchTarget,
        scheduler,
        store,
    )

    qtype = args.type
    if qtype == "auto":
        qtype = detect_query_type(args.query) or "domain"
    if args.interval < 15:
        print("error: minimum interval is 15 minutes", file=sys.stderr)
        return 2
    channels = [c.strip() for c in args.channels.split(",") if c.strip()] if args.channels else []

    watch = WatchTarget(
        query=args.query, query_type=qtype,
        interval_minutes=args.interval,
        channels=channels, notes=args.notes,
        next_run_at=time.time() + 60,  # first run in 60s
    )
    store.create_watch(watch)
    print(f"Watch added: {watch.id}")
    print(f"  Query: {watch.query} ({watch.query_type})")
    print(f"  Interval: {watch.interval_minutes}min")
    print(f"  Channels: {', '.join(watch.channels) or 'none'}")
    print("  First run: ~60s from now")
    # Wire the orchestrator as runner so watches actually execute.
    if not scheduler.has_runner:
        scheduler.set_runner(
            _watch_runner_factory(_resolve_proxy(args), getattr(args, "passive_only", False))
        )
    # Start scheduler if not running and the operator has not disabled it.
    if not scheduler.running and SCHEDULER_ENABLED:
        scheduler.start()
        print("  Scheduler: started")
    return 0


def _watch_runner_factory(
    proxy: str | None = None, passive_only: bool = False
) -> Callable[..., Any]:
    """Create an async watch runner wired to the Orchestrator.

    Returns an async function that takes a WatchTarget and returns
    the orchestrator's run result dict.
    """
    async def _run(watch: WatchTarget) -> dict[str, Any]:
        orch = Orchestrator()
        result = await orch.run(
            watch.query,
            passive_only=passive_only,
            proxy=proxy,
            parallel=4,
            deadline=30.0,
        )
        watch.last_status = "ok" if "error" not in result else "error"
        return result
    return _run


def cmd_watch_list(args: argparse.Namespace) -> int:
    """List all watch targets."""
    from estorides_core.monitoring import store
    watches = store.list_watches()
    if not watches:
        print("No watch targets. Use 'estorides watch add <query>' to create one.")
        return 0
    if args.json:
        print(json.dumps([w.to_dict() for w in watches], indent=2, default=str))
        return 0
    print(f"\n{'ID':<10} {'Query':<30} {'Interval':<10} {'Status':<10} {'Channels':<20} Next Run")
    print("-" * 100)
    for w in watches:
        chans = ",".join(w.channels) if w.channels else "-"
        next_s = time.strftime("%m-%d %H:%M", time.localtime(w.next_run_at))
        print(f"{w.id:<10} {w.query:<30} {w.interval_minutes:<10} {w.last_status:<10} {chans:<20} {next_s}")
    print(f"\nTotal: {len(watches)}")
    return 0


def cmd_watch_remove(args: argparse.Namespace) -> int:
    """Delete a watch target."""
    from estorides_core.monitoring import store
    watch = store.get_watch(args.watch_id)
    if not watch:
        print(f"error: watch {args.watch_id} not found", file=sys.stderr)
        return 2
    store.delete_watch(args.watch_id)
    print(f"Watch {args.watch_id} deleted ({watch.query})")
    return 0


def cmd_watch_enable(args: argparse.Namespace) -> int:
    from estorides_core.monitoring import store
    watch = store.get_watch(args.watch_id)
    if not watch:
        print(f"error: watch {args.watch_id} not found", file=sys.stderr)
        return 2
    watch.enabled = True
    watch.next_run_at = time.time() + 60
    store.update_watch(watch)
    print(f"Watch {args.watch_id} enabled")
    return 0


def cmd_watch_disable(args: argparse.Namespace) -> int:
    from estorides_core.monitoring import store
    watch = store.get_watch(args.watch_id)
    if not watch:
        print(f"error: watch {args.watch_id} not found", file=sys.stderr)
        return 2
    watch.enabled = False
    store.update_watch(watch)
    print(f"Watch {args.watch_id} disabled")
    return 0


def cmd_watch_history(args: argparse.Namespace) -> int:
    from estorides_core.monitoring import store
    watch = store.get_watch(args.watch_id)
    if not watch:
        print(f"error: watch {args.watch_id} not found", file=sys.stderr)
        return 2
    history = store.history(args.watch_id)
    print(f"\nHistory for watch {args.watch_id} ({watch.query}):")
    if not history:
        print("  No runs yet.")
        return 0
    for h in history:
        ts = time.strftime("%m-%d %H:%M", time.localtime(h["started_at"]))
        dur = f"{h['completed_at'] - h['started_at']:.0f}s" if h["completed_at"] else "running"
        ents = h["entity_count"]
        print(f"  {ts} | {h['status']:<8} | {dur:<8} | {ents} entities")
    return 0


# ================================================================ alerts commands

def cmd_alerts_test(args: argparse.Namespace) -> int:
    from estorides_core.alerter import dispatcher
    print(f"Sending test alert to {args.channel}...")
    ok = dispatcher.test(args.channel)
    if ok:
        print("✅ Alert sent successfully")
    else:
        print("❌ Alert failed. Check channel configuration (env vars).")
        return 1
    return 0


def cmd_alerts_channels(args: argparse.Namespace) -> int:
    from estorides_core.alerter import dispatcher
    channels = dispatcher.available_channels()
    print("\nConfigured alert channels:")
    for ch in channels:
        status = "✅" if ch["configured"] else "❌"
        print(f"  {status} {ch['name']:<12} ({ch['env_var']})")
    return 0


# ================================================================ scheduler commands

def cmd_scheduler_start(args: argparse.Namespace) -> int:
    from estorides_core.monitoring import scheduler
    if scheduler.running:
        print("Scheduler already running")
        return 0
    scheduler.start()
    print("Scheduler started")
    return 0


def cmd_scheduler_stop(args: argparse.Namespace) -> int:
    from estorides_core.monitoring import scheduler
    if not scheduler.running:
        print("Scheduler not running")
        return 0
    scheduler.stop()
    print("Scheduler stopped")
    return 0


def cmd_scheduler_status(args: argparse.Namespace) -> int:
    from estorides_core.monitoring import scheduler, store
    stats = store.stats()
    print(f"\nScheduler: {'🟢 Running' if scheduler.running else '🔴 Stopped'}")
    print(f"Watches:   {stats['total']} total, {stats['enabled']} enabled")
    return 0


def cmd_serve(args: argparse.Namespace) -> int:
    # Bootstrap sys.path so `python3 estorides_cli.py serve` works without
    # requiring the user to set PYTHONPATH.
    cli_dir = Path(__file__).resolve().parent
    if str(cli_dir) not in sys.path:
        sys.path.insert(0, str(cli_dir))
    from estorides_web import create_app
    app = create_app()
    logging.getLogger("estorides.cli.serve").warning(
        "Running Flask dev server on %s:%d (debug=off). "
        "For production use gunicorn: 'gunicorn -w 4 wsgi:app'.",
        args.host, args.port,
    )
    app.run(host=args.host, port=args.port, debug=False, threaded=True)
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="estorides", description="State-level OSINT orchestrator")
    p.add_argument("-v", "--verbose", action="store_true")
    sub = p.add_subparsers(dest="cmd", required=True)

    run = sub.add_parser("run", help="run a query")
    run.add_argument("query")
    run.add_argument("--include-paid", action="store_true", help="enable sources that need an API key")
    run.add_argument("--only-sources", help="comma-separated list of source names")
    run.add_argument("--profile", help="ready-made investigation, see `estorides profile list`; "
                                       "replaces the source, depth and time options")
    run.add_argument("--parallel", type=int, default=8, help="max concurrent sources (default 8)")
    run.add_argument("--timeout", type=float, default=8.0, help="per-source HTTP timeout in seconds (default 8)")
    run.add_argument("--deadline", type=float, default=30.0,
                     help="hard wall-clock cap for the whole run in seconds (default 30). "
                          "Web sources still running then are dropped; local tools are "
                          "killed and what they printed is kept.")
    run.add_argument("--out-json", help="path to write full result JSON")
    _add_opsec_flags(run)
    run.set_defaults(func=lambda a: asyncio.run(cmd_run(a)))

    # v1.2 — background discoverer. Walks the surface from a
    # seed: resolves it, picks out newly-discovered subdomains /
    # sibling domains, enqueues them, and repeats up to a depth
    # cap. Streams progress to stdout so an operator can watch
    # the surface grow.
    disc = sub.add_parser(
        "discover",
        help="background subdomain/domain fanout from a seed (domain or IP)",
    )
    disc.add_argument("query", help="seed value: domain, IP, or email")
    disc.add_argument("--type", default="auto",
                      choices=["auto", "domain", "ipv4", "ipv6", "email"],
                      help="seed type (default: auto-detect)")
    disc.add_argument("--max-depth", type=int, default=2, help="recursion depth (default 2)")
    disc.add_argument("--max-steps", type=int, default=30, help="max orchestrator runs (default 30)")
    disc.add_argument("--max-entities", type=int, default=1000, help="stop after N entities")
    disc.add_argument("--deadline", type=float, default=20.0, help="per-step deadline seconds")
    disc.add_argument("--parallel", type=int, default=4, help="max concurrent sources per step")
    disc.add_argument("--out-json", help="path to write the final surface JSON")
    _add_opsec_flags(disc)
    disc.set_defaults(func=lambda a: asyncio.run(cmd_discover(a)))

    pv = sub.add_parser(
        "pivot",
        help="autonomous recursive OSINT loop (e.g. a vehicle plate -> owner -> phone/email/web)",
    )
    pv.add_argument("query", help="plate, person, phone, email, domain, username...")
    pv.add_argument("--type", default="auto", help="force seed type (default auto-detect)")
    pv.add_argument("--max-depth", type=int, default=PIVOT.max_depth, help="pivot hops (default 2)")
    pv.add_argument("--max-steps", type=int, default=PIVOT.max_steps, help="max targets expanded (default 50)")
    pv.add_argument("--max-entities", type=int, default=PIVOT.max_entities, help="max entities seen")
    pv.add_argument("--deadline", type=float, default=PIVOT.deadline_seconds, help="global seconds")
    pv.add_argument("--target-timeout", type=float, default=PIVOT.per_target_timeout_seconds,
                    help="seconds per target")
    pv.add_argument("--parallel", type=int, default=PIVOT.parallel, help="concurrent sources")
    pv.add_argument("--only-sources", help="comma-separated source names")
    pv.add_argument("--out-json", help="write query/result/events JSON")
    _add_opsec_flags(pv)
    pv.set_defaults(func=lambda a: asyncio.run(cmd_pivot(a)))

    sc = sub.add_parser(
        "scope",
        help="classify discovered assets against bug-bounty scope rules",
    )
    sc.add_argument("--assets", required=True,
                    help="discover --out-json surface, or a flat host/IP list")
    sc.add_argument("--scope", required=True,
                    help="rules file (wildcards/CIDR/regex; '## out-of-scope' divider supported)")
    sc.add_argument("--out", help="path to write the classification JSON")
    sc.add_argument("--flat-dir",
                    help="directory to write in_scope_hosts.txt / in_scope_ips.txt / unknown.txt")
    sc.set_defaults(func=cmd_scope)

    g = sub.add_parser("graph", help="export knowledge graph")
    g.add_argument("--export", dest="format", choices=["graphml", "json", "lazyown"], default="graphml")
    g.set_defaults(func=cmd_graph_export)

    s = sub.add_parser("stix", help="export STIX 2.1 bundle")
    s.add_argument("--out", default="estorides_bundle.json")
    s.set_defaults(func=cmd_export_stix)

    m = sub.add_parser("misp", help="export MISP event JSON")
    m.add_argument("--out", default="estorides_misp.json")
    m.set_defaults(func=cmd_export_misp)

    r = sub.add_parser("report", help="render a Markdown report for a case")
    r.add_argument("case_id", help="case id (from 'cases' list)")
    r.add_argument("--diff", default="",
                   help="baseline case id — adds a 'what's new' section")
    r.add_argument("--out", default="",
                   help="output path (default: reports/report_<case_id>.md)")
    r.set_defaults(func=cmd_report)

    d = sub.add_parser("diff", help="diff two cases by entity (type,value)")
    d.add_argument("a", help="baseline case id")
    d.add_argument("b", help="newer case id")
    d.add_argument("--out", default="",
                   help="optional path to write full JSON diff")
    d.set_defaults(func=cmd_diff)

    sub.add_parser("status", help="list sources and categories").set_defaults(func=cmd_status)

    add_catalog_parsers(sub)
    add_source_parsers(sub)

    fu = sub.add_parser("fusion", help="query the cross-run fusion datastore")
    fu.add_argument("action", choices=["stats", "sources", "entities", "entity"],
                    help="stats | sources | entities [TERM] | entity ID")
    fu.add_argument("term", nargs="?", default="",
                    help="search term (entities) or entity id (entity)")
    fu.add_argument("--type", default="", help="filter entities by type")
    fu.add_argument("--min-sources", type=int, default=0,
                    help="only entities corroborated by >= N feeds")
    fu.add_argument("--limit", type=int, default=50, help="max rows (default 50)")
    fu.set_defaults(func=cmd_fusion)

    # ----------------------------------------------------------- watch
    watch = sub.add_parser("watch", help="manage recurring watch targets")
    watch_sub = watch.add_subparsers(dest="watch_action", required=True)

    wa = watch_sub.add_parser("add", help="add a new watch target")
    wa.add_argument("query", help="domain, IP, email, or username to watch")
    wa.add_argument("--type", default="auto", help="query type (auto, domain, ipv4, email, username)")
    wa.add_argument("--interval", type=int, default=1440,
                    help="check interval in minutes (default 1440 = 24h, min 15)")
    wa.add_argument("--channels", default="",
                    help="comma-separated alert channels: slack,discord,telegram,email,webhook")
    wa.add_argument("--notes", default="", help="optional notes")
    _add_opsec_flags(wa)
    wa.set_defaults(func=cmd_watch_add)

    wl = watch_sub.add_parser("list", help="list all watch targets")
    wl.add_argument("--json", action="store_true", help="output as JSON")
    wl.set_defaults(func=cmd_watch_list)

    wr = watch_sub.add_parser("remove", help="delete a watch target")
    wr.add_argument("watch_id", help="watch ID to delete")
    wr.set_defaults(func=cmd_watch_remove)

    we = watch_sub.add_parser("enable", help="enable a watch target")
    we.add_argument("watch_id", help="watch ID to enable")
    we.set_defaults(func=cmd_watch_enable)

    wd = watch_sub.add_parser("disable", help="disable a watch target")
    wd.add_argument("watch_id", help="watch ID to disable")
    wd.set_defaults(func=cmd_watch_disable)

    wh = watch_sub.add_parser("history", help="show run history for a watch")
    wh.add_argument("watch_id", help="watch ID")
    wh.set_defaults(func=cmd_watch_history)

    # ----------------------------------------------------------- alerts
    alerts = sub.add_parser("alerts", help="manage alert channels")
    alerts_sub = alerts.add_subparsers(dest="alerts_action", required=True)

    at = alerts_sub.add_parser("test", help="send a test alert to verify channel config")
    at.add_argument("channel", choices=["slack", "discord", "telegram", "email", "webhook"],
                    help="channel to test")
    at.set_defaults(func=cmd_alerts_test)

    al = alerts_sub.add_parser("channels", help="list configured alert channels")
    al.set_defaults(func=cmd_alerts_channels)

    # ----------------------------------------------------------- scheduler
    sched = sub.add_parser("scheduler", help="control the monitoring scheduler")
    sched_sub = sched.add_subparsers(dest="sched_action", required=True)
    sched_sub.add_parser("start", help="start the scheduler").set_defaults(func=cmd_scheduler_start)
    sched_sub.add_parser("stop", help="stop the scheduler").set_defaults(func=cmd_scheduler_stop)
    sched_sub.add_parser("status", help="show scheduler status").set_defaults(func=cmd_scheduler_status)

    # ----------------------------------------------------------- serve (existing)
    sv = sub.add_parser("serve", help="run the web UI (dev server; use gunicorn for prod)")
    sv.add_argument("--host", default=FLASK_HOST)
    sv.add_argument("--port", type=int, default=FLASK_PORT)
    sv.set_defaults(func=cmd_serve)

    return p


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    _setup_logging(args.verbose, args.cmd)
    return int(args.func(args))


if __name__ == "__main__":
    sys.exit(main())
