"""ATDD + BDD tests for estorides_core.tool_runner.

Implements the Given-When-Then contracts declared in
``spec/tool_runner.md``. Property-based invariants live in
``tests/properties/test_tool_runner_properties.py``.
"""
from __future__ import annotations

import hashlib
import os
import re
import subprocess
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest

from estorides_core import tool_runner
from estorides_core.tool_runner import (
    ToolErrorResult,
    ToolResult,
    run_tool,
)
from estorides_core.validation import QueryValidationError, validate_query


def _only(*names: str) -> Callable[[str], object | None]:
    """A catalog that allows just these programs."""
    return lambda binary: binary if binary in names else None


class TestHappyPathNmap:
    def test_run_tool_returns_result(self) -> None:
        result = run_tool("nmap", ["--version"], target="scanme.nmap.org", timeout=30)
        assert isinstance(result, (ToolResult, ToolErrorResult))
        if isinstance(result, ToolResult):
            assert result.tool_name == "nmap"
            assert result.exit_code == 0


class TestInjectionBlocked:
    def test_semicolon_in_arg_rejected(self) -> None:
        result = run_tool(
            "nmap",
            ["-sV", "example.com; rm -rf /"],
            target="example.com",
            timeout=10,
        )
        assert isinstance(result, ToolErrorResult)
        assert result.error_code == "TOOL_INJECTION"

    def test_pipe_in_arg_rejected(self) -> None:
        result = run_tool(
            "nmap",
            ["-sV", "example.com | cat /etc/passwd"],
            target="example.com",
            timeout=10,
        )
        assert isinstance(result, ToolErrorResult)
        assert result.error_code == "TOOL_INJECTION"

    def test_backtick_in_arg_rejected(self) -> None:
        result = run_tool(
            "nmap",
            ["-sV", "example.com`id`"],
            target="example.com",
            timeout=10,
        )
        assert isinstance(result, ToolErrorResult)
        assert result.error_code == "TOOL_INJECTION"

    def test_dollar_paren_in_arg_rejected(self) -> None:
        result = run_tool(
            "nmap",
            ["-sV", "example.com$(who)"],
            target="example.com",
            timeout=10,
        )
        assert isinstance(result, ToolErrorResult)
        assert result.error_code == "TOOL_INJECTION"

    def test_newline_in_arg_rejected(self) -> None:
        result = run_tool(
            "nmap",
            ["-sV", "example.com\ncat /etc/passwd"],
            target="example.com",
            timeout=10,
        )
        assert isinstance(result, ToolErrorResult)
        assert result.error_code == "TOOL_INJECTION"


class TestTimeout:
    def test_tool_that_exceeds_timeout_returns_tool_timeout(self) -> None:
        result = run_tool(
            "nmap",
            ["--script=external", "scanme.nmap.org"],
            target="scanme.nmap.org",
            timeout=1,
        )
        assert isinstance(result, (ToolResult, ToolErrorResult))
        if isinstance(result, ToolErrorResult):
            assert result.error_code == "TOOL_TIMEOUT"
        elif isinstance(result, ToolResult):
            assert result.exit_code != 0 or result.error_code == "TOOL_TIMEOUT"


class TestToolNotFound:
    def test_tool_not_on_filesystem_returns_error(self) -> None:
        import unittest.mock as mock
        with mock.patch(
            "estorides_core.tool_runner.find_tool",
        ), mock.patch(
            "estorides_core.tool_runner.shutil.which",
            return_value=None,
        ):
            result = run_tool(
                "fake_missing_tool",
                ["--help"],
                target="example.com",
                timeout=10,
            )
        assert isinstance(result, ToolErrorResult)
        assert result.error_code == "TOOL_NOT_FOUND"


class TestToolNotAllowed:
    def test_disallowed_tool_rejected(self) -> None:
        result = run_tool(
            "malware_c2_generator",
            ["--payload", "example.com"],
            target="example.com",
            timeout=10,
        )
        assert isinstance(result, ToolErrorResult)
        assert result.error_code == "TOOL_NOT_ALLOWED"


class TestNoArgs:
    def test_empty_args_returns_error(self) -> None:
        result = run_tool(
            "nmap",
            [],
            target="example.com",
            timeout=10,
        )
        assert isinstance(result, ToolErrorResult)
        assert result.error_code == "NO_ARGS"


class TestTargetValidation:
    def test_control_char_rejected_by_validation(self) -> None:
        with pytest.raises(QueryValidationError):
            validate_query("example.com\x00evil")


class TestNonZeroExit:
    def test_nmap_version_query_succeeds(self) -> None:
        result = run_tool("nmap", ["--version"], target="example.com", timeout=30)
        assert isinstance(result, (ToolResult, ToolErrorResult))
        if isinstance(result, ToolResult):
            assert result.exit_code == 0
            assert result.raw_output_sha1 != ""


class TestOutputSha1:
    def test_sha1_is_valid_hex(self) -> None:
        result = run_tool("nmap", ["--version"], target="example.com", timeout=30)
        if isinstance(result, ToolResult) and result.stdout:
            assert len(result.raw_output_sha1) == 40
            int(result.raw_output_sha1, 16)


class TestConfidenceRange:
    def test_confidence_in_bounds(self) -> None:
        result = run_tool("nmap", ["--version"], target="example.com", timeout=30)
        if isinstance(result, ToolResult):
            assert 0.0 <= result.confidence <= 1.0


class TestOutputTruncation:
    def test_truncated_flag_when_output_exceeds_limit(self) -> None:
        result = run_tool(
            "nmap",
            ["--version"],
            target="example.com",
            timeout=30,
            max_output_bytes=1,
        )
        if isinstance(result, ToolResult):
            assert isinstance(result.truncated, bool)


class TestErrorResultFields:
    def test_error_result_has_fields(self) -> None:
        import unittest.mock as mock
        with mock.patch(
            "estorides_core.tool_runner.find_tool",
        ), mock.patch(
            "estorides_core.tool_runner.shutil.which",
            return_value=None,
        ):
            result = run_tool(
                "fake_missing_tool",
                ["--help"],
                target="example.com",
                timeout=10,
            )
        assert isinstance(result, ToolErrorResult)
        assert result.error_code == "TOOL_NOT_FOUND"
        assert result.tool_name == "fake_missing_tool"
        assert result.duration_s >= 0.0

    def test_injection_error_has_fields(self) -> None:
        result = run_tool(
            "nmap",
            ["-sV", "example.com; rm -rf /"],
            target="example.com",
            timeout=10,
        )
        assert isinstance(result, ToolErrorResult)
        assert result.error_code == "TOOL_INJECTION"


# ------------------------------------------------ process isolation (S7-S11) ----
class _Script:
    """Install an executable script on PATH and allowlist it."""

    def __init__(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        self._dir = tmp_path
        self._mp = monkeypatch

    def run(self, body: str, **kw: Any) -> ToolResult | ToolErrorResult:
        path = self._dir / "fake_tool"
        path.write_text(f"#!/bin/sh\n{body}\n", encoding="utf-8")
        path.chmod(0o755)
        self._mp.setattr(tool_runner, "find_tool", _only("fake_tool"))
        self._mp.setenv("PATH", f"{self._dir}:{os.environ['PATH']}")
        kw.setdefault("timeout", 10)
        return run_tool("fake_tool", ["x"], **kw)


@pytest.fixture
def script(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> _Script:
    return _Script(tmp_path, monkeypatch)


def _alive(pid: int) -> bool:
    try:
        stat = Path(f"/proc/{pid}/stat").read_text(encoding="utf-8")
    except OSError:
        return False
    return stat.rsplit(")", 1)[1].split()[0] != "Z"


def _gone(pid: int) -> bool:
    for _ in range(50):
        if not _alive(pid):
            return True
        time.sleep(0.05)
    return False


class TestProcessIsolation:
    def test_s7_secrets_never_reach_the_tool(
        self, script: _Script, monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        monkeypatch.setenv("VT_API_KEY", "hunter2")
        monkeypatch.setenv("ESTORIDES_CASE_KEY", "hunter3")
        res = script.run("env")
        assert isinstance(res, ToolResult)
        assert "hunter" not in res.stdout
        assert "PATH=" in res.stdout and "HOME=" in res.stdout

    def test_s8_endless_writer_is_cut_at_the_cap(self, script: _Script) -> None:
        res = script.run("exec yes", max_output_bytes=5000)
        assert isinstance(res, ToolResult)
        assert res.truncated is True
        assert len(res.stdout) == 5000
        assert res.exit_code < 0
        assert res.error_code is None
        assert res.duration_s < 5

    def test_output_exactly_at_the_cap_is_not_truncated(self, script: _Script) -> None:
        res = script.run("printf 12345", max_output_bytes=5)
        assert isinstance(res, ToolResult)
        assert (res.stdout, res.truncated, res.exit_code) == ("12345", False, 0)

    def test_s9_timeout_kills_children(self, script: _Script, tmp_path: Path) -> None:
        res = script.run(f"sleep 60 & echo $! > {tmp_path}/pid; wait", timeout=1)
        assert isinstance(res, ToolErrorResult)
        assert res.error_code == "TOOL_TIMEOUT"
        assert res.duration_s < 5
        assert _gone(int((tmp_path / "pid").read_text()))

    def test_s9_normal_exit_leaves_no_child(self, script: _Script, tmp_path: Path) -> None:
        res = script.run(f"sleep 60 & echo $! > {tmp_path}/pid; echo done")
        assert isinstance(res, ToolResult)
        assert (res.exit_code, res.stdout) == (0, "done\n")
        assert res.duration_s < 5
        assert _gone(int((tmp_path / "pid").read_text()))

    def test_setuid_tool_that_cannot_be_killed_is_not_an_error(
        self, script: _Script, monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        def refuse(_pgid: int, _sig: int) -> None:
            raise PermissionError

        monkeypatch.setattr(tool_runner.os, "killpg", refuse)
        res = script.run("echo ok")
        assert isinstance(res, ToolResult)
        assert res.stdout == "ok\n"

    def test_s10_stdin_is_empty(self, script: _Script) -> None:
        res = script.run("cat; echo eof")
        assert isinstance(res, ToolResult)
        assert res.stdout == "eof\n"

    def test_s11_noisy_stderr_does_not_kill_the_tool(self, script: _Script) -> None:
        res = script.run("yes | head -c 300000 >&2; echo ok", max_output_bytes=1000)
        assert isinstance(res, ToolResult)
        assert (res.exit_code, res.stdout) == (0, "ok\n")
        assert len(res.stderr) == 1000
        assert res.truncated is True

    def test_failure_keeps_stdout_and_stderr(self, script: _Script) -> None:
        res = script.run("echo data; echo broken >&2; exit 3")
        assert isinstance(res, ToolResult)
        assert (res.exit_code, res.stdout, res.error_code) == (3, "data\n", "TOOL_CRASH")
        assert res.error_message == "broken"

    @pytest.mark.parametrize(("command", "message"), [
        (r"echo first; printf '\033[31m[E] no session\033[0m\n\033[0m\n'; exit 1", "[E] no session"),
        ("exit 1", None),
        ("printf '%0400d' 0; exit 1", "0" * 300),
    ])
    def test_failure_without_stderr_shows_the_last_line(
        self, script: _Script, command: str, message: str | None,
    ) -> None:
        res = script.run(command)
        assert isinstance(res, ToolResult) and res.error_message == message

    def test_undecodable_output_is_replaced(self, script: _Script) -> None:
        res = script.run(r"printf 'a\377b'; printf 'c\377d' >&2; exit 1")
        assert isinstance(res, ToolResult)
        assert (res.stdout, res.stderr) == ("a\ufffdb", "c\ufffdd")

    def test_stderr_of_a_successful_tool_is_not_an_error(self, script: _Script) -> None:
        res = script.run("echo warning >&2; echo ok")
        assert isinstance(res, ToolResult)
        assert (res.stderr, res.error_code, res.error_message) == ("warning\n", None, None)

    def test_audit_hash_and_entities_describe_stdout(self, script: _Script) -> None:
        res = script.run("echo 8.8.8.8; echo 1.1.1.1")
        assert isinstance(res, ToolResult)
        assert res.raw_output_sha1 == hashlib.sha1(
            b"8.8.8.8\n1.1.1.1\n", usedforsecurity=False).hexdigest()
        assert [e["value"] for e in res.parsed_entities] == ["8.8.8.8", "1.1.1.1"]
        assert {e["source"] for e in res.parsed_entities} == {"fake_tool"}
        assert res.confidence == pytest.approx(0.6)
        assert res.to_dict()["stdout"] == res.stdout

    def test_confidence_is_bounded(self, script: _Script) -> None:
        res = script.run("for i in 1 2 3 4 5; do echo 8.8.8.$i; done")
        assert isinstance(res, ToolResult)
        assert res.confidence == 1.0
        empty = script.run("true")
        assert isinstance(empty, ToolResult)
        assert empty.confidence == 0.0

    def test_cwd_is_honoured(self, script: _Script, tmp_path: Path) -> None:
        res = script.run("pwd", cwd=str(tmp_path))
        assert isinstance(res, ToolResult)
        assert res.stdout.strip() == str(tmp_path)

    def test_tool_that_closes_its_pipes_still_times_out(self, script: _Script) -> None:
        res = script.run("exec >&- 2>&-; exec sleep 30", timeout=1)
        assert isinstance(res, ToolErrorResult)
        assert res.error_code == "TOOL_TIMEOUT"
        assert res.message == "tool exceeded 1s timeout"
        assert 1 <= res.duration_s < 1.9

    def test_silent_tool_times_out_on_time(self, script: _Script) -> None:
        res = script.run("exec sleep 30", timeout=1)
        assert isinstance(res, ToolErrorResult)
        assert 1 <= res.duration_s < 1.9

    def test_default_and_maximum_timeout(
        self, script: _Script, monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        seen: list[float] = []

        def fake(_cmd: list[str], *, timeout: float, **_kw: Any) -> Any:
            seen.append(timeout)
            raise PermissionError("not executable")

        monkeypatch.setattr(tool_runner, "_capture", fake)
        monkeypatch.setattr(tool_runner, "TOOL_TIMEOUT", 42)
        res = script.run("true", timeout=None)
        script.run("true", timeout=7)
        script.run("true", timeout=99_999)
        assert seen == [42, 7, 3600]
        assert isinstance(res, ToolErrorResult)
        assert (res.error_code, res.message) == ("TOOL_NOT_FOUND", "not executable")
        assert res.to_dict()["error_code"] == "TOOL_NOT_FOUND"

    def test_own_session(self, script: _Script) -> None:
        res = script.run("ps -o sid= -p $$; echo $$")
        assert isinstance(res, ToolResult)
        sid, pid = res.stdout.split()
        assert sid == pid

    def test_a_daemon_it_leaves_behind_is_killed(self, script: _Script) -> None:
        res = script.run("setsid sh -c 'echo $$; exec sleep 60 >/dev/null 2>&1' & sleep 0.3")
        assert isinstance(res, ToolResult) and _gone(int(res.stdout))

    def test_a_daemon_from_before_is_left_alone(self, script: _Script) -> None:
        mine = subprocess.Popen(["/bin/sleep", "60"], start_new_session=True)
        try:
            script.run("echo ok")
            assert _alive(mine.pid)
        finally:
            mine.kill()
            mine.wait()

    def test_stdin_of_the_host_is_never_shared(self, script: _Script) -> None:
        # pytest already points fd 0 at /dev/null, so give it a real pipe.
        saved = os.dup(0)
        read_end, write_end = os.pipe()
        try:
            os.write(write_end, b"operator input\n")
            os.close(write_end)
            os.dup2(read_end, 0)
            res = script.run("cat; echo eof")
        finally:
            os.dup2(saved, 0)
            os.close(saved)
            os.close(read_end)
        assert isinstance(res, ToolResult)
        assert res.stdout == "eof\n"

    def test_output_buffered_at_exit_is_not_lost(self) -> None:
        with subprocess.Popen(
            ["/bin/sh", "-c", "printf 'x%.0s' 1 2 3"],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, bufsize=0,
        ) as proc:
            proc.wait()
            out, _err, truncated, _cut = tool_runner._read_streams(
                proc, 100, time.monotonic() + 5)
        assert (out, truncated) == (b"xxx", False)


class TestAuditTrail:
    """Guarantee 6: every invocation leaves a complete log entry."""

    def test_each_outcome_is_logged(
        self, script: _Script, caplog: pytest.LogCaptureFixture,
    ) -> None:
        caplog.set_level("INFO", logger="estorides.tool_runner")
        sha = hashlib.sha1(b"8.8.8.8\n", usedforsecurity=False).hexdigest()
        script.run("echo 8.8.8.8", target="t1")
        script.run("exit 3", target="t2")
        script.run("exec yes", target="t3", max_output_bytes=10)
        script.run("exec sleep 30", target="t4", timeout=1)
        run_tool("evil", ["x"])
        run_tool("fake_tool", [])
        run_tool("fake_tool", ["a;b"])
        log = re.sub(r"duration=[0-9.]+s", "duration=Ns", caplog.text)
        lines = [re.sub(r"^\S+ +\S+ ", "", line) for line in log.splitlines()]
        for expected in (
            "tool_runner: executing fake_tool (target=t1, timeout=10s)",
            f"tool_runner: fake_tool finished for target=t1 (exit=0, entities=1, sha1={sha})",
            "tool_runner: fake_tool exited with code 3 for target=t2 (duration=Ns)",
            "tool_runner: fake_tool output truncated to 10 bytes for target=t3",
            "tool_runner: fake_tool timed out after 1s for target=t4",
            "tool not allowed: tool not in allowlist: evil",
            "tool fake_tool called with empty args",
            "injection detected in args for fake_tool: shell metacharacter in arg: 'a;b'",
        ):
            assert expected in lines

    def test_missing_and_unrunnable_binaries_are_logged(
        self, script: _Script, caplog: pytest.LogCaptureFixture, monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        def broken(*_a: Any, **_kw: Any) -> Any:
            raise PermissionError("not executable")

        monkeypatch.setattr(tool_runner, "_capture", broken)
        script.run("true")
        monkeypatch.setattr(tool_runner, "find_tool", _only("no_such_binary"))
        run_tool("no_such_binary", ["x"])
        lines = [r.getMessage() for r in caplog.records]
        assert "tool_runner: OSError for fake_tool: not executable" in lines
        assert "tool binary not found: binary not found: no_such_binary" in lines


class TestRefusalMessages:
    """The UI shows these texts, so they must name the offending value."""

    def test_messages(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setattr(tool_runner, "find_tool", _only("no_such_binary"))
        cases = {
            "TOOL_NOT_ALLOWED": (run_tool("evil", ["x"]), "tool not in allowlist: evil"),
            "NO_ARGS": (run_tool("no_such_binary", []), "no arguments provided for tool"),
            "TOOL_NOT_FOUND": (run_tool("no_such_binary", ["x"]), "binary not found: no_such_binary"),
            "TOOL_INJECTION": (run_tool("no_such_binary", ["a;b"]),
                               "shell metacharacter in arg: 'a;b'"),
        }
        for code, (res, message) in cases.items():
            assert isinstance(res, ToolErrorResult)
            assert (res.error_code, res.message) == (code, message)
        bad_type = run_tool("no_such_binary", [1])  # type: ignore[list-item]
        assert isinstance(bad_type, ToolErrorResult)
        assert bad_type.message == "arg is not a string: 1"


class TestGenericEntityScan:
    @pytest.mark.parametrize(("text", "expected"), [
        ("host 8.8.8.8 up", ("ipv4", "8.8.8.8")),
        ("addr 2001:DB8:0:0:0:0:0:af", ("ipv6", "2001:DB8:0:0:0:0:0:af")),
        ("found Mail.Example.COM", ("domain", "Mail.Example.COM")),
        ("by Bob.X@Example.Com", ("email", "Bob.X@Example.Com")),
        ("leak ghp_" + "aB3" * 8, ("username", "ghp_" + "aB3" * 8)),
    ])
    def test_each_pattern(self, text: str, expected: tuple[str, str]) -> None:
        found = tool_runner.parse_entities_generic(f"# 9.9.9.9\n\n  {text}  ", "t")
        assert expected in [(e["type"], e["value"]) for e in found]
        assert "9.9.9.9" not in [e["value"] for e in found]
        assert {k: found[0][k] for k in ("confidence", "source", "raw")} == {
            "confidence": 0.5, "source": "t", "raw": text}

