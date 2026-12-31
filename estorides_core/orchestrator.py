"""
estorides_core.orchestrator
============================
The main entry point. Glues together:
  * source registry  (source_loader)
  * async http       (async_client)
  * parsers          (parsers)
  * entity extract   (entity_extraction)
  * knowledge graph  (knowledge_graph)
  * LLM manager      (llm.manager)
  * dataset export   (exporters)

Public surface:
  orchestrator = Orchestrator()
  await orchestrator.run(query, ...)
"""
from __future__ import annotations

import asyncio
import functools
import json
import logging
import os
import re
import time
from collections.abc import Callable
from typing import Any

from estorides_llm import LLMManager

from .async_client import AsyncClient
from .config import (
    DATASET_PATH,
    DEFAULT_CONTACT,
    ER_ENABLED,
    ER_PERSIST,
    FUSION_ENABLED,
    GRAPH_PATH,
    HTTP_MAX_PARALLEL,
    HTTP_TIMEOUT,
    LLM_BACKSTOP_S,
    LLM_REQUEST_TIMEOUT,
    PASSIVE_ONLY,
    RECON_FUSION,
    RUN_DEADLINE,
    SOURCES_DIR,
    TEMPLATE_ENVS,
    TOOL_TIMEOUT,
    USER_SOURCES_DIR,
    contact_level,
    effective_proxies,
    is_allowed_key_env,
)
from .declarative_parser import parser_for
from .entity_extraction import (
    Entity,
    coordinates,
    detect_query_type,
    extract_from_json,
    extract_structured,
    merge,
)
from .event_bus import get_bus
from .knowledge_graph import KnowledgeGraph
from .mitre_attack import all_techniques_for, map_observations
from .ontology import ontology
from .plate import parse_plate
from .recon_fusion import ReconFusionEngine
from .relationship_inference import infer_relationship
from .source_loader import Source, SourceRegistry
from .system_app_sources import execute as execute_system_app
from .system_app_sources import is_system_app
from .tool_runner import ToolLimits, run_tool

log = logging.getLogger("estorides.orchestrator")

# Detached background system_app tool runs (slow CLI tools launched so they
# are NOT killed by the run deadline). The web layer keeps its SSE stream open
# while this set is non-empty so late results still reach the UI.
_BG_SYS_TASKS: set[asyncio.Task[Any]] = set()


def pending_system_app_tasks() -> int:
    """Number of slow CLI-tool runs still in flight (for the stream gate)."""
    return len([t for t in list(_BG_SYS_TASKS) if not t.done()])

# New modules (v1.0 → v1.1 wiring). Each is wrapped in a try/except
# so a missing optional dep (kuzu, etc.) can never break a run that
# doesn't actually need it.
kuzu_backend: Any = None
case_store: Any = None
intel_resolver: Any = None
_fusion_store: Any = None
_fusion_entity_id: Any = None
_resolve_entities: Any = None
_entity_store: Any = None

try:
    from .graph_kuzu import backend
    kuzu_backend = backend
except Exception as _e:
    log.info("kuzu backend unavailable, running without persistent graph: %s", _e)

try:
    from .cases import store
    case_store = store
except Exception as _e:
    log.warning("case store unavailable, runs will be ephemeral: %s", _e)

try:
    from .intel_resolver import resolver
    intel_resolver = resolver
except Exception as _e:
    log.warning("intel resolver unavailable: %s", _e)

# Fusion datastore. The cross-run, source-attributed, deduplicated fact base
# that turns every per-case silo into one fused intelligence picture. Like
# the rest of the persistence layer it fails soft: without it a run still
# returns, it just leaves nothing behind in the fused store.
try:
    if FUSION_ENABLED:
        from .fusion_store import entity_id
        from .fusion_store import open_store as _open_fusion_store
        _fusion_entity_id = entity_id
        _fusion_store = _open_fusion_store()
except Exception as _e:
    log.warning("fusion store unavailable: %s", _e)

# Canonical identity layer. The resolver fuses near-duplicate and
# cross-script entities into stable canonical ids; the optional store
# persists those ids across runs. Both fail soft: without them the run
# falls back to the exact-dedup output of merge().
try:
    from .entity_resolution import resolve_entities
    _resolve_entities = resolve_entities
    if ER_PERSIST:
        from .entity_store import open_store as _open_entity_store
        _entity_store = _open_entity_store()
except Exception as _e:
    log.warning("entity resolution unavailable: %s", _e)
    _resolve_entities = None


def _notify(subscriber: Callable[..., Any] | None, *args: Any) -> None:
    """Call a subscriber. One that fails never breaks the run."""
    if subscriber is None:
        return
    try:
        subscriber(*args)
    except Exception as exc:
        log.debug("subscriber failed: %s", exc)


def _result_event(source: Source, parsed: Any, meta: dict[str, Any]) -> dict[str, Any]:
    return {
        "source": source["name"],
        "category": source["category"],
        "description": source["description"],
        "parser": source["parser"],
        "parsed": parsed,
        "meta": meta,
        "observed_at": time.time(),
    }


def _safe_format(template: Any, **kwargs: Any) -> Any:
    """Format a string template with {key} placeholders.

    Non-string values (int, list, dict) are returned as-is so YAMLs that
    use raw integers or list literals in params/body don't blow up."""
    if not isinstance(template, str):
        return template
    def repl(m: re.Match[str]) -> str:
        return str(kwargs.get(m.group(1), m.group(0)))
    return re.sub(r"\{([^}]+)\}", repl, template)


def _resolve_auth(source: Source) -> str | None:
    """Look up the API key for a source that needs one."""
    if not source.get("requires_key"):
        return None
    env_name = source.get("key_env")
    if not env_name:
        return None
    if not is_allowed_key_env(env_name):
        log.warning("source %s: key_env %r is not allowed", source.get("name"), env_name)
        return None
    return os.environ.get(env_name)


# Query-type alias expansion for source routing (M2). Directional: a URL
# query can fall back to domain sources (host extraction), but a bare
# domain never fans out to URL-only sources that need a full URL.
_QUERY_TYPE_EXPANSION: dict[str, frozenset[str]] = {
    "url": frozenset({"url", "domain"}),
    "ip": frozenset({"ip", "ipv4", "ipv6"}),
    "btc": frozenset({"btc", "btc_address"}),
    "eth": frozenset({"eth", "eth_address"}),
    "hash": frozenset({"hash", "md5", "sha1", "sha256"}),
    "phone": frozenset({"phone", "phone_e164"}),
    "phone_e164": frozenset({"phone", "phone_e164"}),
    "handle": frozenset({"handle", "username"}),
    "plate": frozenset({"plate"}),
    "person": frozenset({"person"}),
    "org": frozenset({"org"}),
}


# Types that `any` does not cover: no general source understands them, and a
# private range is nobody else's business. Plates/people are also excluded so
# a lookup never spills into generic threat feeds.
_ONLY_WHEN_NAMED: frozenset[str] = frozenset({
    "cidr", "coordinates", "mac", "plate", "person", "org",
})


def _expand_query_type(query_type: str) -> frozenset[str]:
    """Return the set of applies_to tags a query_type matches."""
    hit = _QUERY_TYPE_EXPANSION.get(query_type)
    return hit if hit is not None else frozenset({query_type})


def accepts(source: Source, query_type: str) -> bool:
    """True when a source takes this kind of target, aliases included."""
    applies_to = source.get("applies_to", ["any"])
    if "any" in applies_to and query_type not in _ONLY_WHEN_NAMED:
        return True
    return bool(_expand_query_type(query_type) & set(applies_to))


def _domain_from_query(q: str) -> str | None:
    """Heuristic: if the query looks like a domain, return it; if it's an IP, return None."""
    q = q.strip()
    if re.match(r"^\d{1,3}(\.\d{1,3}){3}$", q):
        return None
    if re.match(r"^[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)+$", q):
        return q.lower()
    return None


def _has_key(source: Source) -> bool:
    """True when a keyed source has its allowed env variable set."""
    if not source.get("requires_key"):
        return True
    env_name = source.get("key_env")
    return bool(env_name and is_allowed_key_env(env_name) and os.environ.get(env_name, "").strip())


class Orchestrator:
    def __init__(
        self,
        registry: SourceRegistry | None = None,
        llm: LLMManager | None = None,
        kg: KnowledgeGraph | None = None,
    ) -> None:
        self.registry = registry or SourceRegistry(SOURCES_DIR, USER_SOURCES_DIR)
        if registry is None:
            self.registry.load()
        self.llm = llm or LLMManager()
        self.kg = kg or KnowledgeGraph()
        # Mirror the YAML source catalogue into the fusion store once at
        # startup so its source table tracks the same feeds the engine fans
        # out to, with the per-source fetch counters accumulating from here.
        if _fusion_store is not None:
            try:
                _fusion_store.register_sources(list(self.registry.all()))
            except Exception as e:
                log.debug("fusion source registration failed: %s", e)

    # -------------------------------------------------------------- single
    async def run(
        self,
        query: str,
        *,
        source_names: list[str] | None = None,
        include_paid: bool = False,
        parallel: int = HTTP_MAX_PARALLEL,
        timeout: float = HTTP_TIMEOUT,
        deadline: float = RUN_DEADLINE,
        on_source_done: Any | None = None,
        on_source_result: Any | None = None,
        persist: bool = True,
        case_id: str | None = None,
        passive_only: bool = False,
        proxy: str | None = None,
        max_contact: str | None = None,
        tool_limits: ToolLimits | None = None,
        query_type: str | None = None,
    ) -> dict[str, Any]:
        """Run a full intelligence cycle. Returns a structured result.

        `deadline` is a hard wall-clock cap (seconds) for the whole fanout.
        Any source that hasn't responded by then is dropped and reported as
        "deadline_exceeded" so the run can never get stuck.

        `persist` (default True) writes the run to the persistent case
        store and mirrors every entity/edge to the Kùzu graph. Set
        False for one-off ad-hoc queries (e.g. tests) where you don't
        want the run to bloat the long-term memory.

        `case_id`, when supplied, makes this run append to an existing
        case instead of opening a new one. The recursive pivot engine
        uses this so every hop of a cross-search lands in a single case.

        `on_source_result`, when supplied, is invoked with the shaped
        observation dict the moment each source resolves, before the
        fan-out as a whole completes. This is what lets the UI populate
        progressively instead of blocking on the slowest source.

        `passive_only` (default False) restricts the fan-out to sources
        whose contact class is `none` — the target's own infrastructure is
        never touched, not even by a third-party broker probe. Use this for
        bug-bounty scoping where a probe attributable to the operator's
        recon window must not appear in the target's logs.

        `max_contact` caps the contact class of this run (see
        `contact_gate`). `passive_only` always wins over it.

        `proxy`, when supplied (e.g. `socks5://127.0.0.1:9050` for Tor),
        routes every outbound request through it so the queried brokers
        never see the operator's real egress IP. Falls back to the
        env-configured proxy pool when omitted."""
        if not query or not query.strip():
            return {"error": "query required", "results": []}
        query = query.strip()

        query_type = query_type or detect_query_type(query)
        if query_type == "plate":
            info = parse_plate(query)
            if info is not None:
                query = info.normalized
        # ESTORIDES_PASSIVE_ONLY=1 is an operator-wide policy: it forces the
        # passive ceiling on even when a caller forgets the flag (the README
        # documents it as equivalent to --passive-only).
        if passive_only or PASSIVE_ONLY:
            max_contact = "none"
        targets = self._select_sources(
            source_names, include_paid=include_paid, query_type=query_type,
            max_contact=max_contact,
        )
        if not targets:
            return {"error": f"no sources matched for query_type={query_type}", "results": []}

        # A local program does not go through our proxy: it would show the
        # target the address the operator asked to hide.
        proxies = effective_proxies(proxy)
        skipped_tools = [s["name"] for s in targets if is_system_app(s)] if proxies else []
        if skipped_tools:
            log.warning("proxied run: left out %d local tool(s)", len(skipped_tools))
            targets = [s for s in targets if not is_system_app(s)]
            if not targets:
                return {"error": "local tools cannot use the proxy; run without it to allow them",
                        "results": [], "skipped_tools": skipped_tools}

        # ----- open a case (if persistence is enabled) -----
        # A caller-supplied case_id means "append to this case" (the pivot
        # engine sharing one case across hops); only mint a fresh case when
        # none was provided.
        if case_id is None and persist and case_store is not None:
            try:
                case_id = case_store.create_case(query, query_type)
            except Exception as e:
                log.warning("case create failed, running ephemeral: %s", e)

        log.info("query_type=%s, running %d sources for query=%r (deadline=%.0fs)",
                 query_type, len(targets), query, deadline)

        # ----- fan out, capped by a global deadline -----
        # Slow CLI tools (`system_app`) must NOT be killed by the short
        # per-target deadline: a whatweb can take minutes. We run them as
        # detached background tasks that stream their real result via
        # `on_source_result` when the tool finally finishes. HTTP sources
        # stay bounded by the run deadline so a hung endpoint can't stall
        # the whole fanout.
        async with AsyncClient(
            timeout=timeout, max_parallel=parallel, proxies=proxies
        ) as client:
            sys_sources = [s for s in targets if is_system_app(s)]
            http_sources = [s for s in targets if not is_system_app(s)]

            limits = tool_limits or ToolLimits()
            tools_end = None if limits.wait_s is None else time.monotonic() + limits.wait_s
            bg_tasks: list[asyncio.Task[Any]] = []
            for s in sys_sources:
                task = asyncio.ensure_future(
                    self._run_system_app(s, query, on_source_done, on_source_result,
                                         end=tools_end, should_stop=limits.should_stop)
                )
                bg_tasks.append(task)
                _BG_SYS_TASKS.add(task)
                task.add_done_callback(_BG_SYS_TASKS.discard)

            tasks: list[asyncio.Task[Any]] = [
                asyncio.create_task(
                    self._run_http_source(client, s, query, on_source_done, on_source_result)
                )
                for s in http_sources
            ]
            plate_task: asyncio.Task[Any] | None = None
            if query_type == "plate" and (
                source_names is None or "patenteschile_publicacion" in source_names
            ):
                from .plate_web import PUBLICATION_SOURCE

                if source_names is not None or not any(
                    s["name"] == PUBLICATION_SOURCE["name"] for s in targets
                ):
                    plate_task = asyncio.ensure_future(
                        self._run_plate_publication(
                            client, query, on_source_done, on_source_result
                        )
                    )
            raw_results: list[Any]
            try:
                raw_results = await asyncio.wait_for(
                    asyncio.gather(*tasks, return_exceptions=True),
                    timeout=deadline,
                )
            except asyncio.TimeoutError:
                log.warning("deadline %.0fs reached, cancelling %d pending sources",
                            deadline, sum(1 for t in tasks if not t.done()))
                for t in tasks:
                    if not t.done():
                        t.cancel()
                # give cancelled tasks a moment to clean up
                await asyncio.gather(*tasks, return_exceptions=True)
                raw_results = []
                for t, s in zip(tasks, http_sources, strict=True):
                    if (
                        t.done()
                        and not t.cancelled()
                        and t.exception() is None
                    ):
                        try:
                            raw_results.append(t.result())
                        except Exception as e:
                            log.warning("source %s result() raised: %s",
                                        s["name"], e)
                            raw_results.append((s, None, None, {
                                "source": s["name"],
                                "error": f"exception:{type(e).__name__}",
                                "error_detail": str(e),
                                "attempts": 0,
                            }))
                    else:
                        raw_results.append((s, None, None, {
                            "source": s["name"],
                            "error": "deadline_exceeded",
                            "attempts": 0,
                        }))
                # also fire the on_done callback for missed sources
                if on_source_done is not None:
                    for s, _, _, meta in raw_results:
                        if meta.get("error") == "deadline_exceeded":
                            _notify(on_source_done, s["name"], False, "deadline", deadline * 1000.0)

            # Each tool ends itself at `tools_end`, so this wait is bounded.
            if tools_end is not None and bg_tasks:
                await asyncio.wait(bg_tasks)

            # Fold in any system_app results that finished within the
            # deadline window (the slow ones keep streaming via on_source_result).
            for t in bg_tasks:
                if t.done() and not t.cancelled() and t.exception() is None:
                    raw_results.append(t.result())

            # Keyless public-plate publication scraper (Patentes Chile JSON).
            if plate_task is not None:
                try:
                    extra = await asyncio.wait_for(
                        plate_task, timeout=max(1.0, min(timeout, deadline))
                    )
                    if extra is not None:
                        raw_results.append(extra)
                except (asyncio.TimeoutError, asyncio.CancelledError):
                    plate_task.cancel()
                    log.warning("plate publication lookup exceeded its budget")
                except Exception as exc:
                    log.warning("plate publication lookup failed: %s", exc)


        # ----- post-process -----
        # `asyncio.gather(..., return_exceptions=True)` puts the actual
        # `Exception` instance (e.g. NameError, KeyError) into the
        # results list when a task raised. Some tasks can also return
        # a value that is not a 4-tuple (e.g. a coroutine that was
        # awaited to completion but whose body had a bug). We sweep
        # the whole list into a normalised form here so the rest of
        # the post-process pipeline can iterate uniformly without
        # ever tripping on a non-iterable element.
        observations: list[dict[str, Any]] = []
        all_entities: list[Entity] = []
        normalised = self._normalise_results(list(raw_results), list(targets))

        for source, parsed, raw, meta in normalised:
            if parsed is None and raw is None:
                # An error observation — still record it so the UI can
                # show which sources failed and why, but don't try to
                # parse entities out of an empty/error response.
                if meta.get("error"):
                    obs = {
                        "source": source["name"],
                        "category": source["category"],
                        "description": source["description"],
                        "parser": source["parser"],
                        "parsed": None,
                        "raw": None,
                        "meta": meta,
                    }
                    try:
                        obs["ontology"] = ontology.check_observation(obs)
                    except Exception as e:
                        log.debug("ontology check failed for %s: %s", source["name"], e)
                        obs["ontology"] = {"sanctioned": False, "hits": [], "fields": [], "error": str(e)}
                    obs["mitre"] = {"techniques": []}
                    observations.append(obs)
                    # Persist the error observation too — failure trails
                    # are exactly the kind of thing you want when you
                    # reopen a case six months later.
                    if case_id is not None and case_store is not None:
                        try:
                            case_store.add_observation(case_id, obs)
                        except Exception as e:
                            log.debug("case observation write failed: %s", e)
                continue
            obs = {
                "source": source["name"],
                "category": source["category"],
                "description": source["description"],
                "parser": source["parser"],
                "parsed": parsed,
                "raw": raw,
                "meta": meta,
                "observed_at": time.time(),
            }
            # Ontology cross-check: stamp every observation with a
            # sanctions verdict so the LLM analyst stage can mention
            # "SANCTIONED — OFAC SDN match" instead of having to
            # re-derive it. The check is local and CPU-only; for a
            # first-run with an empty cache it returns "unknown"
            # quickly and the result is preserved for the analyst.
            try:
                obs["ontology"] = ontology.check_observation(obs)
            except Exception as e:
                log.debug("ontology check failed for %s: %s", source["name"], e)
                obs["ontology"] = {"sanctioned": False, "hits": [], "fields": [], "error": str(e)}
            observations.append(obs)

            # Persist the observation to the case store (cheap, in-process).
            if case_id is not None and case_store is not None:
                try:
                    case_store.add_observation(case_id, obs)
                except Exception as e:
                    log.debug("case observation write failed: %s", e)

            # 1) extract entities once, from the parsed view if we have one
            # (raw is its superset and rescanning it only duplicates work).
            # Regex finds lexical entities (IPs, domains, emails, hashes);
            # the structured pass recovers human selectors (usernames, person
            # names, orgs, phones) by the key they sit under, which regex
            # cannot do. Together they give an investigation people to follow,
            # not just infrastructure.
            primary = parsed if parsed is not None else raw
            entities = extract_from_json(primary, source["name"])
            entities.extend(extract_structured(primary, source["name"]))
            all_entities.extend(entities)

            # 2) add to knowledge graph (entity + co-occurrence)
            self.kg.add_observation(source["name"], entities)

            # 2b) mirror the entities to Kùzu (best-effort, non-blocking)
            if kuzu_backend is not None:
                for ent in entities:
                    try:
                        kuzu_backend.upsert_entity(
                            ent.type, ent.value, source=source["name"]
                        )
                    except Exception as e:
                        log.debug("kuzu mirror entity failed: %s", e)
                        break  # one bad entity should not poison the rest

        # ----- higher-level relationships -----
        self._infer_relationships(observations, query)

        # ----- MITRE ATT&CK mapping -----
        # Stamp every observation with the techniques it suggests, then
        # compute the aggregate technique set so the LLM analyst can
        # mention the relevant tactics without re-deriving them.
        try:
            map_observations(observations)
        except Exception as e:
            log.debug("mitre mapping failed: %s", e)
        mitre_techniques = all_techniques_for(observations)

        # ----- entity summary -----
        # merge() does exact (type, value) dedup; the resolver then fuses
        # near-duplicate and cross-script identities into canonical entities
        # with stable ids and surfaces sub-merge look-alikes as SAME_AS
        # candidate links for the analyst.
        resolver_active = ER_ENABLED and _resolve_entities is not None
        merged = merge(all_entities, fuzzy=not resolver_active)
        same_as_links: list[dict[str, Any]] = []
        if resolver_active:
            try:
                resolution = _resolve_entities(merged, store=_entity_store)
                merged = [ce.to_entity() for ce in resolution.entities]
                same_as_links = [link.to_dict() for link in resolution.same_as]
            except Exception as e:
                log.debug("entity resolution failed, using merge() output: %s", e)

        # ----- LLM analysis (also bounded — never let a slow LLM block the run) -----
        # The HTTP-layer timeout (`llm_call_timeout`) is shorter than the
        # wait_for timeout so the worker thread returns first and the
        # wait_for fires only as a backstop — the previous code passed
        # the same value to both and produced a race where a slow but
        # not-yet-timed-out LLM could be cancelled mid-stream. Issue #32.
        llm_call_timeout = LLM_REQUEST_TIMEOUT
        wait_for_timeout = llm_call_timeout + LLM_BACKSTOP_S
        try:
            analysis = await asyncio.wait_for(
                asyncio.to_thread(
                    self.llm.generate,
                    f"Produce an intelligence assessment of the target '{query}'.",
                    context=observations,
                    request_timeout=llm_call_timeout,
                ),
                timeout=wait_for_timeout,
            )
        except asyncio.TimeoutError:
            log.warning("LLM analysis exceeded timeout (%.1fs)", wait_for_timeout)
            analysis = {
                "backend": "stub", "model": "stub",
                "content": "[LLM analysis skipped — exceeded timeout]",
                "error": "llm_timeout",
                "error_detail": (
                    f"LLM call timed out at {wait_for_timeout:.1f}s "
                    f"(HTTP timeout {llm_call_timeout:.1f}s)"
                ),
            }

        # ----- export -----
        self._write_dataset(query, observations, merged, analysis)

        # ----- persist entities + finalise the case -----
        if case_id is not None and case_store is not None:
            try:
                case_store.add_entities(
                    case_id, [e.to_dict() for e in merged]
                )
            except Exception as e:
                log.debug("case entity write failed: %s", e)
            try:
                kg_path_str: str | None = None
                try:
                    kg_path_str = str(self.kg.export_graphml(GRAPH_PATH))
                except Exception as e:
                    log.debug("kg export for case failed: %s", e)
                case_store.finalise(
                    case_id,
                    analysis=analysis,
                    kg_path=kg_path_str,
                    mitre={"techniques": mitre_techniques},
                    source_count=len(targets),
                    obs_count=len(observations),
                    entity_count=len(merged),
                    status="ok",
                )
            except Exception as e:
                log.debug("case finalise failed: %s", e)

        # ----- fuse everything into the cross-run fusion datastore -----
        # The data-fusion layer. Every observation, every canonical entity
        # (with the sources that corroborate it), the flat properties each
        # source asserted about the target, and the inferred relationships all
        # accumulate here deduplicated across runs, so the relational store can
        # answer "everything we know about X, from every source, every case".
        # Best-effort and isolated: a fusion failure never breaks the run it
        # is recording.
        if _fusion_store is not None:
            try:
                for obs in observations:
                    _fusion_store.add_observation(
                        obs, query=query, query_type=query_type, case_id=case_id
                    )
                _fusion_store.fuse_entities(
                    [e.to_dict() for e in merged], case_id=case_id
                )
                # Properties: attribute every source's flat parsed facts to the
                # canonical target entity, so "source A says country=US, source
                # B says org=Google" fuses with provenance onto one record.
                if _fusion_entity_id is not None and query_type not in ("keyword", "empty"):
                    target_id = _fusion_entity_id(query_type, query)
                    _fusion_store.fuse_entity(
                        {
                            "type": query_type, "value": query, "confidence": 1.0,
                            "sources": [o["source"] for o in observations if o.get("parsed")],
                        },
                        case_id=case_id,
                    )
                    for obs in observations:
                        if obs.get("parsed") is not None:
                            _fusion_store.fuse_properties(
                                target_id, obs["parsed"], obs.get("source", "")
                            )
                _fusion_store.fuse_graph(self.kg)
            except Exception as e:
                log.debug("fusion store write failed: %s", e)

        # ----- passive recon fusion (tiered relevance classification) -----
        recon_tiers: dict[str, Any] = {}
        if observations or merged:
            try:
                fusion_engine = ReconFusionEngine(RECON_FUSION)
                fusion_result = fusion_engine.classify(
                    query, query_type, observations, [e.to_dict() for e in merged],
                )
                recon_tiers = fusion_result.to_dict()
            except Exception as e:
                log.debug("recon fusion failed, skipping tiered classification: %s", e)

        # ----- cross-feed enrichment (best-effort, post-LLM) -----
        # Resolve the top entities through the intel resolver to wire
        # them to OFAC + Wikidata + IP-API. The resolver does its own
        # caching, so a case reopened later won't re-fetch the world.
        enrichment: dict[str, Any] = {}
        if intel_resolver is not None and case_id is not None:
            try:
                # Pick the top 5 entities by seen_count to enrich.
                top = sorted(
                    merged, key=lambda e: e.confidence, reverse=True
                )[:5]
                for ent in top:
                    # resolve() does blocking requests.get() calls; offload
                    # to a worker thread so enrichment cannot stall the
                    # event loop (and every other in-flight coroutine).
                    res = await asyncio.to_thread(
                        intel_resolver.resolve, ent.type, ent.value
                    )
                    enrichment[f"{ent.type}:{ent.value}"] = res
                    # Also mirror the resolver's nodes/edges into Kùzu.
                    if kuzu_backend is not None:
                        for n in res.get("nodes", []):
                            kuzu_backend.upsert_entity(
                                n.get("type", "entity"),
                                n.get("label", n.get("id", "")),
                                kind=n.get("kind"),
                            )
                        for link in res.get("links", []):
                            src = link.get("source", "")
                            dst = link.get("target", "")
                            rel = link.get("relation", "")
                            # Parse the type: id form back into
                            # (type, value) so Kùzu can normalise.
                            if ":" in src and ":" in dst and rel:
                                s_t, s_v = src.split(":", 1)
                                d_t, d_v = dst.split(":", 1)
                                try:
                                    kuzu_backend.upsert_relationship(
                                        s_t, s_v, rel, d_t, d_v
                                    )
                                except Exception as exc:
                                    log.debug("kuzu refused %s: %s", rel, exc)
            except Exception as e:
                log.debug("intel enrichment failed: %s", e)

        try:
            bus = get_bus()
            for obs in observations:
                meta = obs.get("meta", {}) if isinstance(obs, dict) else {}
                bus.publish(
                    "source_complete",
                    {"source": str(meta.get("source", "unknown")), "query": query},
                )
            bus.publish("run_finished", {"query": query, "sources": len(observations)})
        except Exception as exc:
            log.debug("event bus failed: %s", exc)
        builtin_queried = sum(
            1 for _, _, _, meta in normalised
            if meta.get("source") == "patenteschile_publicacion"
        )
        return {
            "query": query,
            "generated_at": time.time(),
            "sources_queried": len(targets) + builtin_queried,
            "sources_succeeded": len(observations),
            "observations": observations,
            "entities": [e.to_dict() for e in merged],
            "graph": {
                "summary": self.kg.summary(),
                "top_entities": self.kg.top_entities(20),
            },
            "mitre": {"techniques": mitre_techniques},
            "analysis": analysis,
            "case_id": case_id,
            "enrichment": enrichment,
            "entity_resolution": {
                "canonical_count": len(merged),
                "same_as": same_as_links,
            },
            "recon_tiers": recon_tiers,
            "skipped_tools": skipped_tools,
        }

    # ----------------------------------------------------------- internals
    def _select_sources(
        self,
        names: list[str] | None,
        *,
        include_paid: bool,
        query_type: str | None = None,
        max_contact: str | None = None,
    ) -> list[Source]:
        if names:
            chosen = [s for s in map(self.registry.get, names) if s is not None]
        else:
            chosen = [s for s in self.registry.all() if not s["on_request"]]
        if not include_paid:
            chosen = [s for s in chosen if _has_key(s)]
        if query_type:
            # Alias-aware routing (M2): a url query also matches domain
            # sources, hash matches md5/sha1/sha256, etc. `any` matches all.
            chosen = [s for s in chosen if accepts(s, query_type)]
        if max_contact is not None:
            # Drop any source whose traffic would reach the target above the
            # requested ceiling. Applied even for explicit --only-sources so a
            # passive-only run can never be widened by name.
            ceiling = contact_level(max_contact)
            dropped = [s["name"] for s in chosen
                       if contact_level(s.get("contact", DEFAULT_CONTACT)) > ceiling]
            if dropped:
                log.info("contact ceiling: excluded %d target-touching source(s): %s",
                         len(dropped), ", ".join(sorted(dropped)))
            chosen = [s for s in chosen
                      if contact_level(s.get("contact", DEFAULT_CONTACT)) <= ceiling]
        return chosen

    def _normalise_results(
        self,
        raw_results: list[Any],
        targets: list[Source],
    ) -> list[tuple[Source, Any, Any, dict[str, Any]]]:
        """Sweep gather output into uniform 4-tuples.

        Each successful task already returns its own originating source
        as element zero, so alignment never depends on positional zip
        against the target list. The zip fallback only supplies a source
        name for exceptions and bad shapes.
        """
        normalised: list[tuple[Source, Any, Any, dict[str, Any]]] = []
        fallbacks = list(targets)
        for idx, item in enumerate(raw_results):
            fb: Source | None = fallbacks[idx] if idx < len(fallbacks) else None
            if isinstance(item, BaseException):
                source = self._source_of(item, fb, raw_results)
                log.warning("source %s raised: %s", source["name"], item)
                normalised.append((source, None, None, {
                    "source": source["name"],
                    "error": f"exception:{item.__class__.__name__}",
                    "error_detail": str(item),
                    "attempts": 0,
                }))
                continue
            if not isinstance(item, tuple) or len(item) != 4:
                source = self._source_of(item, fb, raw_results)
                log.warning("source %s returned %r (expected 4-tuple)",
                            source["name"], type(item).__name__)
                normalised.append((source, None, None, {
                    "source": source["name"],
                    "error": f"bad-result-shape:{type(item).__name__}",
                    "attempts": 0,
                }))
                continue
            normalised.append(item)
        return normalised

    @staticmethod
    def _source_of(item: Any, fallback: Source | None, raw: list[Any]) -> Source:
        """Best-effort source for a broken result: positional fallback."""
        if fallback is not None:
            return fallback
        return {
            "name": "unknown", "tool": {}, "category": "unknown",
            "description": "", "parser": "raw",
            "requires_key": False, "applies_to": ["any"],
        }  # type: ignore[return-value]

    async def fetch_one(
        self, source: Source, query: str, limits: ToolLimits,
    ) -> tuple[Any, Any, dict[str, Any]]:
        """Run a single source, not necessarily saved: (parsed, raw, meta)."""
        wait = limits.wait_s or HTTP_TIMEOUT
        if is_system_app(source):
            # A failed tool keeps its output here: the person needs to read it.
            result = await asyncio.to_thread(
                execute_system_app, source, query, timeout=int(min(wait, source["tool"]["timeout"])),
                _runner=functools.partial(run_tool, should_stop=limits.should_stop))
            return result.parsed, result.answer or result.stderr, {
                "error": result.error_code, "error_detail": result.error_message}
        async with AsyncClient(timeout=HTTP_TIMEOUT, max_parallel=1, proxies=effective_proxies()) as client:
            _, parsed, raw, meta = await asyncio.wait_for(
                self._run_http_source(client, source, query), timeout=wait)
        return parsed, raw, meta

    async def _run_plate_publication(
        self,
        client: AsyncClient,
        query: str,
        on_done: Any | None = None,
        on_result: Any | None = None,
    ) -> tuple[Source, Any, Any, dict[str, Any]] | None:
        """Keyless current Registro Civil publication via PatentesChile."""
        from .plate_web import fetch_publication

        t0 = time.monotonic()
        found = await fetch_publication(client, query)
        if found is None:
            return None
        raw_source, parsed, raw, meta = found
        source = Source(raw_source)
        if on_result is not None:
            _notify(on_result, _result_event(source, parsed, meta))
        error = meta.get("error")
        _notify(on_done, source["name"], not error, error or "ok",
                (time.monotonic() - t0) * 1000.0)
        return source, parsed, raw, meta

    async def _run_system_app(
        self,
        source: Source,
        query: str,
        on_done: Any | None = None,
        on_result: Any | None = None,
        end: float | None = None,
        should_stop: Callable[[], bool] = lambda: False,
    ) -> tuple[Source, Any, Any, dict[str, Any]]:
        """Run a `system_app` source through the tool_runner sandbox, until
        the monotonic time `end` at most."""
        t0 = time.monotonic()
        tool = source["tool"]
        binary_name = tool.get("binary")
        timeout = int(tool.get("timeout", TOOL_TIMEOUT))
        log.info("system_app: executing %s for query=%s", binary_name, query)
        # run_tool blocks on a subprocess — offload to a worker thread so
        # a slow Kali tool cannot freeze the event loop and stall every
        # other source's fanout (HTTP sources run concurrently here).
        def work() -> Any:
            # Measured here: the thread may have waited for a free worker.
            left = timeout if end is None else max(0, min(timeout, int(end - time.monotonic())))
            return execute_system_app(source, query, timeout=left,
                                      _runner=functools.partial(run_tool, should_stop=should_stop))

        raw_result = await asyncio.to_thread(work)

        meta = {
            "source": source["name"],
            "page": 1,
            "tool_binary": binary_name,
            "exit_code": raw_result.exit_code,
            "duration_s": raw_result.duration_s,
            "tool_sha1": raw_result.raw_output_sha1,
        }
        if raw_result.error_code:
            # Failures are error observations (case store, UI, health),
            # never exceptions — one missing tool cannot poison a run.
            meta["error"] = raw_result.error_code
            meta["error_detail"] = raw_result.error_message or ""
        parsed = raw_result.parsed
        stdout_data = raw_result.stdout if raw_result.stdout else None
        if raw_result.error_code:
            stdout_data = None

        if on_result is not None:
            _notify(on_result, _result_event(source, parsed, meta))
        _notify(on_done, source["name"], not raw_result.error_code,
                raw_result.error_code or "ok", (time.monotonic() - t0) * 1000.0)

        return source, parsed, stdout_data, meta

    async def _run_http_source(
        self,
        client: AsyncClient,
        source: Source,
        query: str,
        on_done: Any | None = None,
        on_result: Any | None = None,
    ) -> tuple[Source, Any, Any, dict[str, Any]]:
        from .pagination import PaginationConfig, build_page_params, count_results

        tool = source["tool"]
        method = (tool.get("method") or "GET").upper()
        api_key = _resolve_auth(source)

        # ----- pagination config -----
        pag_cfg = PaginationConfig.from_dict(source.get("pagination"))

        # ----- format base url/headers/params with query + api_key + common env vars -----
        lat, lon = coordinates(query) or ("", "")
        fmt: dict[str, str] = {"query": query, "api_key": api_key or "", "lat": lat, "lon": lon}
        # Additional env vars available for template substitution in source YAMLs.
        # This supports sources that need multiple auth values (e.g. Twitch needs
        # both Client-ID and Bearer token in separate headers).
        for _env_name in TEMPLATE_ENVS:
            _val = os.environ.get(_env_name, "")
            if _val:
                fmt[_env_name.lower()] = _val
        base_url = _safe_format(tool.get("url", ""), **fmt)
        base_headers = {k: _safe_format(v, **fmt) for k, v in (tool.get("headers") or {}).items()}
        base_params = {k: _safe_format(v, **fmt) for k, v in (tool.get("params") or {}).items()}
        body = {k: _safe_format(v, **fmt) for k, v in (tool.get("body") or {}).items()} or None

        total_elapsed = 0.0
        total_pages = 0
        last_parsed: Any = None
        last_data: Any = None
        last_meta: dict[str, Any] = {}
        cursor: str | None = None
        parser = parser_for(source)

        max_pages = pag_cfg.max_pages if pag_cfg.enabled else 1

        for page in range(1, max_pages + 1):
            params = dict(base_params)
            if pag_cfg.enabled and pag_cfg.strategy == "cursor" and cursor is not None:
                params[pag_cfg.cursor_param] = cursor
            elif pag_cfg.enabled:
                params.update(build_page_params(pag_cfg, page))

            t0 = time.monotonic()
            data, meta = await client.fetch(method, base_url, headers=base_headers, params=params, body=body)
            elapsed = (time.monotonic() - t0) * 1000.0
            total_elapsed += elapsed
            total_pages = page
            meta["source"] = source["name"]
            meta["page"] = page

            # ----- structured parse if available -----
            parsed: Any = None
            try:
                if data is not None:
                    parsed = parser(data)
            except Exception as e:
                log.debug("parser %s failed for %s: %s", source["parser"], source["name"], e)

            last_parsed = parsed
            last_data = data
            last_meta = meta

            # Stream each page's result immediately so subscribers
            # (SSE layer) render progressively.
            if on_result is not None:
                _notify(on_result, _result_event(source, parsed, {**meta, "page": page}))

            # ----- stop conditions -----
            if not pag_cfg.enabled:
                break

            # Cursor strategy: extract next cursor, stop if empty
            if pag_cfg.strategy == "cursor":
                cursor = self._extract_cursor(data, pag_cfg)
                if not cursor:
                    break
                continue

            # Page/offset: stop on partial or empty page
            result_count = count_results(parsed, pag_cfg) if parsed is not None else 0
            if result_count < pag_cfg.page_size:
                break

        # Fire on_done once (overall success if any page resolved)
        _notify(on_done, source["name"], last_data is not None, meta.get("status", "—"), total_elapsed)

        last_meta["pages"] = total_pages
        return source, last_parsed, last_data, last_meta

    @staticmethod
    def _extract_cursor(data: Any, cfg: Any) -> str | None:
        """Extract the next-page cursor from a parsed response body."""
        from .pagination import extract_cursor
        return extract_cursor(data, cfg)

    def _infer_relationships(self, observations: list[dict[str, Any]], query: str) -> None:
        """Delegate each observation to its registered inferer.

        The previous version of this method was a 90-line `if/elif`
        chain hard-coded to specific source names. The new version
        walks the inferer registry; sources with no inferer are
        silently skipped. Adding a new inferer is now: write a
        function and `@register_inferer("source_name")` it. No edits
        to this method.
        """
        for obs in observations:
            infer_relationship(obs, query, self.kg)

    def _write_dataset(
        self, query: str, observations: list[dict[str, Any]], entities: list[Entity], analysis: Any,
    ) -> None:
        record = {
            "query": query,
            "timestamp": time.time(),
            "observation_count": len(observations),
            "entities": [e.to_dict() for e in entities],
            "analysis": analysis,
            "graph_summary": self.kg.summary(),
        }
        with DATASET_PATH.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(record, ensure_ascii=False, default=str) + "\n")
