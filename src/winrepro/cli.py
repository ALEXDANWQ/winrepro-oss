import argparse
import json
import sys
from . import __version__
from .core import scan, demo, compare, doctor
from .report import export, load


def main(argv=None):
    parser = argparse.ArgumentParser(prog="winrepro", description="Compare fixed execution probes across host and agent sandbox.")
    parser.add_argument("--version", action="version", version=__version__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("doctor", help="Check tool availability without running probes")
    s = sub.add_parser("scan", help="Run host probes; optionally opt in to native Codex Windows sandbox")
    s.add_argument("--codex", action="store_true", help="Explicitly invoke installed codex.exe sandbox; may initialize normal sandbox")
    s.add_argument("--timeout", type=float, default=10)
    s.add_argument("--out", default="winrepro-evidence")
    d = sub.add_parser("demo", help="Export explicitly synthetic example")
    d.add_argument("--out", default="winrepro-demo")
    c = sub.add_parser("compare", help="Compare two compatible snapshots")
    c.add_argument("before")
    c.add_argument("after")
    c.add_argument("--fail-on-regression", action="store_true")
    v = sub.add_parser("verify", help="Validate a snapshot and summarize normalized evidence")
    v.add_argument("snapshot")
    v.add_argument("--out", help="Regenerate sanitized evidence into a fresh output directory")
    a = parser.parse_args(argv)
    try:
        if a.command == "doctor":
            print(json.dumps(doctor(), indent=2))
            return 0
        if a.command == "verify":
            checked = load(a.snapshot)
            if a.out:
                export(checked, a.out)
            from collections import Counter
            counts = dict(sorted(Counter(p["finding"] for p in checked["probes"]).items()))
            print(json.dumps({"valid_schema": True, "kind": checked["kind"],
                              "platform": checked["platform"], "adapter": checked["agent"],
                              "probe_count": len(checked["probes"]), "observations": counts,
                              "scope": "Schema validation only: not proof of origin, authenticity, or root cause."}, indent=2))
            return 0
        if a.command == "compare":
            result = compare(load(a.before), load(a.after))
            print(json.dumps(result, indent=2))
            return 2 if a.fail_on_regression and any(x["regression_candidate"] for x in result["changes"]) else 0
        s = demo() if a.command == "demo" else scan(use_codex=a.codex, timeout=a.timeout)
        if a.command == "scan" and a.codex and s["agent"] == "none":
            print("Codex adapter unavailable (Windows native codex.exe required); host-only results.", file=sys.stderr)
        for row in s["probes"]:
            print(f"{row['id']:20} {row['host']['state']:12} {row['agent']['state']:12} {row['finding']}")
        export(s, a.out)
        print(f"Evidence exported: {a.out}")
        return 0
    except (ValueError, OSError) as exc:
        print(f"winrepro: {exc}", file=sys.stderr)
        return 1
