# Install WINREPRO 0.2.0

Download the wheel and `SHA256SUMS.txt` from the [GitHub release](https://github.com/ALEXDANWQ/winrepro-oss/releases/tag/v0.2.0). The CLI requires Python 3.10+ and has no runtime dependencies. The optional native Codex adapter on Windows is experimental.

## Verify the download

From the download directory, run `Get-FileHash winrepro-0.2.0-py3-none-any.whl -Algorithm SHA256` in PowerShell, `shasum -a 256 winrepro-0.2.0-py3-none-any.whl` on macOS, or `sha256sum winrepro-0.2.0-py3-none-any.whl` on Linux. Compare the digest with the wheel’s entry in `SHA256SUMS.txt`.

## Install and try it

**Windows PowerShell**

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --no-index .\winrepro-0.2.0-py3-none-any.whl
.\.venv\Scripts\winrepro.exe --version
.\.venv\Scripts\winrepro.exe demo --out evidence-demo
```

**Linux and macOS**

```sh
python3 -m venv .venv
.venv/bin/python -m pip install --no-index ./winrepro-0.2.0-py3-none-any.whl
.venv/bin/winrepro --version
.venv/bin/winrepro demo --out evidence-demo
```

Open `evidence-demo/issue.md`. This is a synthetic example. For a real **host-only** report, run `winrepro scan --out evidence-host` using the executable from your virtual environment; keep the directory fresh and inspect the report before sharing. See the [review protocol](EVALUATION.md) for the comparison check.

## Rebuild from source

From a clean checkout of `v0.2.0`, use an isolated Python environment with setuptools ≥77 and wheel installed.

```sh
python scripts/verify_setup.py
python -m unittest discover -s tests -q
python -m pip wheel --no-build-isolation --no-deps --wheel-dir dist .
python -c "from setuptools import build_meta; build_meta.build_sdist('dist')"
```

Only publish build products and a checksum manifest. Never publish host evidence or local logs with a release.
