"""
estorides_web_sources
=====================
Source catalog slice: the manager page and the CRUD over the operator's YAMLs.

Imported lazily by ``create_app``, like ``estorides_web_tools``. The registry
does the work; here live only HTTP codes, auth and the audit trail. See
``spec/user_catalog.md``.
"""
from __future__ import annotations

import asyncio
from typing import Any

from flask import Blueprint, Response, current_app, jsonify, render_template, request

from estorides_core.audit import audit_log
from estorides_core.contact_gate import grant_from_request
from estorides_core.lan_web import guard, is_lan_request
from estorides_core.parsers import PARSERS
from estorides_core.source_loader import Source, SourceRegistry, dump_yaml
from estorides_core.source_schema import (
    SELECTOR_TYPES,
    SourceInvalid,
    SourceIssue,
    compact_source,
    source_json_schema,
)
from estorides_core.source_trial import read_sample, try_source
from estorides_core.user_catalog import parse_yaml_documents
from estorides_core.validation import validate_query
from estorides_core.web_security import AUTH_META, require_auth
from estorides_web import _client_ip, _rate_limit_decorator

MAX_YAML_CHARS = 65_536
MAX_SAMPLE_CHARS = 1_000_000

sources_bp = Blueprint("sources", __name__)


def _registry() -> SourceRegistry:
    registry: SourceRegistry = current_app.extensions["estorides_orchestrator"].registry
    return registry


def _body() -> object:
    """The source in the request: the JSON itself, or the text under `yaml`."""
    return _source_in(request.get_json(silent=True))


def _source_in(body: object) -> object:
    if not isinstance(body, dict) or "yaml" not in body:
        return body
    text = body["yaml"]
    if not isinstance(text, str) or len(text) > MAX_YAML_CHARS:
        raise SourceInvalid([SourceIssue("(file)", "is not a text of reasonable size", "Paste one source.")])
    docs = parse_yaml_documents(text)
    if len(docs) != 1:
        raise SourceInvalid([SourceIssue("(file)", "must hold exactly one source", "Import them one by one.")])
    return docs[0]


def _audit(action: str, name: str) -> None:
    audit_log.query(action, remote_ip=_client_ip(), method=request.method,
                    path=request.path, query=name, status="ok")


@sources_bp.errorhandler(SourceInvalid)
def _invalid(exc: SourceInvalid) -> Any:
    return jsonify({"error": "invalid-source-config", "issues": [i.to_dict() for i in exc.issues]}), 400


@sources_bp.errorhandler(KeyError)
def _unknown(_exc: KeyError) -> Any:
    return jsonify({"error": "unknown source"}), 404


@sources_bp.route("/admin/sources")
@require_auth
def admin_sources() -> Any:
    """Render the source manager page."""
    gate = current_app.extensions.get("estorides_auth")
    token = gate.auth_meta_for_index() if gate is not None else None
    return render_template(
        "source_manager.html", categories=_registry().categories(), parsers=sorted(PARSERS),
        selector_types=sorted(SELECTOR_TYPES), **{AUTH_META.replace("-", "_"): token or ""})


@sources_bp.route("/api/sources/yaml", methods=["GET"])
@_rate_limit_decorator(event="api_sources_yaml_list")
@require_auth
def api_sources_yaml_list() -> Any:
    """Every source, disabled ones included, and the files with problems."""
    registry = _registry()
    sources = [{**s, "origin": registry.origin(s["name"])} for s in registry.catalog()]
    return jsonify({"sources": sources, "total": len(sources), "problems": registry.problems})


@sources_bp.route("/api/sources/yaml", methods=["POST"])
@_rate_limit_decorator(event="api_sources_yaml_create")
@require_auth
def api_sources_yaml_create() -> Any:
    source = _registry().save(_body(), web=True)
    _audit("api_sources_yaml_create", source["name"])
    return jsonify({"created": source["name"], "source": source}), 201


@sources_bp.route("/api/sources/yaml/<name>", methods=["PUT"])
@_rate_limit_decorator(event="api_sources_yaml_update")
@require_auth
def api_sources_yaml_update(name: str) -> Any:
    """Replace a source; a different `name` in the body renames it."""
    source = _registry().save(_body(), replaces=name, web=True)
    _audit("api_sources_yaml_update", name)
    return jsonify({"updated": source["name"], "source": source})


@sources_bp.route("/api/sources/yaml/<name>", methods=["DELETE"])
@_rate_limit_decorator(event="api_sources_yaml_delete")
@require_auth
def api_sources_yaml_delete(name: str) -> Any:
    result = _registry().remove(name)
    _audit("api_sources_yaml_delete", name)
    return jsonify({"deleted": name, "result": result})


@sources_bp.route("/api/sources/yaml/<name>/enabled", methods=["POST"])
@_rate_limit_decorator(event="api_sources_yaml_enabled")
@require_auth
def api_sources_yaml_enabled(name: str) -> Any:
    body = request.get_json(silent=True)
    enabled = body.get("enabled") if isinstance(body, dict) else None
    if not isinstance(enabled, bool):
        raise SourceInvalid([SourceIssue("enabled", "must be true or false", "Send true or false.")])
    source = _registry().set_enabled(name, enabled)
    _audit("api_sources_yaml_enabled", name)
    return jsonify({"updated": name, "source": source})


@sources_bp.route("/api/sources/yaml/<name>/export")
@_rate_limit_decorator(event="api_sources_yaml_export")
@require_auth
def api_sources_yaml_export(name: str) -> Any:
    source = {s["name"]: s for s in _registry().catalog()}[name]
    return Response(dump_yaml(source), mimetype="text/yaml", headers={
        "Content-Disposition": f'attachment; filename="{source["name"]}.yaml"'})


@sources_bp.route("/api/sources/validate", methods=["POST"])
@_rate_limit_decorator(event="api_sources_validate")
@require_auth
def api_sources_validate() -> Any:
    """Explain the problems of a source, or show the YAML it would become."""
    try:
        source, issues = _registry().check(_body(), web=True)
    except SourceInvalid as exc:
        source, issues = None, exc.issues
    return jsonify({"ok": source is not None, "issues": [i.to_dict() for i in issues],
                    "yaml": dump_yaml(source) if source is not None else "",
                    "source": compact_source(source) if source is not None else None})


def _checked(body: dict[str, Any]) -> Source:
    """The source of a trial, after every check a save from the web passes."""
    source, issues = _registry().check(_source_in(body.get("source", body)), web=True)
    if source is None:
        raise SourceInvalid(issues)
    return Source(source)


def _field(body: dict[str, Any], name: str) -> str:
    value = body.get(name)
    if not isinstance(value, str) or not value.strip() or len(value) > MAX_SAMPLE_CHARS:
        raise SourceInvalid([SourceIssue(name, "is empty or too long", "Write or paste a text.")])
    return value


def _json_body() -> dict[str, Any]:
    body = request.get_json(silent=True)
    return body if isinstance(body, dict) else {}


@sources_bp.route("/api/sources/preview", methods=["POST"])
@_rate_limit_decorator(event="api_sources_preview")
@require_auth
def api_sources_preview() -> Any:
    """Read pasted output with a source. Runs nothing."""
    body = _json_body()
    return jsonify(read_sample(_checked(body), _field(body, "sample")).to_dict())


@sources_bp.route("/api/sources/test", methods=["POST"])
@_rate_limit_decorator(event="api_sources_test")
@require_auth
def api_sources_test() -> Any:
    """Run a source once, saved or not, under the same gates as a run."""
    body = _json_body()
    source = _checked(body)
    query = validate_query(_field(body, "query")).normalised
    lan_ceiling = None
    if is_lan_request(body, query):
        verdict = guard(body)
        if not verdict.permitted:
            answer, status = verdict.to_response()
            return jsonify(answer), status
        lan_ceiling = verdict.max_contact
    grant = grant_from_request(body, query, lan_ceiling)
    _audit("api_sources_test", f"{source['name']} {query}")
    orchestrator = current_app.extensions["estorides_orchestrator"]
    return jsonify(asyncio.run(try_source(orchestrator, source, query, grant)).to_dict())


@sources_bp.route("/api/sources/schema")
@_rate_limit_decorator(event="api_sources_schema")
@require_auth
def api_sources_schema() -> Any:
    return jsonify(source_json_schema())
