# Validation

## Release 0.2.0

| Check | Result | Scope |
| --- | --- | --- |
| [Public release downloads](https://github.com/ALEXDANWQ/winrepro-oss/releases/tag/v0.2.0) | Wheel and source archive match the published SHA-256 manifest | Package integrity, not a signature |
| Fresh Linux environment | Published wheel installs offline; 24 unit tests pass; host-only scan writes evidence | Standalone CLI; sandbox side not run |
| [Public CI for the tagged commit](https://github.com/ALEXDANWQ/winrepro-oss/actions/runs/50603460619) | All six jobs pass on Windows, macOS and Ubuntu across Python 3.10 and 3.13 | Unit tests, host-only scan, synthetic demo and schema verification |
| [Synthetic review workflow](EVALUATION.md) | Six probes, three matching passes, three divergences; no changes after verification and re-export | Deterministic reference data, not a recorded incident |

Start with the [installation guide](RELEASE.md) if you have the wheel, or run `python scripts/verify_setup.py` from the repository root to reproduce the synthetic review without installing the project.

## What remains unverified

The optional native Windows Codex adapter is experimental and not covered by the CI matrix. Synthetic results do not establish native compatibility, demonstrate a real incident, measure field performance or establish third-party adoption. See [how to interpret an evidence report](READING-REPORTS.md).
