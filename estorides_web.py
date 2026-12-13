"""
estorides.web
=============
Flask app providing:
  * 2D map     (Leaflet)
  * knowledge graph (D3.js force-directed)
  * timeline
  * source results panel
  * multi-LLM analysis
"""
from __future__ import annotations

import asyncio
import json
import logging
import os
import queue
import shutil
import sys
import tempfile
import threading
import time
from collections.abc import Callable
from functools import wraps
from pathlib import Path
from typing import Any

from flask import Flask, Response, jsonify, make_response, render_template, request, send_from_directory

from estorides_core.audit import audit_log, rate_limiter
from estorides_core.config import (
    CLUSTER_PALETTE,
    FLASK_HOST,
    FLASK_PORT,
    GRAPH_PATH,
    LLM_REQUEST_TIMEOUT,
    PIVOT,
    STATIC_DIR,
    STREAM,
    TEMPLATES_DIR,
    WEB,
)
from estorides_core.contact_gate import grant_from_request
from estorides_core.discoverer import DISCOVER_JOBS, start_discover_threadsafe
from estorides_core.discoverer import list_jobs as list_discover_jobs
from estorides_core.entity_extraction import detect_query_type
from estorides_core.feeds import FEEDS, fetch_all, list_feeds
from estorides_core.job_registry import BoundedJobRegistry
from estorides_core.knowledge_graph import KnowledgeGraph
from estorides_core.lan_web import guard as lan_guard
from estorides_core.lan_web import is_lan_request as is_lan_run
from estorides_core.openapi import build_openapi
from estorides_core.ops_observability import OPS, health_payload, ready_payload, render_metrics
from estorides_core.orchestrator import Orchestrator, pending_system_app_tasks
from estorides_core.pivot_engine import BufferedEventSink, PivotEngine
from estorides_core.search_telemetry import SearchTelemetry
from estorides_core.validation import QueryValidationError, validate_query
from estorides_core.web_security import (
    AUTH_COOKIE,
    AUTH_META,
    auto_generated_token,
    install_security,
    require_auth,
)
from estorides_export import export_misp, export_stix
from estorides_export.encryption import export_misp_encrypted, export_stix_encrypted

log = logging.getLogger("estorides.web")


# Server-sent-events framing, defined once and reused by every stream route.
_SSE_HEADERS: dict[str, str] = {
    "Cache-Control": "no-cache",
    "X-Accel-Buffering": "no",
    "Connection": "keep-alive",
}


def _sse_response(gen: Any) -> Response:
    """Wrap an event generator in an SSE `Response` with the shared headers."""
    return Response(gen, mimetype="text/event-stream", headers=dict(_SSE_HEADERS))


def _provides(service: Any, message: str) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    """Guard a route on an optional service being wired.

    Replaces the ~30 hand-written `if x is None: return ..., 503` blocks
    scattered through `create_app`. `service` is captured at decoration
    time (it is assigned once before the routes are declared).
    """
    def deco(view: Callable[..., Any]) -> Callable[..., Any]:
        @wraps(view)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            if service is None:
                return jsonify({"error": message}), 503
            return view(*args, **kwargs)
        return wrapper
    return deco

# We bind helpers at module level so they can be re-used in tests
# without going through the Flask app factory.

def _client_ip() -> str:
    """Best-effort client IP extraction.

    Trusts X-Forwarded-For only when behind a known proxy
    (ESTORIDES_TRUST_PROXY=1). Without that, falls back to
    `request.remote_addr`. This avoids the classic
    "set X-Forwarded-For to bypass rate limits" mistake on a
    directly-exposed deployment.
    """
    if os.environ.get("ESTORIDES_TRUST_PROXY") == "1":
        fwd = request.headers.get("X-Forwarded-For")
        if fwd:
            # First entry is the original client; the rest are proxies.
            return fwd.split(",")[0].strip()
    return request.remote_addr or "unknown"


def _arg_int(name: str, default: int) -> int:
    """Read an int query-string arg, falling back to `default` on parse error.

    Guards every endpoint that previously did `int(request.args.get(...))`
    directly, where a non-numeric value raised ValueError and surfaced as
    an unhandled 500 to the client.
    """
    raw = request.args.get(name)
    if raw is None or raw.strip() == "":
        return default
    try:
        return int(raw)
    except ValueError:
        return default


def _send_and_cleanup(p: Path, tmpdir: Path) -> Any:
    """Send `p` as an attachment, then nuke `tmpdir` regardless of outcome.

    Used by /api/export/<fmt> so reports/ doesn't accumulate a copy of
    every exported bundle — see issue #43. The `finally` runs even when
    the client disconnects mid-stream, which is the realistic failure
    case for the exhaustion attack.
    """
    try:
        return send_from_directory(p.parent, p.name, as_attachment=True)
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


class _RunStreamJob:
    """A live deep-run cross-search whose events feed an SSE stream.

    Wraps a `BufferedEventSink` (the engine writes to it) and a cooperative
    stop flag the UI can set. Status and terminal state are read straight
    off the sink so there is one source of truth.
    """

    def __init__(self, job_id: str, query: str, query_type: str, case_id: str | None) -> None:
        self.job_id = job_id
        self.query = query
        self.query_type = query_type
        self.case_id = case_id
        self.started_at = time.time()
        self.sink = BufferedEventSink(STREAM.sse_buffer_cap)
        self._stop = False

    def stop(self) -> None:
        self._stop = True

    def should_stop(self) -> bool:
        return self._stop

    @property
    def status(self) -> str:
        return self.sink.status

    @property
    def done(self) -> bool:
        return self.sink.done


RUN_STREAM_JOBS: BoundedJobRegistry = BoundedJobRegistry(
    max_size=STREAM.job_registry_max_size,
    ttl_seconds=STREAM.job_registry_ttl_seconds,
)


def _new_stream_job_id() -> str:
    """Timestamp-prefixed id so jobs sort chronologically."""
    return f"r{int(time.time() * 1000) % 10 ** 11:011d}"


def _rate_limit_decorator(*, event: str) -> Callable:
    """Decorator: enforce per-IP rate limit, write an audit row either way.

    Catches the rate-limit denial BEFORE doing real work, so a flood
    can't tie up the orchestrator. Audit row written for both allow
    and deny so the trail is complete.
    """
    def deco(view: Callable) -> Callable:
        @wraps(view)
        def wrapper(*args: Any, **kwargs: Any) -> Response:
            ip = _client_ip()
            allowed, retry = rate_limiter.allow(ip)
            if not allowed:
                audit_log.query(
                    "rate_limited", remote_ip=ip, method=request.method,
                    path=request.path, status="denied", runtime_ms=0.0,
                    retry_after=retry,
                )
                resp = jsonify({"error": "rate-limited", "retry_after": retry})
                resp.status_code = 429
                resp.headers["Retry-After"] = str(retry)
                return resp
            t0 = time.monotonic()
            status = "ok"
            try:
                return view(*args, **kwargs)
            except QueryValidationError as e:
                status = "rejected"
                resp = jsonify({"error": "invalid-query", "reason": e.reason})
                resp.status_code = 400
                return resp
            except Exception:
                status = "error"
                raise
            finally:
                audit_log.query(
                    event, remote_ip=ip, method=request.method,
                    path=request.path, status=status,
                    runtime_ms=(time.monotonic() - t0) * 1000.0,
                )
        return wrapper
    return deco


def _graph_rag_block(query: str, budget_tokens: int = 500) -> str:
    """GraphRAG context for the local-AI prompt (spec/graph_rag_search.md).

    Fail-soft: any problem (no graph yet, bad data) yields "" so the
    analysis prompt goes out unchanged. CWE-209: detail stays in logs.
    """
    try:
        import networkx as nx

        from estorides_core.graph_rag_search import graph_context_block
        from estorides_core.knowledge_graph import KnowledgeGraph

        if not GRAPH_PATH.exists():
            return ""
        kg = KnowledgeGraph()
        kg.graph = nx.read_graphml(GRAPH_PATH)
        return graph_context_block(query, kg.graph, kg.communities(), budget_tokens)
    except Exception:
        log.exception("graphrag context failed")
        return ""


def create_app() -> Flask:
    app = Flask(
        __name__,
        template_folder=str(TEMPLATES_DIR),
        static_folder=str(STATIC_DIR),
    )
    # Force-disable Flask's interactive debugger for the lifetime of the app.
    # The Werkzeug debugger is RCE on a network-exposed port, so we kill it
    # at the source regardless of FLASK_DEBUG.
    app.config["DEBUG"] = False
    app.config["PROPAGATE_EXCEPTIONS"] = False
    install_security(app)

    token_source = auto_generated_token()
    if token_source:
        border = "=" * 60
        dash   = "-" * 60
        print(f"\n{border}", file=sys.stderr)
        print("  ⬢  ESTORIDES API TOKEN (auto-generated, no login needed)", file=sys.stderr)
        print("  ⬢  Share this token with trusted clients to access the API", file=sys.stderr)
        print(f"{dash}", file=sys.stderr)
        print(f"     Token:  {token_source}", file=sys.stderr)
        print(f"{dash}", file=sys.stderr)
        print(f"     Header: Authorization: Bearer {token_source}", file=sys.stderr)
        print("     The web UI auto-includes this token — no action needed.", file=sys.stderr)
        print(f"{border}\n", file=sys.stderr)

    orch = Orchestrator()
    telemetry = SearchTelemetry()

    # Tools vertical slice (M5): routes live in estorides_web_tools.
    from estorides_web_tools import tools_bp as _tools_bp

    app.register_blueprint(_tools_bp)

    @app.route("/healthz")
    def healthz() -> Any:
        """Return liveness without auth for container probes."""
        body, code = health_payload()
        resp = jsonify(body)
        resp.status_code = code
        resp.headers["Cache-Control"] = "no-store"
        return resp

    @app.route("/readyz")
    @_rate_limit_decorator(event="api_readyz")
    @require_auth
    def readyz() -> Any:
        """Return readiness based on source registry state."""
        try:
            count = len(orch.registry.sources)
            dir_ok = orch.registry.sources_dir.exists()
        except Exception:
            count = 0
            dir_ok = False
        body, code = ready_payload(count, dir_ok)
        return jsonify(body), code

    @app.route("/metrics")
    @_rate_limit_decorator(event="api_metrics")
    @require_auth
    def metrics() -> Any:
        """Return Prometheus text counters for this process."""
        return Response(render_metrics(), mimetype=OPS.metrics_content_type)

    @app.route("/api/openapi.json")
    @_rate_limit_decorator(event="api_openapi")
    @require_auth
    def openapi_doc() -> Any:
        """Return the generated OpenAPI document for this app."""
        return jsonify(build_openapi(app))

    @app.route("/")
    def index() -> Any:
        # When the auth gate is enabled, embed the token as a meta tag so
        # the browser-side UI can attach it as `Authorization: Bearer …`.
        # When disabled, omit the meta tag (the UI then sends no header
        # and `require_auth` short-circuits to pass-through).
        gate = app.extensions.get("estorides_auth")
        auth_token = gate.auth_meta_for_index() if gate is not None else None
        resp = make_response(render_template(
            "index.html",
            telemetry=telemetry.context(),
            **{AUTH_META.replace("-", "_"): auth_token or ""},
        ))
        # Set a httponly session cookie so server-rendered navigations (e.g.
        # /admin/sources) carry the token without requiring a JS patched fetch.
        if gate is not None and gate.enabled and auth_token:
            resp.set_cookie(AUTH_COOKIE, auth_token, **gate.issue_session_cookie_kwargs())
        return resp

    @app.route("/api/status")
    @_rate_limit_decorator(event="api_status")
    @require_auth
    def api_status() -> Any:
        return jsonify(orch.registry.summary())

    @app.route("/api/ollama-status")
    @_rate_limit_decorator(event="api_ollama_status")
    @require_auth
    def api_ollama_status() -> Any:
        return jsonify(orch.llm.get_ollama_status())

    @app.route("/api/run", methods=["POST"])
    @_rate_limit_decorator(event="api_run")
    @require_auth
    def api_run() -> Any:
        body = request.get_json(silent=True) or {}
        # LAN consent gate: local network runs require explicit
        # ownership or written permission plus the active-scan triple
        # gate. Denials return before any orchestrator work.
        lan_ceiling: str | None = None
        if is_lan_run(body, str(body.get("query") or "")):
            verdict = lan_guard(body)
            if not verdict.permitted:
                resp_body, status = verdict.to_response()
                return jsonify(resp_body), status
            lan_ceiling = verdict.max_contact
        # Validate query through the central guard. A failure here
        # surfaces a 400 with the rejection reason — no orchestrator work.
        q = validate_query(str(body.get("query") or ""))
        # Clamp the resource knobs the client can request. Without this
        # an anonymous caller could pass `parallel=10000` to fan out
        # 10k concurrent requests, or `deadline=3600` to keep a worker
        # tied up for an hour. Issue #10.
        try:
            parallel = PIVOT.clamp_parallel(int(body.get("parallel", WEB.default_parallel)))
            timeout = max(1.0, min(float(body.get("timeout", WEB.default_timeout_seconds)),
                                   PIVOT.deadline_cap_seconds))
            deadline = PIVOT.clamp_deadline(float(body.get("deadline", WEB.default_deadline_seconds)))
        except (TypeError, ValueError):
            return jsonify({"error": "invalid-numeric-parameter"}), 400
        t0 = time.monotonic()
        try:
            result = asyncio.run(orch.run(
                q.normalised,
                source_names=body.get("sources") or None,
                include_paid=bool(body.get("include_paid", False)),
                parallel=parallel,
                timeout=timeout,
                deadline=deadline,
                max_contact=grant_from_request(
                    body, q.normalised, lan_ceiling).ceiling_for(q.normalised),
            ))
        except Exception:
            # Issue #44: log the full exception server-side, return a
            # generic message to the client. The previous `str(e)`
            # leaked absolute file paths, Kuzu table/column names,
            # and Cypher fragments.
            log.exception("run failed")
            return jsonify({"error": "internal-error"}), 500

        # save graph to disk for later export
        orch.kg.export_graphml(GRAPH_PATH)
        shaped = _shape_for_ui(result)
        # Attach query type so the UI can show "type: domain" without
        # re-detecting on the client.
        shaped["query_type"] = q.type
        shaped["query_normalised"] = q.normalised
        # Audit row for successful runs — observation count and source
        # count go in `extra` so the trail captures run size.
        audit_log.query(
            "api_run", remote_ip=_client_ip(), method=request.method,
            path=request.path, query=q.normalised,
            sources=result.get("sources_queried", 0),
            observations=result.get("sources_succeeded", 0),
            status="ok", runtime_ms=(time.monotonic() - t0) * 1000.0,
            query_type=q.type,
        )
        return jsonify(shaped)

    @app.route("/api/lan/scope")
    @_rate_limit_decorator(event="api_lan_scope")
    @require_auth
    def api_lan_scope() -> Any:
        from estorides_core import lan_scope as _lan_scope
        from estorides_core.lan_web import scope_payload as _scope_payload
        return jsonify(_scope_payload(_lan_scope.read_local_interfaces()))

    @app.route("/api/lan/scan", methods=["POST"])
    @_rate_limit_decorator(event="api_lan_scan")
    @require_auth
    def api_lan_scan() -> Any:
        from estorides_core import lan_runner as _lan_runner
        from estorides_core.entity_extraction import Entity as _Entity
        body = request.get_json(silent=True) or {}
        t0 = time.monotonic()
        result = _lan_runner.scan(
            scope_cidr=body.get("scope_cidr") or body.get("query") or None,
            consent=body.get("lan_consent", False),
            allow_active=body.get("allow_active", False),
        )
        if result.refused:
            code = "lan-consent-required" if result.block_reason == "consent_required" else "lan-scope-invalid"
            status = 403 if result.block_reason == "consent_required" else 400
            return jsonify({"error": code, "message": result.message}), status
        # Feed devices into the knowledge graph so the 2D, 3D, and
        # sphere views show them. Graph failures never fail the scan.
        try:
            for item in result.entities:
                orch.kg.add_entity(_Entity(
                    type=str(item.get("type", "unknown")),
                    value=str(item.get("value", "")),
                    source=str(item.get("source", "lan")),
                ))
            orch.kg.export_graphml(GRAPH_PATH)
        except Exception:
            log.exception("lan scan graph feed failed")
        audit_log.query(
            "api_lan_scan", remote_ip=_client_ip(), method=request.method,
            path=request.path, query=result.scope_cidr or "",
            sources=1, observations=result.device_count,
            status="ok", runtime_ms=(time.monotonic() - t0) * 1000.0,
            query_type="lan",
        )
        return jsonify(result.to_dict())

    @app.route("/api/graph")
    @_rate_limit_decorator(event="api_graph")
    @require_auth
    def api_graph() -> Any:
        if not GRAPH_PATH.exists():
            return jsonify({"nodes": [], "edges": []})
        import networkx as nx
        kg = KnowledgeGraph()
        kg.graph = nx.read_graphml(GRAPH_PATH)
        # Limit to N nodes for rendering.
        n = _arg_int("limit", WEB.graph_render_node_limit)
        g = kg.graph
        deg = dict(g.degree())
        top = sorted(deg.items(), key=lambda kv: kv[1], reverse=True)[:n]
        keep = {k for k, _ in top}
        sub = g.subgraph(keep).copy()

        # Cluster the rendered nodes, then find the edges that bridge two
        # clusters — these are the "how clusters relate" links the UI
        # highlights and lets the operator inspect for cross-referenced
        # intel. Bridge endpoints feed the intelligence-tier classifier.
        comm = kg.communities(nodes=keep)
        edges = []
        bridge_nodes: set = set()
        for u, v, attrs in sub.edges(data=True):
            if u not in keep or v not in keep:
                continue
            cu, cv = comm.get(u, -1), comm.get(v, -1)
            inter = cu != cv and cu >= 0 and cv >= 0
            if inter:
                bridge_nodes.add(u)
                bridge_nodes.add(v)
            edges.append({
                "source": u, "target": v,
                "relation": attrs.get("relation", "related-to"),
                "inter_cluster": inter,
                "clusters": [cu, cv] if inter else None,
            })
        # Keep bridge edges first so the cap never hides a cross-cluster link.
        edges.sort(key=lambda e: not e["inter_cluster"])
        edges = edges[:WEB.graph_render_edge_limit]

        nodes = []
        cluster_agg: dict[int, dict[str, Any]] = {}
        for key, d in sub.nodes(data=True):
            cid = comm.get(key, -1)
            level = kg.intel_level(key, bridge_nodes=bridge_nodes)
            color = CLUSTER_PALETTE[cid % len(CLUSTER_PALETTE)] if cid >= 0 else "#888"
            nodes.append({
                "id": key,
                "label": d.get("value", ""),
                "type": d.get("type"),
                "kind": d.get("kind"),
                "color": d.get("color", "#888"),
                "cluster": cid,
                "cluster_color": color,
                "level": level,
                "size": WEB.graph_node_base_size + min(
                    WEB.graph_node_max_bonus, deg.get(key, 0)
                ),
            })
            agg = cluster_agg.setdefault(cid, {"id": cid, "size": 0, "color": color,
                                               "label": "", "_deg": -1})
            agg["size"] += 1
            if deg.get(key, 0) > agg["_deg"]:
                agg["_deg"] = deg.get(key, 0)
                agg["label"] = d.get("value", "") or d.get("type", "")
        clusters = [
            {"id": a["id"], "size": a["size"], "color": a["color"], "label": a["label"]}
            for a in sorted(cluster_agg.values(), key=lambda x: x["size"], reverse=True)
            if a["id"] >= 0
        ]
        # graph_force3d: payload RAW estilo ReadMenator + SETTINGS para la
        # vista 3D/filtros. Fail-soft: si falla, /api/graph sigue sirviendo
        # el formato legacy (el frontend 2D no depende de estos campos).
        force: Any = None
        settings: Any = None
        try:
            from estorides_core.graph_force import build_force_payload, force_settings
            force = build_force_payload(nodes, edges, clusters)
            settings = force_settings()
        except Exception:  # degradado graceful, ver spec/graph_force3d.md
            force, settings = None, None
        # graph_bundle: payload circle+esfera estilo ReadMenator para la
        # pestana Bundles. Fail-soft: si falla, /api/graph sigue sirviendo
        # el formato legacy + force (la pestana muestra vacio).
        bundle: Any = None
        bundle_settings: Any = None
        try:
            from estorides_core import graph_bundle as _gb
            if force is not None:
                bundle = _gb.build_bundle_payload(force)
                bundle_settings = _gb.bundle_settings()
        except Exception:  # degradado graceful, ver spec/graph_bundle.md
            bundle, bundle_settings = None, None
        return jsonify({"nodes": nodes, "edges": edges,
                        "clusters": clusters,
                        "force": force,
                        "settings": settings,
                        "bundle": bundle,
                        "bundle_settings": bundle_settings,
                        "summary": kg.summary(),
                        "top_entities": kg.top_entities(50)})

    @app.route("/api/feeds")
    @_rate_limit_decorator(event="api_feeds")
    def api_feeds() -> Any:
        """Return real-time feed points (aircraft, satellites, launches, quakes) for the map.

        Optional query string:
          bbox=min_lon,min_lat,max_lon,max_lat — drop points outside.
          feeds=aircraft,satellites — restrict the fan-out (whitelist).
          no_cache=1 — bypass the on-disk cache.
        """
        bbox: Any = None
        bbox_str = request.args.get("bbox")
        if bbox_str:
            try:
                parts = [float(x) for x in bbox_str.split(",")]
                if len(parts) == 4:
                    bbox = tuple(parts)  # type: ignore[assignment]
            except ValueError:
                return jsonify({"error": "invalid bbox"}), 400
        valid_feeds = sorted(FEEDS)
        selected: list[str] | None = None
        feeds_str = request.args.get("feeds", "").strip()
        if feeds_str:
            selected = [name.strip() for name in feeds_str.split(",") if name.strip()]
            unknown = sorted(set(selected) - set(valid_feeds))
            if unknown:
                return jsonify({
                    "error": "unknown feed",
                    "unknown": unknown,
                    "valid": valid_feeds,
                }), 400
        use_cache = request.args.get("no_cache", "0") != "1"
        all_points = fetch_all(bbox=bbox, use_cache=use_cache, names=selected)
        out: dict[str, list[dict[str, Any]]] = {}
        for name, points in all_points.items():
            out[name] = [p.to_dict() for p in points]
        return jsonify({
            "feeds": list_feeds(),
            "points": out,
            "bbox": bbox,
            "fetched_at": time.time(),
        })

    @app.route("/api/export/<fmt>")
    @_rate_limit_decorator(event="api_export")
    @require_auth
    def api_export(fmt: str) -> Any:
        import networkx as nx
        if not GRAPH_PATH.exists():
            return jsonify({"error": "no graph — run a query first"}), 400
        kg = KnowledgeGraph()
        kg.graph = nx.read_graphml(GRAPH_PATH)
        # Optional encrypted export: client passes `?key=age1xxx`.
        # When the key is present and the format supports it we
        # produce an .age file; otherwise we fall back to plaintext
        # and let the client encrypt out-of-band.
        age_key = request.args.get("key", "").strip()
        # Issue #43: write to a tempdir-backed path that we own and
        # unlink in `finally` so reports/ doesn't grow without bound.
        # The `send_from_directory` call below serves the file as an
        # attachment; the on-disk copy exists only for the lifetime of
        # the response.
        tmpdir = Path(tempfile.mkdtemp(prefix="estorides_export_"))
        try:
            if fmt == "stix":
                p = tmpdir / f"bundle_{int(time.time())}.json"
                p = export_stix_encrypted(kg, age_key, p) if age_key else export_stix(kg, path=p)
            elif fmt == "misp":
                p = tmpdir / f"event_{int(time.time())}.json"
                p = export_misp_encrypted(kg, age_key, p) if age_key else export_misp(kg, path=p)
            elif fmt == "graphml":
                p = kg.export_graphml(tmpdir / f"graph_{int(time.time())}.graphml")
            elif fmt == "json":
                p = tmpdir / f"graph_{int(time.time())}.json"
                p.write_text(json.dumps(kg.export_json(), indent=2, ensure_ascii=False),
                             encoding="utf-8")
            else:
                return jsonify({"error": f"unknown format {fmt}"}), 400
        except ValueError:
            shutil.rmtree(tmpdir, ignore_errors=True)
            log.warning("export encryption key invalid")
            return jsonify({"error": "invalid-encryption-key"}), 400
        except RuntimeError:
            shutil.rmtree(tmpdir, ignore_errors=True)
            log.exception("export encryption failed")
            return jsonify({"error": "encryption-failed"}), 500
        # Best-effort: send the file, then nuke the tempdir. If the
        # connection dies before send_from_directory finishes, the
        # unlink in `finally` still runs.
        return _send_and_cleanup(p, tmpdir)

    # =======================================================================
    # v1.1 — Case store, Kùzu graph, intel resolver, extra OSINT sources
    # =======================================================================
    try:
        from estorides_core.cases import store as case_store
    except Exception:
        case_store = None  # type: ignore[assignment]
    try:
        from estorides_core.graph_kuzu import backend as kuzu_backend
    except Exception:
        kuzu_backend = None  # type: ignore[assignment]
    try:
        from estorides_core.intel_resolver import resolver as intel_resolver
    except Exception:
        intel_resolver = None  # type: ignore[assignment]
    try:
        from estorides_core.fusion_store import open_store as _open_fusion_store
        fusion_store = _open_fusion_store()
    except Exception:
        fusion_store = None  # type: ignore[assignment]

    fusion_analytics: Any = None
    if fusion_store is not None:
        try:
            from estorides_core.fusion_analytics import FusionAnalytics
            fusion_analytics = FusionAnalytics(fusion_store)
        except Exception:
            fusion_analytics = None  # type: ignore[assignment]

    @app.route("/api/cases", methods=["GET"])
    @_rate_limit_decorator(event="api_cases")
    @require_auth
    @_provides(case_store, "case store unavailable")
    def api_cases_list() -> Any:
        q = request.args.get("q", "").strip()
        qt = request.args.get("type", "").strip()
        limit = _arg_int("limit", WEB.cases_default_limit)
        return jsonify({
            "cases": case_store.search_cases(q, limit=limit, query_type=qt),
            "stats": case_store.stats(),
        })

    @app.route("/api/cases/<case_id>", methods=["GET"])
    @_rate_limit_decorator(event="api_cases_get")
    @require_auth
    @_provides(case_store, "case store unavailable")
    def api_cases_get(case_id: str) -> Any:
        case = case_store.get_case(case_id)
        if not case:
            return jsonify({"error": "not-found"}), 404
        full = request.args.get("full", "0") == "1"
        if full:
            case["observations"] = case_store.list_observations(case_id)
            case["entities"] = case_store.list_entities(case_id)
        return jsonify(case)

    @app.route("/api/cases/<case_id>", methods=["DELETE"])
    @_rate_limit_decorator(event="api_cases_delete")
    @require_auth
    @_provides(case_store, "case store unavailable")
    def api_cases_delete(case_id: str) -> Any:
        case_store.delete_case(case_id)
        return jsonify({"deleted": case_id})

    @app.route("/api/cases/<case_id>/save", methods=["POST"])
    @_rate_limit_decorator(event="api_cases_save")
    @require_auth
    @_provides(case_store, "case store unavailable")
    def api_cases_save(case_id: str) -> Any:
        """Bookmark a case from the UI.

        Sets a `notes` prefix so the case is easy to spot in the cases
        list, then echoes the updated case back. The store is
        append-only for observations, but `notes` is a free-text column
        we can overwrite. This is the "I want to come back to this"
        gesture: in v1 the only durable artefact was the case id; in
        v1.3 we want the user to be able to tag their wins.
        """
        case = case_store.get_case(case_id)
        if not case:
            return jsonify({"error": "not-found"}), 404
        body = request.get_json(silent=True) or {}
        note = (body.get("note") or "").strip()
        bookmark = "[saved] " + (note or case.get("query", ""))
        case_store.set_notes(case_id, bookmark)
        return jsonify(case_store.get_case(case_id))

    @app.route("/api/cases/diff", methods=["GET"])
    @_rate_limit_decorator(event="api_cases_diff")
    @require_auth
    @_provides(case_store, "case store unavailable")
    def api_cases_diff() -> Any:
        """Symmetric diff between two cases by entity (type, value).

        Query string: ?a=<case_id>&b=<case_id>
        Returns the entities present in B but not in A ("added"), the
        inverse ("removed"), and the per-type breakdown. The UI uses
        this to show "what's new since last run" without a re-query.
        """
        a = (request.args.get("a") or "").strip()
        b = (request.args.get("b") or "").strip()
        if not a or not b:
            return jsonify({"error": "a and b query params are required"}), 400
        if a == b:
            return jsonify({"error": "a and b must be different cases"}), 400
        # Ensure both exist — surface 404 instead of an empty diff.
        if not case_store.get_case(a):
            return jsonify({"error": f"unknown case {a}"}), 404
        if not case_store.get_case(b):
            return jsonify({"error": f"unknown case {b}"}), 404
        return jsonify(case_store.diff_entities(a, b))

    @app.route("/api/intel/resolve", methods=["GET"])
    @_rate_limit_decorator(event="api_intel_resolve")
    @require_auth
    @_provides(intel_resolver, "intel resolver unavailable")
    def api_intel_resolve() -> Any:
        """Cross-feed entity resolution (Osiris-style /resolve).

        Examples:
          GET /api/intel/resolve?type=ip&id=1.1.1.1
          GET /api/intel/resolve?type=person&id=Tim%20Cook
          GET /api/intel/resolve?type=cve&id=CVE-2024-3094
        """
        ent_type = request.args.get("type", "").strip().lower()
        ent_id = request.args.get("id", "").strip()
        if not ent_type or not ent_id:
            return jsonify({
                "error": "missing parameter",
                "usage": "/api/intel/resolve?type=<ip|domain|company|person|country|cve|btc_address|eth_address>&id=<value>"
            }), 400
        out = intel_resolver.resolve(ent_type, ent_id)
        # If Kùzu is up, also dump what we have on this entity in the
        # persistent graph (cross-run memory). The combination of
        # "fresh intel" + "historical observations" is the fusion
        # payoff: a single endpoint that says "everything we know."
        if kuzu_backend is not None:
            try:
                # Find the canonical id in our schema.
                from estorides_core.graph_kuzu import _node_id
                nid = _node_id(ent_type, ent_id)
                neighbors = kuzu_backend.neighbors(nid, hops=WEB.intel_neighbor_hops)
                out["persistent_neighbors"] = neighbors
            except Exception:
                # Issue #44: don't leak Kuzu column names / schema
                # details to the client. Log server-side; return a
                # generic flag.
                log.exception("persistent_neighbors lookup failed")
                out["persistent_neighbors_error"] = "lookup-failed"
        return jsonify(out)

    @app.route("/api/intel/graph", methods=["GET"])
    @_rate_limit_decorator(event="api_intel_graph")
    @require_auth
    @_provides(kuzu_backend, "kuzu backend unavailable")
    def api_intel_graph() -> Any:
        """Cypher query against the Kùzu persistent graph.

        Examples:
          GET /api/intel/graph?q=MATCH%20(n%3AEnt)%20RETURN%20n.id%20LIMIT%2010
        """
        q = request.args.get("q", "").strip()
        if not q:
            return jsonify({
                "error": "missing query parameter",
                "usage": "/api/intel/graph?q=<cypher>&limit=N",
            }), 400
        # Defence: only allow MATCH / RETURN-style read queries.
        # We don't want the public endpoint to run arbitrary writes
        # (CREATE / MERGE / DELETE / SET) without auth.
        upper = q.upper().lstrip()
        if not (upper.startswith("MATCH") or upper.startswith("RETURN") or upper.startswith("WITH")):
            return jsonify({
                "error": "read-only endpoint — queries must start with MATCH/RETURN/WITH",
            }), 400
        for forbidden in ("CREATE", "MERGE", "DELETE", "SET ", "DETACH", "DROP", "ALTER"):
            if forbidden in upper:
                return jsonify({
                    "error": f"forbidden keyword {forbidden!r} — read-only endpoint",
                }), 400
        try:
            rows = kuzu_backend.cypher(q)
        except Exception:
            # Issue #44: log the Kuzu error server-side, return a
            # generic message. The old "detail" field carried table
            # names, column names, and query fragments back to the
            # client.
            log.exception("cypher query failed")
            return jsonify({"error": "cypher-failed"}), 400
        return jsonify({"rows": rows, "count": len(rows)})

    @app.route("/api/intel/stats", methods=["GET"])
    @_rate_limit_decorator(event="api_intel_stats")
    @require_auth
    def api_intel_stats() -> Any:
        """Stats for both the case store and the Kùzu graph."""
        out: dict[str, Any] = {}
        try:
            if case_store is not None:
                out["cases"] = case_store.stats()
            if kuzu_backend is not None:
                out["kuzu"] = kuzu_backend.stats()
            if intel_resolver is not None:
                out["resolver_cache"] = intel_resolver.cache.stats()
            if fusion_store is not None:
                out["fusion"] = fusion_store.stats()
        except Exception:
            log.exception("intel stats failed")
            return jsonify({"error": "stats-unavailable"}), 503
        return jsonify(out)

    # ----- fusion datastore (cross-run fused fact base) -----
    @app.route("/api/fusion/stats", methods=["GET"])
    @_rate_limit_decorator(event="api_fusion_stats")
    @_provides(fusion_store, "fusion store unavailable")
    def api_fusion_stats() -> Any:
        """One-glance dashboard of the fused, cross-run fact base."""
        return jsonify(fusion_store.stats())

    @app.route("/api/fusion/sources", methods=["GET"])
    @_rate_limit_decorator(event="api_fusion_sources")
    @require_auth
    @_provides(fusion_store, "fusion store unavailable")
    def api_fusion_sources() -> Any:
        """The YAML source catalogue with accumulated fetch/ok counters."""
        limit = min(max(_arg_int("limit", 200), 1), 500)
        return jsonify({"sources": fusion_store.list_sources(limit=limit)})

    @app.route("/api/fusion/entities", methods=["GET"])
    @_rate_limit_decorator(event="api_fusion_entities")
    @require_auth
    @_provides(fusion_store, "fusion store unavailable")
    def api_fusion_entities() -> Any:
        """Search fused entities.

        Example: GET /api/fusion/entities?q=google&type=domain&min_sources=2
        ``min_sources`` is the fusion-native filter: only entities that at
        least N distinct feeds corroborate.
        """
        term = request.args.get("q", "").strip()
        etype = request.args.get("type", "").strip()
        min_sources = max(_arg_int("min_sources", 0), 0)
        limit = min(max(_arg_int("limit", 50), 1), 200)
        return jsonify({
            "entities": fusion_store.search_entities(
                term, etype, min_sources=min_sources, limit=limit
            ),
        })

    @app.route("/api/fusion/entity/<eid>", methods=["GET"])
    @_rate_limit_decorator(event="api_fusion_entity")
    @require_auth
    @_provides(fusion_store, "fusion store unavailable")
    def api_fusion_entity(eid: str) -> Any:
        """Full fused view of one entity: provenance, properties, edges.

        ``min_sources`` (default 2) also returns the corroborated properties:
        attributes that independent feeds agree on.
        """
        entity = fusion_store.get_entity(eid)
        if entity is None:
            return jsonify({"error": "not found"}), 404
        min_sources = max(_arg_int("min_sources", 2), 1)
        entity["corroborated"] = fusion_store.corroborated_properties(eid, min_sources)
        return jsonify(entity)

    # ----- fusion analytics (intelligence dashboard queries) -----
    @app.route("/api/fusion/analytics/entity-timeline/<eid>", methods=["GET"])
    @_rate_limit_decorator(event="api_fusion_analytics_entity_timeline")
    @require_auth
    @_provides(fusion_analytics, "fusion analytics unavailable")
    def api_fusion_analytics_entity_timeline(eid: str) -> Any:
        result = fusion_analytics.entity_timeline(eid)
        if result is None:
            return jsonify({"error": "not found"}), 404
        return jsonify(result)

    @app.route("/api/fusion/analytics/entity-summary/<eid>", methods=["GET"])
    @_rate_limit_decorator(event="api_fusion_analytics_entity_summary")
    @require_auth
    @_provides(fusion_analytics, "fusion analytics unavailable")
    def api_fusion_analytics_entity_summary(eid: str) -> Any:
        result = fusion_analytics.entity_summary(eid)
        if result is None:
            return jsonify({"error": "not found"}), 404
        return jsonify(result)

    @app.route("/api/fusion/analytics/source-stats/<source_name>", methods=["GET"])
    @_rate_limit_decorator(event="api_fusion_analytics_source_stats")
    @require_auth
    @_provides(fusion_analytics, "fusion analytics unavailable")
    def api_fusion_analytics_source_stats(source_name: str) -> Any:
        result = fusion_analytics.source_stats(source_name)
        if result is None:
            return jsonify({"error": "not found"}), 404
        return jsonify(result)

    @app.route("/api/fusion/analytics/consensus/<eid>", methods=["GET"])
    @_rate_limit_decorator(event="api_fusion_analytics_consensus")
    @require_auth
    @_provides(fusion_analytics, "fusion analytics unavailable")
    def api_fusion_analytics_consensus(eid: str) -> Any:
        key = request.args.get("key", "").strip()
        if not key:
            return jsonify({"error": "key parameter required"}), 400
        return jsonify(fusion_analytics.multi_source_consensus(eid, key))

    @app.route("/api/fusion/analytics/top-changed", methods=["GET"])
    @_rate_limit_decorator(event="api_fusion_analytics_top_changed")
    @require_auth
    @_provides(fusion_analytics, "fusion analytics unavailable")
    def api_fusion_analytics_top_changed() -> Any:
        days = max(1, min(365, _arg_int("days", 7)))
        limit = max(1, min(200, _arg_int("limit", 20)))
        return jsonify({"entities": fusion_analytics.top_changed(days=days, limit=limit)})

    # ================================================================ source manager
    # YAML source CRUD — form-based editor for source configuration.

    @app.route("/admin/sources", methods=["GET"])
    @require_auth
    def admin_sources() -> Any:
        """Render the YAML source manager page."""
        gate = app.extensions.get("estorides_auth")
        auth_token = gate.auth_meta_for_index() if gate is not None else None
        categories = sorted(orch.registry.categories())
        parsers = sorted({
            s.get("parser", "raw_text")
            for s in orch.registry.all()
        })
        return render_template("source_manager.html",
                               categories=categories,
                               parsers=parsers,
                               **{AUTH_META.replace("-", "_"): auth_token or ""})

    @app.route("/api/sources/yaml", methods=["GET"])
    @_rate_limit_decorator(event="api_sources_yaml_list")
    @require_auth
    def api_sources_yaml_list() -> Any:
        """Return every YAML source with full configuration."""
        srcs = []
        for s in orch.registry.all():
            srcs.append({
                "name": s.get("name"),
                "description": s.get("description"),
                "category": s.get("category"),
                "enabled": s.get("enabled", True),
                "os": s.get("os", "any"),
                "kind": s.get("kind", "http_api"),
                "requires_key": s.get("requires_key", False),
                "key_env": s.get("key_env"),
                "parser": s.get("parser", "raw_text"),
                "entity_hints": s.get("entity_hints", []),
                "applies_to": s.get("applies_to", ["any"]),
                "contact": s.get("contact", "none"),
                "logs_queries": s.get("logs_queries", False),
                "tool": s.get("tool", {}),
                "pagination": s.get("pagination"),
            })
        return jsonify({"sources": srcs, "total": len(srcs)})

    @app.route("/api/sources/yaml", methods=["POST"])
    @_rate_limit_decorator(event="api_sources_yaml_create")
    @require_auth
    def api_sources_yaml_create() -> Any:
        """Create a new YAML source."""
        body = request.get_json(silent=True) or {}
        name = (body.get("name") or "").strip()
        if not name:
            return jsonify({"error": "missing source name"}), 400
        if orch.registry.get(name):
            return jsonify({"error": f"source '{name}' already exists"}), 409
        try:
            path = orch.registry.write_source_file(body)
        except ValueError:
            log.warning("invalid source config on create")
            return jsonify({"error": "invalid-source-config"}), 400
        # Reload so it's available for queries
        orch.registry.load()
        source = orch.registry.get(name)
        return jsonify({"created": name, "path": str(path), "source": source}), 201

    @app.route("/api/sources/yaml/<name>", methods=["PUT"])
    @_rate_limit_decorator(event="api_sources_yaml_update")
    @require_auth
    def api_sources_yaml_update(name: str) -> Any:
        """Update/replace a YAML source."""
        body = request.get_json(silent=True) or {}
        body["name"] = name
        existing = orch.registry.get(name)
        if not existing:
            return jsonify({"error": f"unknown source: {name}"}), 404
        try:
            path = orch.registry.write_source_file(body)
        except ValueError:
            log.warning("invalid source config on update")
            return jsonify({"error": "invalid-source-config"}), 400
        orch.registry.load()
        source = orch.registry.get(name)
        return jsonify({"updated": name, "path": str(path), "source": source})

    @app.route("/api/sources/yaml/<name>", methods=["DELETE"])
    @_rate_limit_decorator(event="api_sources_yaml_delete")
    @require_auth
    def api_sources_yaml_delete(name: str) -> Any:
        """Delete a YAML source."""
        existing = orch.registry.get(name)
        if not existing:
            return jsonify({"error": f"unknown source: {name}"}), 404
        try:
            orch.registry.delete_source_file(name)
        except KeyError:
            log.warning("source not found for deletion: %s", name)
            return jsonify({"error": "source-not-found"}), 404
        orch.registry.load()
        return jsonify({"deleted": name})

    @app.route("/api/fusion/analytics/corroboration-matrix", methods=["GET"])
    @_rate_limit_decorator(event="api_fusion_analytics_corroboration_matrix")
    @require_auth
    @_provides(fusion_analytics, "fusion analytics unavailable")
    def api_fusion_analytics_corroboration_matrix() -> Any:
        limit = max(1, min(100, _arg_int("limit", 20)))
        return jsonify({"pairs": fusion_analytics.source_corroboration_matrix(limit=limit)})

    # ----- SOCMINT endpoints (v1.4) -----
    try:
        from estorides_core.socmint import inferer as socmint_inferer
    except Exception:
        socmint_inferer = None  # type: ignore[assignment]

    @app.route("/api/socmint/resolve", methods=["GET"])
    @_rate_limit_decorator(event="api_socmint_resolve")
    @require_auth
    @_provides(socmint_inferer, "socmint inferer unavailable")
    def api_socmint_resolve() -> Any:
        """Resolve a username across known social media platforms.

        Example: GET /api/socmint/resolve?username=torvalds
                 GET /api/socmint/resolve?username=torvalds&platforms=github,keybase

        Returns a SocialMediaProfile with profile URLs for every platform.
        """
        username = request.args.get("username", "").strip()
        if not username:
            return jsonify({"error": "username parameter required"}), 400
        platforms_raw = request.args.get("platforms", "").strip()
        platforms: list[str] | None = None
        if platforms_raw:
            platforms = [p.strip().lower() for p in platforms_raw.split(",") if p.strip()]
        result = socmint_inferer.resolve(username, platforms=platforms)
        return jsonify(result)

    @app.route("/api/socmint/platforms", methods=["GET"])
    @_rate_limit_decorator(event="api_socmint_platforms")
    @require_auth
    @_provides(socmint_inferer, "socmint inferer unavailable")
    def api_socmint_platforms() -> Any:
        """Return the list of all known social media platforms."""
        return jsonify({"platforms": socmint_inferer.platform_list()})

    @app.route("/api/socmint/discover", methods=["POST"])
    @_rate_limit_decorator(event="api_socmint_discover")
    @require_auth
    @_provides(socmint_inferer, "socmint inferer unavailable")
    def api_socmint_discover() -> Any:
        """Extract social media profile URLs from a text blob.

        Body: {"text": "Follow me on Twitter: https://x.com/johndoe"}
        """
        body = request.get_json(silent=True) or {}
        text = str(body.get("text") or "")
        result = socmint_inferer.discover_from_text(text)
        return jsonify(result)

    # ----- monitoring endpoints (v1.4) -----
    try:
        from estorides_core.monitoring import WatchTarget as _WT
        from estorides_core.monitoring import scheduler as watch_scheduler
        from estorides_core.monitoring import store as watch_store
        # Wire the orchestrator as the watch scheduler's runner so
        # scheduled watches actually execute queries instead of being
        # decorative CRUD records.
        if watch_scheduler is not None and watch_scheduler._runner is None:
            async def _watch_runner(swatch: _WT) -> dict[str, Any]:
                from estorides_core.orchestrator import Orchestrator
                _w_orch = Orchestrator()
                _result = await _w_orch.run(
                    swatch.query,
                    passive_only=True,
                    parallel=4,
                    deadline=30.0,
                )
                return _result
            watch_scheduler.set_runner(_watch_runner)
    except Exception:
        watch_store = None  # type: ignore[assignment]
        watch_scheduler = None  # type: ignore[assignment]

    try:
        from estorides_core.alerter import dispatcher as alert_dispatcher
    except Exception:
        alert_dispatcher = None  # type: ignore[assignment]

    @app.route("/api/watch", methods=["GET"])
    @_rate_limit_decorator(event="api_watch_list")
    @require_auth
    @_provides(watch_store, "monitoring unavailable")
    def api_watch_list() -> Any:
        """List all watch targets."""
        watches = [w.to_dict() for w in watch_store.list_watches()]
        return jsonify({"watches": watches, "total": len(watches)})

    @app.route("/api/watch", methods=["POST"])
    @_rate_limit_decorator(event="api_watch_create")
    @require_auth
    @_provides(watch_store, "monitoring unavailable")
    def api_watch_create() -> Any:
        """Create a new watch target.

        Body: {"query": "example.com", "type": "domain", "interval": 1440, "channels": ["slack"], "notes": "..."}
        """
        from estorides_core.monitoring import WatchTarget as WT
        body = request.get_json(silent=True) or {}
        query = str(body.get("query") or "").strip()
        if not query:
            return jsonify({"error": "query required"}), 400
        qtype = str(body.get("type") or "auto")
        if qtype == "auto":
            from estorides_core.entity_extraction import detect_query_type
            qtype = detect_query_type(query) or "domain"
        interval = int(body.get("interval", 1440))
        if interval < 15:
            return jsonify({"error": "minimum interval is 15 minutes"}), 400
        channels = list(body.get("channels", []))
        watch = WT(
            query=query, query_type=qtype,
            interval_minutes=interval, channels=channels,
            notes=str(body.get("notes", "")),
            next_run_at=time.time() + 60,
        )
        watch_store.create_watch(watch)
        # Start scheduler if not running
        if watch_scheduler is not None and not watch_scheduler.running:
            watch_scheduler.start()
        return jsonify(watch.to_dict()), 201

    @app.route("/api/watch/<watch_id>", methods=["GET"])
    @_rate_limit_decorator(event="api_watch_get")
    @require_auth
    @_provides(watch_store, "monitoring unavailable")
    def api_watch_get(watch_id: str) -> Any:
        watch = watch_store.get_watch(watch_id)
        if not watch:
            return jsonify({"error": "not-found"}), 404
        result = watch.to_dict()
        result["history"] = watch_store.history(watch_id)
        return jsonify(result)

    @app.route("/api/watch/<watch_id>", methods=["DELETE"])
    @_rate_limit_decorator(event="api_watch_delete")
    @require_auth
    @_provides(watch_store, "monitoring unavailable")
    def api_watch_delete(watch_id: str) -> Any:
        watch = watch_store.get_watch(watch_id)
        if not watch:
            return jsonify({"error": "not-found"}), 404
        watch_store.delete_watch(watch_id)
        return jsonify({"deleted": watch_id})

    @app.route("/api/watch/<watch_id>/enable", methods=["POST"])
    @_rate_limit_decorator(event="api_watch_enable")
    @require_auth
    @_provides(watch_store, "monitoring unavailable")
    def api_watch_enable(watch_id: str) -> Any:
        watch = watch_store.get_watch(watch_id)
        if not watch:
            return jsonify({"error": "not-found"}), 404
        watch.enabled = True
        watch.next_run_at = time.time() + 60
        watch_store.update_watch(watch)
        return jsonify(watch.to_dict())

    @app.route("/api/watch/<watch_id>/disable", methods=["POST"])
    @_rate_limit_decorator(event="api_watch_disable")
    @require_auth
    @_provides(watch_store, "monitoring unavailable")
    def api_watch_disable(watch_id: str) -> Any:
        watch = watch_store.get_watch(watch_id)
        if not watch:
            return jsonify({"error": "not-found"}), 404
        watch.enabled = False
        watch_store.update_watch(watch)
        return jsonify(watch.to_dict())

    @app.route("/api/watch/<watch_id>/history", methods=["GET"])
    @_rate_limit_decorator(event="api_watch_history")
    @require_auth
    @_provides(watch_store, "monitoring unavailable")
    def api_watch_history(watch_id: str) -> Any:
        watch = watch_store.get_watch(watch_id)
        if not watch:
            return jsonify({"error": "not-found"}), 404
        return jsonify({"history": watch_store.history(watch_id)})

    @app.route("/api/alerts/channels", methods=["GET"])
    @_rate_limit_decorator(event="api_alerts_channels")
    @require_auth
    @_provides(alert_dispatcher, "alerter unavailable")
    def api_alerts_channels() -> Any:
        """List configured alert channels and their status."""
        return jsonify({"channels": alert_dispatcher.available_channels()})

    @app.route("/api/alerts/test", methods=["POST"])
    @_rate_limit_decorator(event="api_alerts_test")
    @require_auth
    @_provides(alert_dispatcher, "alerter unavailable")
    def api_alerts_test() -> Any:
        """Send a test alert to a channel.

        Body: {"channel": "slack"}
        """
        body = request.get_json(silent=True) or {}
        channel = str(body.get("channel") or "").strip()
        if not channel:
            return jsonify({"error": "channel required"}), 400
        ok = alert_dispatcher.test(channel)
        return jsonify({"channel": channel, "success": ok})

    @app.route("/api/scheduler/status", methods=["GET"])
    @_rate_limit_decorator(event="api_scheduler_status")
    @require_auth
    @_provides(watch_store, "monitoring unavailable")
    def api_scheduler_status() -> Any:
        stats = watch_store.stats()
        running = watch_scheduler.running if watch_scheduler is not None else False
        return jsonify({
            "running": running,
            "total_watches": stats["total"],
            "enabled_watches": stats["enabled"],
        })

    # ----- graph pivot transforms -----
    try:
        from estorides_core.transforms import registry as transform_registry
    except Exception:
        transform_registry = None  # type: ignore[assignment]

    @app.route("/api/transforms", methods=["GET"])
    @_rate_limit_decorator(event="api_transforms")
    @_provides(transform_registry, "transforms unavailable")
    def api_transforms() -> Any:
        """List the transforms applicable to an entity type.

        Example: GET /api/transforms?type=ip
        """
        ent_type = request.args.get("type", "").strip()
        if not ent_type:
            return jsonify({"error": "missing type"}), 400
        return jsonify({"type": ent_type, "transforms": transform_registry.for_type(ent_type)})

    @app.route("/api/transform/run", methods=["POST"])
    @_rate_limit_decorator(event="api_transform_run")
    @require_auth
    @_provides(transform_registry, "transforms unavailable")
    def api_transform_run() -> Any:
        """Run one transform and return nodes/links for graph merge.

        Body: {"transform_id": "...", "type": "ip", "value": "1.2.3.4"}
        """
        body = request.get_json(silent=True) or {}
        tid = (body.get("transform_id") or "").strip()
        ent_type = (body.get("type") or "").strip()
        value = (body.get("value") or "").strip()
        if not (tid and ent_type and value):
            return jsonify({"error": "transform_id, type and value required"}), 400
        try:
            result = transform_registry.run(tid, ent_type, value)
        except Exception:
            log.exception("transform run failed: %s/%s", tid, ent_type)
            return jsonify({"error": "transform-failed"}), 500
        return jsonify(result)

    @app.route("/api/transform/stream", methods=["GET"])
    @_rate_limit_decorator(event="api_transform_run")
    @require_auth
    @_provides(transform_registry, "transforms unavailable")
    def api_transform_stream() -> Any:
        """Stream one transform as SSE `node`/`link` events plus `done`.

        Query: ?transform_id=...&type=...&value=... The D3 graph merges
        events progressively instead of waiting for the full payload.
        """
        from estorides_core.transforms import iter_sse_events
        tid = (request.args.get("transform_id") or "").strip()
        ent_type = (request.args.get("type") or "").strip()
        value = (request.args.get("value") or "").strip()
        if not (tid and ent_type and value):
            def _err() -> Any:
                yield "event: error\n"
                yield f"data: {json.dumps({'error': 'transform_id, type and value required'})}\n\n"
            return _sse_response(_err())

        def _gen() -> Any:
            yield "event: hello\n"
            yield f"data: {json.dumps({'transform': tid})}\n\n"
            try:
                for kind, payload in iter_sse_events(tid, ent_type, value):
                    yield f"event: {kind}\n"
                    yield f"data: {json.dumps(payload)}\n\n"
            except Exception:
                log.exception("transform stream failed: %s/%s", tid, ent_type)
                yield "event: error\n"
                yield f"data: {json.dumps({'error': 'transform-failed'})}\n\n"
        return _sse_response(_gen())

    # ----- Osiris-style extra OSINT endpoints (keyless) -----
    try:
        from estorides_core import osiris_sources
    except Exception:
        osiris_sources = None  # type: ignore[assignment]

    @app.route("/api/osiris/bgp", methods=["GET"])
    @_rate_limit_decorator(event="api_osiris_bgp")
    @require_auth
    @_provides(osiris_sources, "osiris sources unavailable")
    def api_osiris_bgp() -> Any:
        q = request.args.get("query", "").strip()
        if not q:
            return jsonify({"error": "missing query (IP or ASxxxxx)"}), 400
        try:
            return jsonify(osiris_sources.fetch_bgp(q))
        except Exception:
            log.exception("osiris bgp fetch failed")
            return jsonify({"error": "osiris-failed"}), 500

    @app.route("/api/osiris/mac", methods=["GET"])
    @_rate_limit_decorator(event="api_osiris_mac")
    @require_auth
    @_provides(osiris_sources, "osiris sources unavailable")
    def api_osiris_mac() -> Any:
        mac = request.args.get("mac", "").strip()
        if not mac:
            return jsonify({"error": "missing mac"}), 400
        try:
            return jsonify(osiris_sources.fetch_mac(mac))
        except Exception:
            log.exception("osiris mac fetch failed")
            return jsonify({"error": "osiris-failed"}), 500

    @app.route("/api/osiris/phone", methods=["GET"])
    @_rate_limit_decorator(event="api_osiris_phone")
    @require_auth
    @_provides(osiris_sources, "osiris sources unavailable")
    def api_osiris_phone() -> Any:
        n = request.args.get("number", "").strip()
        if not n:
            return jsonify({"error": "missing number"}), 400
        try:
            return jsonify(osiris_sources.fetch_phone(n))
        except Exception:
            log.exception("osiris phone fetch failed")
            return jsonify({"error": "osiris-failed"}), 500

    @app.route("/api/osiris/github", methods=["GET"])
    @_rate_limit_decorator(event="api_osiris_github")
    @require_auth
    @_provides(osiris_sources, "osiris sources unavailable")
    def api_osiris_github() -> Any:
        u = request.args.get("user", "").strip()
        if not u:
            return jsonify({"error": "missing user"}), 400
        try:
            return jsonify(osiris_sources.fetch_github_user(u))
        except Exception:
            log.exception("osiris github fetch failed")
            return jsonify({"error": "osiris-failed"}), 500

    @app.route("/api/osiris/leaks", methods=["GET"])
    @_rate_limit_decorator(event="api_osiris_leaks")
    @require_auth
    @_provides(osiris_sources, "osiris sources unavailable")
    def api_osiris_leaks() -> Any:
        e = request.args.get("email", "").strip()
        if not e:
            return jsonify({"error": "missing email"}), 400
        try:
            return jsonify(osiris_sources.fetch_leaks(e))
        except Exception:
            log.exception("osiris leaks fetch failed")
            return jsonify({"error": "osiris-failed"}), 500

    @app.route("/api/osiris/cisa-kev", methods=["GET"])
    @_rate_limit_decorator(event="api_osiris_kev")
    @require_auth
    @_provides(osiris_sources, "osiris sources unavailable")
    def api_osiris_kev() -> Any:
        limit = _arg_int("limit", 10)
        days = _arg_int("days", 30)
        return jsonify(osiris_sources.fetch_cisa_kev(limit=limit, days=days))

    @app.route("/api/osiris/malware", methods=["GET"])
    @_rate_limit_decorator(event="api_osiris_malware")
    @require_auth
    @_provides(osiris_sources, "osiris sources unavailable")
    def api_osiris_malware() -> Any:
        limit = _arg_int("limit", 200)
        return jsonify(osiris_sources.fetch_malware_c2(limit=limit))

    @app.route("/api/osiris_threats")
    def api_osiris_threats() -> Any:
        return jsonify({"error": "moved to /api/osiris/*"}), 404

    # --------------------------------------------------------- v1.2 discoverer
    # Background fanout: drop a seed (domain or IP), the worker
    # resolves it, pulls subdomains / siblings out of every
    # source's result, enqueues them, and pushes nodes to the
    # SSE stream in real time. The UI just calls start + subscribes
    # to the stream — no polling, no manual orchestration.

    @app.route("/api/discover/start", methods=["POST"])
    @_rate_limit_decorator(event="api_discover_start")
    @require_auth
    def api_discover_start() -> Any:
        body = request.get_json(silent=True) or {}
        seed_value = (body.get("value") or request.args.get("value") or "").strip()
        # Same LAN consent gate as /api/run: a LAN seed without
        # permission is refused before any job exists.
        lan_ceiling: str | None = None
        if is_lan_run(body, seed_value):
            verdict = lan_guard(body)
            if not verdict.permitted:
                resp_body, status = verdict.to_response()
                return jsonify(resp_body), status
            lan_ceiling = verdict.max_contact
        seed_type = (body.get("type") or request.args.get("type") or "domain").strip()
        if not seed_value:
            return jsonify({"error": "value is required"}), 400
        # The detect_query_type helper knows the regex; reusing it
        # here means the UI can pass a free-form value and the
        # server figures out if it's an IP, domain, or email.
        if seed_type == "auto":
            seed_type = detect_query_type(seed_value) or "domain"
        # Bounds from the request, clamped to the central PivotConfig caps
        # so an untrusted client can never request an unbounded crawl.
        try:
            max_depth = PIVOT.clamp_depth(body.get("max_depth", PIVOT.max_depth))
            max_steps = PIVOT.clamp_steps(body.get("max_steps", PIVOT.max_steps))
            max_entities = PIVOT.clamp_entities(body.get("max_entities", PIVOT.max_entities))
            deadline_s = PIVOT.clamp_deadline(body.get("deadline_s", PIVOT.per_target_timeout_seconds))
            parallel = PIVOT.clamp_parallel(body.get("parallel", PIVOT.parallel))
        except (TypeError, ValueError):
            return jsonify({"error": "max_depth/max_steps/max_entities/deadline_s/parallel must be numeric"}), 400
        # Create the job in this request thread (fast, loop-free) and fire
        # its worker onto the background loop without waiting. A busy loop
        # (a concurrent deep-run) can no longer make this dispatch time out.
        job = start_discover_threadsafe(
            _background_loop,
            seed_type=seed_type,
            seed_value=seed_value,
            max_depth=max_depth,
            max_steps=max_steps,
            max_entities=max_entities,
            deadline_s=deadline_s,
            parallel=parallel,
            grant=grant_from_request(body, seed_value, lan_ceiling),
        )
        return jsonify({
            "job_id": job.job_id,
            "case_id": job.case_id,
            "status": job.status,
            "stream_url": f"/api/discover/stream?job_id={job.job_id}",
            "max_depth": max_depth,
            "max_steps": max_steps,
        })

    @app.route("/api/discover/jobs", methods=["GET"])
    @_rate_limit_decorator(event="api_discover_jobs")
    @require_auth
    def api_discover_jobs() -> Any:
        return jsonify({"jobs": list_discover_jobs(limit=_arg_int("limit", 20))})

    @app.route("/api/discover/stop", methods=["POST"])
    @_rate_limit_decorator(event="api_discover_stop")
    @require_auth
    def api_discover_stop() -> Any:
        body = request.get_json(silent=True) or {}
        job_id = (body.get("job_id") or request.args.get("job_id") or "").strip()
        job = DISCOVER_JOBS.get(job_id)
        if not job:
            return jsonify({"error": "unknown job_id"}), 404
        job.stop()
        return jsonify({"job_id": job_id, "status": "stopping"})

    @app.route("/api/discover/stream", methods=["GET"])
    @_rate_limit_decorator(event="api_discover_stream")
    @require_auth
    def api_discover_stream() -> Any:
        """Server-Sent Events for a discoverer job.

        The browser opens `EventSource('/api/discover/stream?job_id=...')`
        and we keep the connection open, pushing one event per
        JSON line as the background worker discovers things. The
        stream closes when the job finishes (status=done|error|stopped).
        """
        job_id = (request.args.get("job_id") or "").strip()
        job = DISCOVER_JOBS.get(job_id)
        if not job:
            return jsonify({"error": "unknown job_id"}), 404

        def gen():
            # Initial event: tell the client the cursor so reconnects
            # can resume from the right offset.
            cursor = 0
            yield f"event: hello\ndata: {json.dumps({'job_id': job.job_id, 'status': job.status, 'cursor': cursor, 'case_id': job.case_id, 'seed': {'type': job.seed_type, 'value': job.seed_value}})}\n\n"
            last_status = job.status
            idle_ticks = 0
            while True:
                # Drain new events since cursor.
                while cursor < len(job.events):
                    ev = job.events[cursor]
                    cursor += 1
                    yield f"data: {json.dumps(ev)}\n\n"
                # Periodic comment keepalive so the proxy doesn't drop us.
                idle_ticks += 1
                if idle_ticks >= STREAM.heartbeat_idle_ticks:
                    yield f": keepalive {int(time.time())}\n\n"
                    idle_ticks = 0
                # Job ended → send a final 'closed' event and stop.
                if job.status in ("done", "error", "stopped") and cursor >= len(job.events):
                    yield f"event: closed\ndata: {json.dumps({'status': job.status, 'steps_done': job.steps_done, 'entities_seen': job.entities_seen, 'error': job.error})}\n\n"
                    return
                if job.status != last_status:
                    last_status = job.status
                time.sleep(STREAM.poll_interval_seconds)

        # SSE framing + no buffering so Flask doesn't accumulate events.
        return _sse_response(gen())

    # ------------------------------------------------- v1.3 deep-run stream
    # Recursive, scored, fusion-style cross-search that streams every
    # source result and every discovered selector as it lands — so the UI
    # populates within seconds instead of blocking on the slowest source.

    @app.route("/api/run/stream/start", methods=["POST"])
    @_rate_limit_decorator(event="api_run_stream_start")
    @require_auth
    def api_run_stream_start() -> Any:
        body = request.get_json(silent=True) or {}
        lan_ceiling: str | None = None
        if is_lan_run(body, str(body.get("query") or "")):
            verdict = lan_guard(body)
            if not verdict.permitted:
                resp_body, status = verdict.to_response()
                return jsonify(resp_body), status
            lan_ceiling = verdict.max_contact
        q = validate_query(str(body.get("query") or ""))
        try:
            max_depth = PIVOT.clamp_depth(body.get("max_depth", PIVOT.max_depth))
            max_steps = PIVOT.clamp_steps(body.get("max_steps", PIVOT.max_steps))
            max_entities = PIVOT.clamp_entities(body.get("max_entities", PIVOT.max_entities))
            deadline_s = PIVOT.clamp_deadline(body.get("deadline_s", PIVOT.deadline_seconds))
            target_timeout = PIVOT.clamp_deadline(
                body.get("target_timeout_s", PIVOT.per_target_timeout_seconds)
            )
            parallel = PIVOT.clamp_parallel(body.get("parallel", PIVOT.parallel))
        except (TypeError, ValueError):
            return jsonify({"error": "numeric bound expected"}), 400

        # One case spans the whole cross-search when the store is available.
        case_id: Any = None
        if case_store is not None:
            try:
                case_id = case_store.create_case(
                    query=q.normalised,
                    query_type=q.type,
                    notes=f"deep-run seed={q.type}:{q.normalised}",
                )
            except Exception as e:
                log.warning("deep-run case create failed, running ephemeral: %s", e)

        grant = grant_from_request(body, q.normalised, lan_ceiling)
        job = _RunStreamJob(_new_stream_job_id(), q.normalised, q.type or "any", case_id)
        RUN_STREAM_JOBS.register(job.job_id, job)

        async def _drive() -> None:
            # Build the Orchestrator off the event loop: loading the
            # sanctions index and source YAMLs is seconds of synchronous
            # CPU that would otherwise stall every other job on the loop.
            orchestrator = await asyncio.to_thread(Orchestrator)
            engine = PivotEngine(
                runner=orchestrator,
                sink=job.sink,
                config=PIVOT,
                policy=PIVOT.policy,
                max_depth=max_depth,
                max_steps=max_steps,
                max_entities=max_entities,
                per_target_timeout=target_timeout,
                deadline_seconds=deadline_s,
                parallel=parallel,
                case_id=job.case_id,
                should_stop=job.should_stop,
                persist=case_store is not None,
                grant=grant,
            )
            await engine.run(job.query_type, job.query)

        asyncio.run_coroutine_threadsafe(_drive(), _background_loop)
        return jsonify({
            "job_id": job.job_id,
            "case_id": job.case_id,
            "status": job.status,
            "query": job.query,
            "query_type": job.query_type,
            "stream_url": f"/api/run/stream?job_id={job.job_id}",
            "max_depth": max_depth,
            "max_steps": max_steps,
        })

    @app.route("/api/run/stream/stop", methods=["POST"])
    @_rate_limit_decorator(event="api_run_stream_stop")
    @require_auth
    def api_run_stream_stop() -> Any:
        body = request.get_json(silent=True) or {}
        job_id = (body.get("job_id") or request.args.get("job_id") or "").strip()
        job = RUN_STREAM_JOBS.get(job_id)
        if job is None:
            return jsonify({"error": "unknown job_id"}), 404
        job.stop()
        return jsonify({"job_id": job_id, "status": "stopping"})

    @app.route("/api/run/stream", methods=["GET"])
    @_rate_limit_decorator(event="api_run_stream")
    @require_auth
    def api_run_stream() -> Any:
        job_id = (request.args.get("job_id") or "").strip()
        job = RUN_STREAM_JOBS.get(job_id)
        if job is None:
            return jsonify({"error": "unknown job_id"}), 404

        def gen():
            cursor = 0
            yield (
                "event: hello\n"
                f"data: {json.dumps({'job_id': job.job_id, 'case_id': job.case_id, 'query': job.query, 'query_type': job.query_type})}\n\n"
            )
            idle_ticks = 0
            while True:
                while cursor < len(job.sink.events):
                    ev = job.sink.events[cursor]
                    cursor += 1
                    yield f"data: {json.dumps(ev)}\n\n"
                idle_ticks += 1
                if idle_ticks >= STREAM.heartbeat_idle_ticks:
                    yield f": keepalive {int(time.time())}\n\n"
                    idle_ticks = 0
                if job.done and cursor >= len(job.sink.events):
                    # Keep the stream open while slow CLI tools (whatweb,
                    # urlcrazy, …) are still running in the background so their
                    # real results stream in instead of a fake timeout card.
                    if pending_system_app_tasks() > 0:
                        yield f": waiting {pending_system_app_tasks()} slow tool(s)…\n\n"
                        time.sleep(STREAM.poll_interval_seconds)
                        continue
                    yield (
                        "event: closed\n"
                        f"data: {json.dumps({'status': job.status, 'case_id': job.case_id, 'error': job.sink.error})}\n\n"
                    )
                    return
                time.sleep(STREAM.poll_interval_seconds)

        return _sse_response(gen())

    # ------------------------------------------------- streaming LLM analysis
    # Re-run an intelligence assessment against a chosen local model and
    # stream it to the UI (thinking + content) so a slow qwen-on-CPU model
    # doesn't look frozen. The model name is treated as hostile and validated
    # server-side against the actual ollama model list.
    @app.route("/api/analyze/stream", methods=["POST"])
    @_rate_limit_decorator(event="api_analyze_stream")
    @require_auth
    def api_analyze_stream() -> Any:
        body = request.get_json(silent=True) or {}
        q = validate_query(str(body.get("query") or ""))
        model = (body.get("model") or "").strip() or None
        observations = body.get("observations")
        if not isinstance(observations, list):
            observations = []
        timeout = PIVOT.clamp_deadline(
            float(body.get("timeout_s", LLM_REQUEST_TIMEOUT))
        )

        q_in = queue.Queue(maxsize=64)

        def _run() -> None:
            try:
                prompt = f"Produce an intelligence assessment of the target '{q.normalised}'."
                # graph_rag_search: contexto rankeado por la query para la
                # IA local. Fail-soft: si no hay grafo, el prompt va intacto.
                block = _graph_rag_block(f"assess {q.normalised}")
                if block:
                    prompt += "\n\n" + block
                for chunk in orch.llm.stream(
                    prompt,
                    context=observations, model=model, request_timeout=timeout,
                ):
                    q_in.put(chunk)
            except Exception:
                # CWE-209: log the detail server-side, stream a generic error.
                log.exception("analyze stream failed")
                q_in.put({"kind": "error", "text": "analysis failed; see server logs"})
            finally:
                q_in.put({"kind": "done"})

        threading.Thread(target=_run, daemon=True, name="estorides-analyze").start()

        def gen():
            yield (
                "event: hello\n"
                f"data: {json.dumps({'query': q.normalised, 'model': model or 'auto'})}\n\n"
            )
            while True:
                try:
                    chunk = q_in.get(timeout=STREAM.poll_interval_seconds)
                except queue.Empty:
                    yield f": keepalive {int(time.time())}\n\n"
                    continue
                if chunk.get("kind") == "done":
                    yield "event: closed\ndata: {}\n\n"
                    return
                yield f"data: {json.dumps(chunk)}\n\n"

        return _sse_response(gen())

    return app


# The web server is sync (Flask). The discoverer needs an asyncio
# loop. We start a long-lived daemon thread that owns a loop and
# use `asyncio.run_coroutine_threadsafe` from the request handlers
# above to dispatch `start_discover` into it. This avoids spinning
# up a new loop per request and keeps the SSE writer in the same
# loop that the discoverer task runs in.


def _serve_loop() -> None:
    global _background_loop
    _background_loop = asyncio.new_event_loop()
    asyncio.set_event_loop(_background_loop)
    try:
        _background_loop.run_forever()
    finally:
        _background_loop.close()

_background_loop: asyncio.AbstractEventLoop = None  # type: ignore[assignment]
threading.Thread(target=_serve_loop, daemon=True, name="estorides-discoverer").start()


def _shape_for_ui(result: dict[str, Any]) -> dict[str, Any]:
    """Trim raw responses for the UI and reformat observations."""
    obs = []
    for o in result.get("observations", []):
        obs.append({
            "source": o["source"],
            "category": o["category"],
            "description": o["description"],
            "parser": o["parser"],
            "parsed": o.get("parsed"),
            "meta": o.get("meta"),
        })
    recon = result.get("recon_tiers", {}) or {}
    return {
        "query": result.get("query"),
        "generated_at": result.get("generated_at"),
        "sources_queried": result.get("sources_queried"),
        "sources_succeeded": result.get("sources_succeeded"),
        "observations": obs,
        "entities": result.get("entities", []),
        "graph": result.get("graph", {}),
        "analysis": result.get("analysis", {}),
        "tiers": recon.get("tiers", {}),
        "tier_summary": recon.get("tier_summary", {}),
    }


if __name__ == "__main__":
    app = create_app()
    # The dev server is only for local exploration. Production deployments
    # should run gunicorn (see wsgi.py) — the Werkzeug debugger is RCE on
    # a network port and the dev server is single-threaded.
    log.warning(
        "Running Flask dev server on %s:%d (debug=off). "
        "For production use gunicorn: 'gunicorn -w 4 wsgi:app'.",
        FLASK_HOST, FLASK_PORT,
    )
    app.run(host=FLASK_HOST, port=FLASK_PORT, debug=False)
