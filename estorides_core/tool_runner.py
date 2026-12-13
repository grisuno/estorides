"""
estorides_core.tool_runner
==========================
Sandboxed execution of local CLI tools (``spec/tool_runner.md``).

Argument lists only, allowlisted binaries, minimal environment, no stdin,
output capped while reading, and the whole process group is killed when the
tool ends, times out or reaches the cap. POSIX only.
"""
from __future__ import annotations

import contextlib
import hashlib
import logging
import os
import re
import selectors
import shutil
import signal
import subprocess  # nosec B404 - argument lists only, see module docstring
import time
import uuid
from collections.abc import Callable
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import IO, Any, cast

from .config import TOOL_ENV_ALLOWLIST, TOOL_MAX_OUTPUT_BYTES, TOOL_TIMEOUT
from .tool_catalog import find_tool

log = logging.getLogger("estorides.tool_runner")

SHELL_METACHAR_RE = re.compile(r"[;|`$()\n\r]")

_MAX_TIMEOUT_S = 3600
_READ_CHUNK = 65_536
_POLL_S = 0.1
# How long to keep reading after the tool exits: enough to collect buffered
# output, short enough that a background child cannot hold the run.
_EXIT_GRACE_S = 0.3


class ToolError(Exception):
    pass


class ToolNotAllowedError(ToolError):
    pass


class ToolInjectionError(ToolError):
    pass


class ToolNotFoundError(ToolError):
    pass


class ToolTimeoutError(ToolError):
    pass


@dataclass(frozen=True)
class ToolResult:
    tool_name: str
    exit_code: int
    stdout: str
    stderr: str
    duration_s: float
    parsed_entities: list[dict[str, Any]]
    confidence: float
    raw_output_sha1: str
    truncated: bool = False
    error_code: str | None = None
    error_message: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ToolErrorResult:
    tool_name: str
    error_code: str
    message: str
    exit_code: int | None
    duration_s: float

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _check_injection(args: list[str]) -> None:
    for arg in args:
        if not isinstance(arg, str):
            raise ToolInjectionError(f"arg is not a string: {arg!r}")
        if SHELL_METACHAR_RE.search(arg):
            raise ToolInjectionError(
                f"shell metacharacter in arg: {arg!r}"
            )


def _resolve_binary(tool_name: str) -> str:
    path = shutil.which(tool_name)
    if path is None:
        raise ToolNotFoundError(f"binary not found: {tool_name}")
    return path


def _check_allowlist(tool_name: str) -> None:
    if find_tool(tool_name) is None:
        raise ToolNotAllowedError(
            f"tool not in allowlist: {tool_name}"
        )


def _parse_entities_generic(stdout: str, tool_name: str) -> list[dict[str, Any]]:
    from .entity_extraction import detect_query_type
    entities: list[dict[str, Any]] = []
    for line in stdout.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        for pattern in (
            r"\b(?:[0-9]{1,3}\.){3}[0-9]{1,3}\b",
            r"\b(?:[A-Fa-f0-9]{1,4}:){2,7}[A-Fa-f0-9]{1,4}\b",
            r"\b(?:[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?\.)+[A-Za-z]{2,24}\b",
            r"\b[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[A-Za-z]{2,24}\b",
            r"\b(?:AKIA|ghp|ghs|gho)_[A-Za-z0-9]{20,}\b",
        ):
            for m in re.finditer(pattern, line):
                val = m.group(0)
                qtype = detect_query_type(val)
                if qtype:
                    entities.append(
                        {
                            "type": qtype,
                            "value": val,
                            "confidence": 0.5,
                            "source": tool_name,
                            "raw": line,
                        }
                    )
    return entities


# Public alias: system_app_sources reuses this scanner as the fallback
# parser for tool output whose declared parser failed or returned nothing.
parse_entities_generic = _parse_entities_generic


_ANSI_RE = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")
_RUN_MARKER = "ESTORIDES_TOOL_RUN"


def _tool_env() -> dict[str, str]:
    """Environment for a tool: the allowlisted variables and nothing else."""
    return {k: v for k, v in os.environ.items() if k in TOOL_ENV_ALLOWLIST}


@dataclass(frozen=True)
class _Captured:
    """Raw outcome of one process."""

    exit_code: int
    stdout: bytes
    stderr: bytes
    truncated: bool
    cut_at_cap: bool


def _last_words(stdout: str) -> str | None:
    """Last line with text: where tools that never use stderr say what failed."""
    lines = [line.strip() for line in _ANSI_RE.sub("", stdout[-4000:]).splitlines()]
    return next((line[:300] for line in reversed(lines) if line), None)


def _kill_strays(marker: str) -> None:
    """Kill what the tool left running in other sessions, such as a daemon.

    Every process it started inherits the marker in its environment. One the
    person had running from before does not have it and is left alone."""
    needle = f"{_RUN_MARKER}={marker}".encode()
    for _ in range(3):  # one may start another while we look
        found = False
        for entry in Path("/proc").glob("[0-9]*"):
            with contextlib.suppress(OSError):
                if needle in (entry / "environ").read_bytes().split(b"\0"):
                    found = True
                    os.kill(int(entry.name), signal.SIGKILL)
        if not found:
            return
        time.sleep(0.05)


def _kill_group(proc: subprocess.Popen[bytes]) -> None:
    """Kill the tool and every child still in its process group."""
    with contextlib.suppress(ProcessLookupError, PermissionError):
        os.killpg(proc.pid, signal.SIGKILL)


def _never() -> bool:
    return False


@dataclass(frozen=True)
class ToolLimits:
    """How long a run waits for its tools, and whether it was stopped.

    Without `wait_s` the run does not wait: tools finish on their own time."""

    wait_s: float | None = None
    should_stop: Callable[[], bool] = _never


class ToolStopped(subprocess.TimeoutExpired):
    """The run was stopped while the tool was working."""


def _read_streams(
    proc: subprocess.Popen[bytes], cap: int, deadline: float,
    should_stop: Callable[[], bool] = _never,
) -> tuple[bytes, bytes, bool, bool]:
    """Read both pipes up to `cap` bytes each.

    Returns ``(stdout, stderr, truncated, cut_at_cap)``. Reaching the cap on
    stdout stops the read; stderr is drained so a noisy tool can finish.
    Raises ``subprocess.TimeoutExpired`` at `deadline` and :class:`ToolStopped`
    when stopped, both with what was read so far."""
    out, err = bytearray(), bytearray()
    truncated = False
    exit_seen: float | None = None
    with selectors.DefaultSelector() as sel:
        sel.register(cast("IO[bytes]", proc.stdout), selectors.EVENT_READ, out)
        sel.register(cast("IO[bytes]", proc.stderr), selectors.EVENT_READ, err)
        while sel.get_map():
            now = time.monotonic()
            if now >= deadline:
                raise subprocess.TimeoutExpired(proc.args, 0, bytes(out), bytes(err))
            if should_stop():
                raise ToolStopped(proc.args, 0, bytes(out), bytes(err))
            if proc.poll() is not None:
                exit_seen = exit_seen if exit_seen is not None else now
                if now - exit_seen >= _EXIT_GRACE_S:
                    break
            for key, _events in sel.select(min(_POLL_S, deadline - now)):
                chunk = os.read(key.fd, _READ_CHUNK)
                if not chunk:
                    sel.unregister(key.fileobj)
                    continue
                buffer: bytearray = key.data
                room = cap - len(buffer)
                buffer += chunk[:room]
                if len(chunk) > room:
                    truncated = True
                    if buffer is out:
                        return bytes(out), bytes(err), True, True
    return bytes(out), bytes(err), truncated, False


def _capture(
    cmd: list[str], *, timeout: float, cap: int, cwd: str | None, should_stop: Callable[[], bool] = _never,
) -> _Captured:
    """Run `cmd` in its own session. Raises OSError or TimeoutExpired."""
    deadline = time.monotonic() + timeout
    marker = uuid.uuid4().hex
    with subprocess.Popen(  # noqa: S603  # nosec B603 - allowlisted argument list
        cmd,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        bufsize=0,
        cwd=cwd,
        env={**_tool_env(), _RUN_MARKER: marker},
        start_new_session=True,
    ) as proc:
        try:
            out, err, truncated, cut = _read_streams(proc, cap, deadline, should_stop)
            if not cut:
                # Pipes closed but the process may still be running.
                proc.wait(timeout=deadline - time.monotonic())
        finally:
            _kill_group(proc)
            _kill_strays(marker)
        return _Captured(proc.wait(), out, err, truncated, cut)


def run_tool(
    tool_name: str,
    args: list[str],
    target: str = "",
    timeout: int | None = None,
    max_output_bytes: int = TOOL_MAX_OUTPUT_BYTES,
    cwd: str | None = None,
    should_stop: Callable[[], bool] = _never,
) -> ToolResult | ToolErrorResult:
    """Run an allowlisted tool. Failures are values, never exceptions."""
    start = time.monotonic()

    def fail(code: str, message: str) -> ToolErrorResult:
        return ToolErrorResult(
            tool_name=tool_name, error_code=code, message=message,
            exit_code=None, duration_s=time.monotonic() - start,
        )

    try:
        _check_allowlist(tool_name)
    except ToolNotAllowedError as exc:
        log.warning("tool not allowed: %s", exc)
        return fail("TOOL_NOT_ALLOWED", str(exc))

    if not args:
        log.warning("tool %s called with empty args", tool_name)
        return fail("NO_ARGS", "no arguments provided for tool")

    try:
        _check_injection(args)
    except ToolInjectionError as exc:
        log.warning("injection detected in args for %s: %s", tool_name, exc)
        return fail("TOOL_INJECTION", str(exc))

    try:
        binary_path = _resolve_binary(tool_name)
    except ToolNotFoundError as exc:
        log.warning("tool binary not found: %s", exc)
        return fail("TOOL_NOT_FOUND", str(exc))

    effective_timeout = min(timeout if timeout is not None else TOOL_TIMEOUT, _MAX_TIMEOUT_S)
    if effective_timeout <= 0:
        return fail("TOOL_TIMEOUT", "the run had no time left to start it")
    log.info(
        "tool_runner: executing %s (target=%s, timeout=%ds)",
        tool_name, target, effective_timeout,
    )
    cut: tuple[str, str] | None = None
    try:
        captured = _capture(
            [binary_path, *args], timeout=effective_timeout, cap=max_output_bytes, cwd=cwd or None,
            should_stop=should_stop,
        )
    except subprocess.TimeoutExpired as exc:
        stopped = isinstance(exc, ToolStopped)
        cut = ("TOOL_STOPPED", "the run was stopped") if stopped else (
            "TOOL_TIMEOUT", f"tool exceeded {effective_timeout}s timeout")
        log.warning("tool_runner: %s %s for target=%s", tool_name,
                    "stopped" if stopped else f"timed out after {effective_timeout}s", target)
        if not exc.output:
            return fail(cut[0], cut[1])
        captured = _Captured(-1, exc.output, exc.stderr or b"", False, True)
    except OSError as exc:
        log.warning("tool_runner: OSError for %s: %s", tool_name, exc)
        return fail("TOOL_NOT_FOUND", str(exc))
    duration = time.monotonic() - start

    stdout_str = captured.stdout.decode(errors="replace")
    stderr_str = captured.stderr.decode(errors="replace")
    sha1 = hashlib.sha1(captured.stdout, usedforsecurity=False).hexdigest()  # nosec B324
    if captured.truncated:
        log.warning(
            "tool_runner: %s output truncated to %d bytes for target=%s",
            tool_name, max_output_bytes, target,
        )
    # Stopped by us at the cap: the output read so far is valid data.
    crashed = captured.exit_code != 0 and not captured.cut_at_cap
    if crashed:
        log.warning(
            "tool_runner: %s exited with code %d for target=%s (duration=%.2fs)",
            tool_name, captured.exit_code, target, duration,
        )

    entities = _parse_entities_generic(stdout_str, tool_name)
    confidence = min(1.0, len(entities) * 0.3)

    log.info(
        "tool_runner: %s finished for target=%s (exit=%d, entities=%d, sha1=%s)",
        tool_name,
        target,
        captured.exit_code,
        len(entities),
        sha1,
    )

    return ToolResult(
        tool_name=tool_name,
        exit_code=captured.exit_code,
        stdout=stdout_str,
        stderr=stderr_str,
        duration_s=duration,
        parsed_entities=entities,
        confidence=confidence,
        raw_output_sha1=sha1,
        truncated=captured.truncated,
        error_code=cut[0] if cut else "TOOL_CRASH" if crashed else None,
        error_message=cut[1] if cut else (stderr_str.strip() or _last_words(stdout_str)) if crashed else None,
    )
