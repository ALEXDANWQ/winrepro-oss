#!/usr/bin/env python3
"""Check WINREPRO's synthetic evidence workflow with no host or sandbox probes.

From a source checkout: python scripts/verify_setup.py
In a virtual environment with the wheel installed: python scripts/verify_setup.py --installed
A nonzero exit means the selected copy did not pass. Outputs use a temporary directory.
"""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from xml.etree import ElementTree


def check(ok, message):
    if not ok:
        raise ValueError(message)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--checkout", type=Path, help="checkout root (default: parent of scripts/)")
    source.add_argument("--installed", action="store_true", help="check the package installed for this interpreter")
    args = parser.parse_args()
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONIOENCODING="utf-8")
    env.pop("PYTHONPATH", None)
    if not args.installed:
        src = (args.checkout or Path(__file__).resolve().parents[1]).resolve() / "src"
        check((src / "winrepro" / "__main__.py").is_file(),
              "Source package not found; supply --checkout PATH or --installed.")
        env["PYTHONPATH"] = str(src)
    with tempfile.TemporaryDirectory(prefix="winrepro-check-") as temp:
        def cli(*cmd):
            result = subprocess.run([sys.executable, "-m", "winrepro", *cmd], cwd=temp,
                                    env=env, capture_output=True, timeout=30, encoding="utf-8")
            check(result.returncode == 0, f"CLI step {cmd[0]} returned {result.returncode}.")
            return result.stdout.strip()

        version = cli("--version")
        cli("demo", "--out", "original")
        check(bool(version), "Missing CLI version.")
        summary = json.loads(cli("verify", "original/snapshot.json", "--out", "verified"))
        check(summary.get("valid_schema") is True and summary.get("kind") == "synthetic",
              "Expected a validated synthetic snapshot.")
        for folder in ("original", "verified"):
            directory = Path(temp, folder)
            snapshot = json.loads((directory / "snapshot.json").read_text(encoding="utf-8"))
            check(snapshot["kind"] == "synthetic" and
                  len(snapshot["probes"]) == summary["probe_count"] > 0, "Inconsistent probe count.")
            check((directory / "issue.md").stat().st_size > 0, "Missing Markdown report.")
            check(ElementTree.parse(directory / "evidence.svg").getroot().tag ==
                  "{http://www.w3.org/2000/svg}svg", "Invalid SVG report.")
        comparison = json.loads(cli("compare", "original/snapshot.json", "verified/snapshot.json",
                                    "--fail-on-regression"))
        check(comparison.get("changes") == [], "Round-trip changed probe outcomes.")
        print(f"PASS: WINREPRO {version}; {summary['probe_count']} synthetic probes, "
              "Markdown and SVG reports checked; no outcome changes after verification.")
        print("No host or Codex probes ran. This is not a native Windows compatibility test.")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, KeyError, TypeError, OSError, subprocess.TimeoutExpired, ElementTree.ParseError) as error:
        print(f"FAIL: {error}", file=sys.stderr)
        sys.exit(1)
