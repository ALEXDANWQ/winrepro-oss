<p align="center">
  <img src="assets/hero.png" alt="WINREPRO: Compare Windows runs. Parallel host and sandbox traces highlight the same checkpoint." width="100%" />
</p>

# WINREPRO

**When a command works in your terminal but fails in an AI coding tool, start with a smaller question: which basic check behaves differently?**

WINREPRO is a local CLI for maintainers triaging execution failures. It runs fixed commands against synthetic data, compares the results, and exports a report you can review before sharing. It does not collect raw logs or try to repair your system.

[Download](https://github.com/ALEXDANWQ/winrepro-oss/releases/tag/v0.2.0) · [Quick start](#quick-start) · [Evaluate in two minutes](docs/EVALUATION.md) · [Read a report](docs/READING-REPORTS.md) · [Validation](docs/VALIDATION.md) · [Contribute](CONTRIBUTING.md)

`0.2.0` · Python 3.10+ · Apache-2.0 · No runtime dependencies

## Quick start

From a checkout, run the example without installing dependencies or invoking Codex. Use new output directory names if you run it more than once.

**Windows PowerShell**

```powershell
$env:PYTHONPATH = "src"
python -m winrepro demo --out evidence-example
python -m winrepro verify evidence-example/snapshot.json --out evidence-reviewed
```

**Linux and macOS**

```sh
PYTHONPATH=src python3 -m winrepro demo --out evidence-example
PYTHONPATH=src python3 -m winrepro verify evidence-example/snapshot.json --out evidence-reviewed
```

You should see a **synthetic** report with six probes: three with matching passes and three with different outcomes. Open `evidence-reviewed/issue.md` for the text report. This example does not test your machine or show a real Codex failure.

For one command that checks the full synthetic round trip without leaving files, run `python scripts/verify_setup.py` from the checkout.

## Run on your machine

In an active virtual environment, install from your checkout with `python -m pip install .`. Then run:

```text
winrepro doctor
winrepro scan --out evidence-host
```

`doctor` checks tool availability without running the probes. `scan` runs the host checks and writes `snapshot.json`, `issue.md`, and `evidence.svg`. Missing tools are recorded as unavailable, not failed. See the [release guide](docs/RELEASE.md) for wheel installation, or the [field-test protocol](docs/FIELD-TEST.md) for the optional native Codex mode on Windows.

## Read the evidence

<p align="center"><img src="assets/evidence-demo.png" width="100%" alt="Synthetic evidence: six probes, three matching passes and three host-to-sandbox divergences." /></p>

[Open the sample issue text](examples/synthetic/issue.md) or [inspect the synthetic JSON](examples/synthetic/snapshot.json). A host pass paired with a sandbox failure is a difference worth investigating. It is not proof of a sandbox bug. Use [the interpretation guide](docs/READING-REPORTS.md) to decide what to do next.

## What is verified

| Capability | Status |
| --- | --- |
| Fixed host probes and report generation | Checked locally and in GitHub Actions on Windows, Linux, and macOS |
| Snapshot comparison and verification | Compare matched snapshots; imported reports are normalized, not authenticated |
| Native Windows Codex adapter | Experimental, opt-in, not yet validated with native Codex |
| Real-world uptake and triage benefit | Not yet measured |

See [validation details](docs/VALIDATION.md) and [the roadmap](docs/ROADMAP.md). No account, external model, or server is required for the host scan or report tools. WINREPRO is an independent project, not affiliated with OpenAI.

[Methodology](docs/METHODOLOGY.md) · [Security and privacy](SECURITY.md) · [Media kit](docs/MEDIA.md) · [Apache License 2.0](LICENSE)
