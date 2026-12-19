# WINREPRO 0.2.0rc2
This is a release candidate of a local command-line utility, not a hosted service. It needs Python 3.10+ and no runtime dependencies. The optional native Codex mode is experimental.

## Install from release files
Create a virtual environment with `python -m venv .venv` and activate it before running these commands.
```text
python -m pip install --no-index winrepro-0.2.0rc2-py3-none-any.whl
winrepro doctor
winrepro demo --out demo
winrepro verify demo/snapshot.json --out verified-demo
winrepro scan --out host-evidence
```
Activate the virtual environment before installing: `. .venv/bin/activate` on macOS/Linux or use `.venv\Scripts\python.exe -m pip` and `.venv\Scripts\winrepro.exe` directly on Windows. Use new output directory names. Review evidence before sharing.

## Rebuild and deploy
Initialize the remote from the accompanying Git bundle or push the verified source and tag `v0.2.0rc2`. Build from tagged source with a trusted Python environment containing setuptools ≥77 and wheel:
```text
python -m pip wheel --no-build-isolation --no-deps --wheel-dir dist .
python -c "from setuptools import build_meta; build_meta.build_sdist('dist')"
```
Run CI on the remote. Attach the wheel, sdist and a checksum list to a GitHub **pre-release**, not a stable release. Do not claim native support until a real supported Windows installation has passed the host scan and the explicit Codex adapter check. Do not include host evidence or local logs in uploaded files.
