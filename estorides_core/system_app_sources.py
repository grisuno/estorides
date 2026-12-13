"""
estorides_core.system_app_sources
=================================
Kali OSINT CLI tools as first-class sources (`kind: system_app`).

A system_app source is a YAML-declared local binary executed through the
existing :mod:`estorides_core.tool_runner` sandbox (allowlist, no shell,
injection blocking, timeouts, output caps) whose output is parsed and fed
into the **same** aggregation pipeline as HTTP sources: observations →
entity extraction → fusion → reliability scoring → recon tiers.

The YAML schema differs from HTTP sources (`tool.binary` + `tool.args`
instead of `tool.url` + `tool.params`) — one registry, two origin kinds,
zero special-casing downstream.

Public surface:

    KIND_SYSTEM_APP        "system_app" origin kind constant
    SystemAppResult        frozen dataclass, JSON-serialisable
    is_system_app          kind/binary predicate
    tool_available         shutil.which wrapper (monkeypatchable)
    render_args            {query}/{outdir} template substitution, pure
    parse_tool_output      parser dispatch with never-raise contract
    execute                full run: sandbox + parse + audit metadata
"""
from __future__ import annotations

import logging
import platform
import re
import shutil
import tempfile
import time
from collections.abc import Callable
from dataclasses import asdict, dataclass, replace
from pathlib import Path
from typing import Any

from .config import TOOL_MAX_OUTPUT_BYTES, TOOL_TIMEOUT
from .declarative_parser import parser_for
from .tool_catalog import all_args, find_tool
from .tool_runner import ToolErrorResult, run_tool

log = logging.getLogger("estorides.system_app_sources")

KIND_SYSTEM_APP: str = "system_app"
KIND_HTTP_API: str = "http_api"

# Set aside, at most, for `report_args`.
_REPORT_SECONDS = 60

_PLACEHOLDER_RE = re.compile(r"\{([^{}]+)\}")


class OptionInjectionError(ValueError):
    """The query would be read by the tool as a command-line option."""


# ------------------------------------------------------------------ result ----
@dataclass(frozen=True)
class SystemAppResult:
    """Normalised outcome of one system_app tool invocation.

    Mirrors the contract in ``spec/system_app_sources.md``: failures are
    values, never exceptions."""

    source_name: str
    tool_name: str
    success: bool
    exit_code: int
    stdout: str
    stderr: str
    duration_s: float
    parsed: Any = None
    # The text that was parsed: the output file, or what it printed.
    answer: str = ""
    raw_output_sha1: str = ""
    truncated: bool = False
    error_code: str | None = None
    error_message: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


# ---------------------------------------------------------------- helpers ----
def is_system_app(source: Any) -> bool:
    """True when a source dict is a system_app (or has a binary tool)."""
    if not isinstance(source, dict):
        return False
    if source.get("kind") == KIND_SYSTEM_APP:
        return True
    tool = source.get("tool")
    return isinstance(tool, dict) and bool(tool.get("binary"))


def tool_available(binary: str) -> bool:
    """Resolve a binary on the filesystem (shutil.which)."""
    return shutil.which(binary) is not None


def render_args(args: list[Any], query: str, outdir: str) -> list[str]:
    """Substitute ``{query}``/``{outdir}`` placeholders in an args template.

    Unknown placeholders are left verbatim (same contract as the HTTP
    ``_safe_format``). Non-string template elements are programmer error
    and raise ``ValueError`` — a silently stringified int is a typo that
    must be caught at source-authoring time, not at exec time.

    A query starting with ``-`` raises :class:`OptionInjectionError`: no
    selector looks like that, and the tool would obey it as a flag.
    """
    if query.lstrip().startswith("-"):
        raise OptionInjectionError("query starts with '-' and would be read as a tool option")
    rendered: list[str] = []
    for arg in args:
        if not isinstance(arg, str):
            raise ValueError(f"tool.args element is not a string: {arg!r}")

        def repl(m: re.Match[str]) -> str:
            placeholder = m.group(1)
            if placeholder == "query":
                return query
            if placeholder == "outdir":
                return outdir
            return m.group(0)

        rendered.append(_PLACEHOLDER_RE.sub(repl, arg))
    return rendered


def _output_path(template: object, query: str, outdir: str) -> Path | None:
    """Resolve `output_file`, or None unless it is a file inside `outdir`."""
    if not template:
        return None
    path = Path(outdir, render_args([str(template)], query, outdir)[0]).resolve()
    return path if path.is_relative_to(Path(outdir).resolve()) and path.is_file() else None


def _read_capped(path: Path, cap: int) -> str:
    """Read a file, capped at ``cap`` bytes, UTF-8 with replacement."""
    try:
        with open(path, "rb") as fh:
            data = fh.read(cap)
    except OSError:
        return ""
    return data.decode("utf-8", errors="replace")


# -------------------------------------------------------------- dispatch ----
def parse_tool_output(
    source_name: str,
    parser: Callable[[Any], Any],
    data: Any,
    *,
    fallback_text: str = "",
) -> list[Any]:
    """Parse tool output with the declared parser; never raises.

    A parser that returns a non-list is wrapped; an empty/None parse falls
    back to the generic entity scanner over the raw text so a tool with a
    broken/unknown parser still yields entities.
    """
    from .tool_runner import parse_entities_generic

    try:
        parsed = parser(data)
    except Exception as exc:
        log.debug("tool parser failed for %s: %s", source_name, exc)
        parsed = None
    if parsed is None:
        parsed = []
    elif not isinstance(parsed, list):
        parsed = [parsed]
    if not parsed and fallback_text:
        return parse_entities_generic(fallback_text, source_name)
    return parsed


# --------------------------------------------------------------- execute ----
def execute(
    source: dict[str, Any],
    query: str,
    *,
    timeout: int | None = None,
    max_output_bytes: int = TOOL_MAX_OUTPUT_BYTES,
    _runner: Callable[..., Any] = run_tool,
) -> SystemAppResult:
    """Execute one system_app source through the tool_runner sandbox.

    Failures (missing binary, not allowlisted, wrong platform, injection,
    timeout, crash) are ``SystemAppResult`` values — never exceptions.
    ``{outdir}`` renders into a fresh private TemporaryDirectory that is
    removed after parsing.
    """
    name = str(source.get("name") or "unnamed_source")
    tool = source.get("tool")
    if not isinstance(tool, dict):
        tool = {}
    binary = str(tool.get("binary") or "")
    t0 = time.monotonic()

    def fail(code: str, message: str) -> SystemAppResult:
        return SystemAppResult(
            source_name=name,
            tool_name=binary,
            success=False,
            exit_code=-1,
            stdout="",
            stderr="",
            duration_s=time.monotonic() - t0,
            parsed=None,
            raw_output_sha1="",
            truncated=False,
            error_code=code,
            error_message=message,
        )

    if not binary:
        log.warning("system_app source %s declares no tool.binary", name)
        return fail("NO_BINARY", "source declares no tool.binary")
    spec = find_tool(binary)
    if spec is None:
        log.warning("system_app source %s: tool not in the catalog: %s", name, binary)
        return fail("TOOL_NOT_ALLOWED", f"tool not in the catalog: run `estorides tool trust {binary}`")
    refused = spec.refused_arg(all_args(tool))
    if refused is not None:
        log.warning("system_app source %s: refused argument: %s", name, refused)
        return fail("ARG_NOT_ALLOWED", refused)
    if not tool_available(binary):
        log.warning("system_app source %s: binary not found: %s", name, binary)
        return fail("TOOL_NOT_FOUND", f"binary not found on system: {binary}")
    declared_os = str(source.get("os") or "any").strip().lower()
    host_os = platform.system().lower()
    if declared_os != "any" and declared_os != host_os:
        log.warning(
            "system_app source %s declares os=%r but host is %r",
            name, declared_os, host_os,
        )
        return fail(
            "UNSUPPORTED_PLATFORM",
            f"source requires os={declared_os}, host is {host_os}",
        )

    with tempfile.TemporaryDirectory(prefix="estorides_tool_") as outdir:
        try:
            args = render_args(list(tool.get("args") or []), query, outdir)
            report_args = render_args(list(tool.get("report_args") or []), query, outdir)
        except OptionInjectionError as exc:
            log.warning("system_app source %s: rejected flag-like query %r", name, query)
            return fail("OPTION_INJECTION", str(exc))
        def call(arguments: list[str], seconds: int | None) -> Any:
            return _runner(binary, arguments, target=query, timeout=seconds,
                           max_output_bytes=max_output_bytes, cwd=outdir)

        if report_args:
            # The results are in the tool's own database: ask for them even
            # when the search ran out of time, with time set aside for it.
            total = TOOL_TIMEOUT if timeout is None else timeout
            reserved = min(_REPORT_SECONDS, total // 4)
            result = call(args, total - reserved)
            if result.error_code in (None, "TOOL_TIMEOUT"):
                cut = result.error_code is not None
                result = call(report_args, reserved)
                if cut and not isinstance(result, ToolErrorResult):
                    result = replace(result, truncated=True)
        else:
            result = call(args, timeout)
        if isinstance(result, ToolErrorResult):
            return SystemAppResult(
                source_name=name,
                tool_name=binary,
                success=False,
                exit_code=result.exit_code if result.exit_code is not None else -1,
                stdout="",
                stderr="",
                duration_s=result.duration_s,
                parsed=None,
                raw_output_sha1="",
                truncated=False,
                error_code=result.error_code,
                error_message=result.message,
            )
        stdout = result.stdout
        data: Any = stdout
        outfile = _output_path(tool.get("output_file"), query, outdir)
        if outfile is not None:
            data = _read_capped(outfile, max_output_bytes)
        parsed = parse_tool_output(
            name, parser_for(source), data,
            # A declared reader that finds nothing means nothing was found;
            # scanning the text would report the tool's own banner.
            fallback_text="" if source.get("parse") else stdout,
        )
        return SystemAppResult(
            source_name=name,
            tool_name=binary,
            success=result.error_code is None,
            exit_code=result.exit_code,
            stdout=stdout,
            stderr=result.stderr,
            duration_s=result.duration_s,
            parsed=parsed,
            answer=data,
            raw_output_sha1=result.raw_output_sha1,
            truncated=result.truncated,
            error_code=result.error_code,
            error_message=result.error_message,
        )
