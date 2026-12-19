"""Fixed, local probes; public reports contain only allowlisted metadata."""
from __future__ import annotations

import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from . import __version__

SCHEMA = 1
MAX_REPORT = 128 * 1024
MARK = "WINREPRO_PROBE_OK"
STATES = {"pass", "fail", "timeout", "unavailable", "not_run"}
PROBE_IDS = ("python.spawn", "fixture.read", "shell.cmd", "shell.powershell", "git.version", "node.version")
VERSION = re.compile(r"[0-9]+(?:\.[0-9]+){1,3}(?:[-+][A-Za-z0-9.]{1,32})?\Z")
# Keep PEP 440 release candidates without accepting arbitrary free text.
TOOL_VERSION = re.compile(r"[0-9]+(?:\.[0-9]+){1,3}(?:rc[0-9]{1,6})?\Z")

@dataclass(frozen=True)
class Probe:
    id: str
    argv: tuple[str, ...] | None
    marker: str | None = None


def executable(name: str) -> str | None:
    path = shutil.which(name)
    # Never run .cmd/.bat wrappers through implicit Windows shell parsing.
    if path and os.name == "nt" and Path(path).suffix.lower() != ".exe":
        return None
    return path


def probes() -> list[Probe]:
    p = sys.executable
    cmd, ps = executable("cmd.exe"), executable("powershell.exe")
    git, node = executable("git"), executable("node")
    return [
        Probe("python.spawn", (p, "-I", "-c", f"print('{MARK}')"), MARK),
        Probe("fixture.read", (p, "-I", "-c", "from pathlib import Path; print(Path('probe.txt').read_text(encoding='ascii').strip())"), MARK),
        Probe("shell.cmd", (cmd, "/d", "/c", "echo", MARK) if os.name == "nt" and cmd else None, MARK),
        Probe("shell.powershell", (ps, "-NoLogo", "-NoProfile", "-NonInteractive", "-Command", f"Write-Output '{MARK}'") if os.name == "nt" and ps else None, MARK),
        Probe("git.version", (git, "--version") if git else None),
        Probe("node.version", (node, "--version") if node else None),
    ]


def doctor() -> dict:
    """Check availability only; do not invoke executables or expose their paths."""
    system = platform.system()
    codex = system == "Windows" and bool(executable("codex.exe"))
    return {
        "platform": system,
        "winrepro_version": __version__,
        "host_probes": {p.id: p.argv is not None for p in probes()},
        "codex_adapter": "opt_in_available" if codex else "unavailable",
        "scope": "Availability only: no probes ran and sandbox compatibility was not tested.",
    }


def result(state: str, ms: int | None = None, code: int | None = None) -> dict:
    return {"state": state, "duration_ms": ms, "exit_code": code}


def run_probe(probe: Probe, cwd: Path, prefix: tuple[str, ...] = (), timeout: float = 10) -> dict:
    if probe.argv is None:
        return result("unavailable")
    start = time.monotonic()
    elapsed = lambda: round((time.monotonic() - start) * 1000)
    try:
        with tempfile.TemporaryFile() as out:
            proc = subprocess.run([*prefix, *probe.argv], cwd=cwd, stdin=subprocess.DEVNULL,
                                  stdout=out, stderr=subprocess.DEVNULL, timeout=timeout, shell=False)
            out.seek(0)
            data = out.read(65536).decode("utf-8", errors="replace")
        ok = proc.returncode == 0 and (probe.marker is None or probe.marker in data.splitlines())
        return result("pass" if ok else "fail", elapsed(), proc.returncode)
    except subprocess.TimeoutExpired:
        return result("timeout", elapsed())
    except OSError:
        return result("fail", elapsed())


def codex_version(exe: str | None) -> str | None:
    if not exe:
        return None
    try:
        r = subprocess.run([exe, "--version"], capture_output=True, timeout=5, stdin=subprocess.DEVNULL)
        if r.returncode != 0:
            return None
        # Only accept a version token, never store full stdout.
        for word in r.stdout[:1024].decode(errors="replace").split():
            if VERSION.fullmatch(word):
                return word
    except (OSError, subprocess.TimeoutExpired):
        pass
    return None


def classify(host: str, agent: str) -> str:
    if host == "pass" and agent in {"fail", "timeout"}:
        return "context_divergence"
    if host in {"fail", "timeout"} and agent in {"fail", "timeout"}:
        return "shared_failure"
    if host == "pass" and agent == "pass":
        return "both_pass"
    if host in {"fail", "timeout"} and agent == "pass":
        return "host_only_failure"
    return "inconclusive"


def scan(*, use_codex: bool = False, timeout: float = 10,
         runner: Callable = run_probe) -> dict:
    if not 1 <= timeout <= 120:
        raise ValueError("timeout must be between 1 and 120 seconds")
    system = platform.system()
    exe = executable("codex.exe") if system == "Windows" else None
    active = bool(use_codex and exe and system == "Windows")
    prefix = (exe, "sandbox", "windows", "--") if active else ()
    rows = []
    # Use isolated synthetic data, not the user's repository or profile.
    with tempfile.TemporaryDirectory(prefix="winrepro-") as temp:
        cwd = Path(temp)
        (cwd / "probe.txt").write_text(MARK, encoding="ascii")
        for probe in probes():
            host = runner(probe, cwd, (), timeout)
            agent = runner(probe, cwd, prefix, timeout) if active else result("not_run")
            rows.append({"id": probe.id, "host": host, "agent": agent,
                         "finding": classify(host["state"], agent["state"])})
    return normalize({"schema": SCHEMA, "tool_version": __version__, "kind": "observed",
                      "platform": system, "agent": "codex-sandbox-windows" if active else "none",
                      "agent_version": codex_version(exe) if active else None,
                      "timeout_s": timeout, "probes": rows})


def demo() -> dict:
    rows = []
    for i, pid in enumerate(PROBE_IDS):
        host = result("pass", 30 + i * 4, 0)
        agent = result("fail", 90 + i * 7, 1) if i in (0, 1, 3) else result("pass", 50 + i * 5, 0)
        rows.append({"id": pid, "host": host, "agent": agent})
    return normalize({"schema": SCHEMA, "tool_version": __version__, "kind": "synthetic",
                      "platform": "Windows", "agent": "codex-sandbox-windows", "agent_version": None,
                      "timeout_s": 10, "probes": rows})


def _version(x, pattern=VERSION):
    return x if isinstance(x, str) and pattern.fullmatch(x) else None


def _number(x, lo, hi):
    return x if type(x) is int and lo <= x <= hi else None


def normalize(raw: dict) -> dict:
    """Strict schema / privacy boundary, including imported snapshots."""
    if not isinstance(raw, dict) or type(raw.get("schema")) is not int or raw["schema"] != SCHEMA:
        raise ValueError("unsupported snapshot schema")
    kind = raw.get("kind")
    if kind not in ("observed", "synthetic"):
        raise ValueError("invalid snapshot kind")
    system = raw.get("platform")
    if system not in ("Windows", "Linux", "Darwin"):
        system = "Other"
    agent = raw.get("agent")
    if agent not in ("none", "codex-sandbox-windows"):
        raise ValueError("unsupported agent")
    timeout = raw.get("timeout_s")
    if type(timeout) not in (int, float) or not 1 <= timeout <= 120:
        raise ValueError("invalid timeout")
    items = raw.get("probes")
    if not isinstance(items, list) or len(items) != len(PROBE_IDS):
        raise ValueError("snapshot must contain all fixed probes")
    rows = {}
    def clean(x):
        if not isinstance(x, dict) or not isinstance(x.get("state"), str) or x["state"] not in STATES:
            raise ValueError("invalid probe state")
        return result(x["state"], _number(x.get("duration_ms"), 0, 600000),
                      _number(x.get("exit_code"), -2147483648, 4294967295))
    for item in items:
        if not isinstance(item, dict) or item.get("id") not in PROBE_IDS or item["id"] in rows:
            raise ValueError("unknown or duplicate probe")
        h, a = clean(item.get("host")), clean(item.get("agent"))
        if agent == "none" and a["state"] != "not_run":
            raise ValueError("agent results without an agent")
        rows[item["id"]] = {"id": item["id"], "host": h, "agent": a,
                             "finding": classify(h["state"], a["state"])}
    return {"schema": SCHEMA, "tool_version": _version(raw.get("tool_version"), TOOL_VERSION), "kind": kind,
            "platform": system, "agent": agent, "agent_version": _version(raw.get("agent_version")),
            "timeout_s": timeout, "probes": [rows[k] for k in PROBE_IDS]}


def compare(before: dict, after: dict) -> dict:
    b, a = normalize(before), normalize(after)
    if any(b[k] != a[k] for k in ("kind", "platform", "agent", "tool_version", "timeout_s")):
        raise ValueError("incompatible snapshots: match platform, adapter, tool version, kind and timeout")
    changes = []
    for x, y in zip(b["probes"], a["probes"]):
        for scope in ("host", "agent"):
            old, new = x[scope]["state"], y[scope]["state"]
            if old != new:
                changes.append({"id": x["id"], "scope": scope, "before": old, "after": new,
                                "regression_candidate": old == "pass" and new in {"fail", "timeout"}})
    return {"kind": b["kind"], "before_agent_version": b["agent_version"],
            "after_agent_version": a["agent_version"], "changes": changes,
            "caveat": "A change is an observation, not proof of its cause."}
