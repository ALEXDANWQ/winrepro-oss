"""Portable JSON, GitHub-ready Markdown and offline SVG evidence cards."""
import json
from pathlib import Path
from xml.sax.saxutils import escape
from .core import normalize, MAX_REPORT


def load(path):
    with Path(path).open("rb") as f:
        data = f.read(MAX_REPORT + 1)
    if len(data) > MAX_REPORT:
        raise ValueError("snapshot exceeds 128 KiB")
    return normalize(json.loads(data))


def markdown(snapshot):
    s = normalize(snapshot)
    n = sum(p["finding"] == "context_divergence" for p in s["probes"])
    return "\n".join([
        "# WINREPRO · Execution evidence", "", f"**{s['kind'].upper()}** — {s['platform']} / {s['agent']}",
        f"Agent version: `{s['agent_version'] or 'unknown'}` · Tool: `{s['tool_version'] or 'unknown'}` · Timeout: {s['timeout_s']}s", "",
        f"**{n} context divergence(s)** — host passed, sandbox failed or timed out.", "",
        "| Fixed probe | Host | Sandbox | Observation |", "|---|---|---|---|",
        *[f"| `{p['id']}` | {p['host']['state']} | {p['agent']['state']} | {p['finding']} |" for p in s["probes"]],
        "", "Run the same WINREPRO version with `winrepro scan --codex --out evidence` on Windows.",
        "The sandbox adapter does not exercise the entire agent tool-call path. A divergence is not proof of a defect; access restrictions may be intentional.",
        "No raw command output, repository paths, environment values or credentials are included by the report schema.",
        "Review before sharing. Synthetic reports are examples only.", ""])


def svg(snapshot):
    s = normalize(snapshot)
    colors = {"pass":"#64E7B3", "fail":"#FF838A", "timeout":"#F7C77B", "unavailable":"#8795AA", "not_run":"#8795AA"}
    count = sum(p["finding"] == "context_divergence" for p in s["probes"])
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="720" viewBox="0 0 1200 720">',
           '<rect width="1200" height="720" rx="24" fill="#0B111C"/>', '<rect x="30" y="30" width="1140" height="660" rx="20" fill="none" stroke="#28364B"/>',
           '<g font-family="Arial,sans-serif">', '<text x="64" y="91" font-size="25" font-weight="bold" letter-spacing="3" fill="#E7EFFA">WINREPRO</text>',
           f'<text x="1135" y="90" text-anchor="end" font-size="18" fill="#8E9DB3">{escape(s["kind"].upper())} / EVIDENCE CARD</text>',
           f'<text x="64" y="161" font-size="42" font-weight="bold" fill="#F2F6FC">{count} context divergence(s)</text>',
           f'<text x="64" y="205" font-size="20" fill="#9AABC3">{escape(s["platform"])} · {escape(s["agent"])} · version {escape(s["agent_version"] or "unknown")}</text>',
           '<path d="M64 242H1136" stroke="#28364B"/>',
           '<text x="64" y="280" font-size="16" fill="#9AABC3">FIXED PROBE</text><text x="710" y="280" font-size="16" fill="#9AABC3">HOST</text><text x="940" y="280" font-size="16" fill="#9AABC3">SANDBOX</text>']
    for i,p in enumerate(s["probes"]):
        y = 321 + i * 47
        out.append(f'<text x="64" y="{y}" font-size="22" fill="#DCE6F5">{escape(p["id"])}</text>')
        for scope, x in (("host",710),("agent",940)):
            state = p[scope]["state"]
            out.append(f'<circle cx="{x-17}" cy="{y-7}" r="5" fill="{colors[state]}"/><text x="{x}" y="{y}" font-size="19" fill="{colors[state]}">{state.upper()}</text>')
    out.extend(['<path d="M64 596H1136" stroke="#28364B"/>', '<text x="64" y="630" font-size="18" fill="#9AABC3">Differential evidence, not a root-cause verdict.</text>', '<text x="64" y="655" font-size="16" fill="#75869E">Fixed probes · Local-first · No raw logs</text>', '</g></svg>'])
    return "\n".join(out)


def export(snapshot, folder):
    s = normalize(snapshot)
    target = Path(folder)
    target.mkdir(parents=True, exist_ok=True)
    # Refuse to overwrite previous evidence.
    paths = [target / n for n in ("snapshot.json", "issue.md", "evidence.svg")]
    if any(p.exists() for p in paths):
        raise ValueError("output already exists; choose a fresh directory")
    for p, content in zip(paths, (json.dumps(s, indent=2)+"\n", markdown(s), svg(s))):
        with p.open("x", encoding="utf-8") as f:
            f.write(content)
    return paths
