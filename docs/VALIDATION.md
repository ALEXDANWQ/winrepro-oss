# Verification

## 0.2.0 release checks

- Install the wheel and source distribution in separate fresh environments.
- Run the unit suite, the host-only scan and the synthetic demo → verify → compare workflow.
- The stable scope is the local CLI and report tooling. Native Codex integration remains experimental.

## 0.2.0rc2 baseline

- Local Linux: 24 tests, installed-wheel quick start, and correct release-candidate version in exported reports.
- The native Windows adapter remains unchanged and is not qualified.

## Public cross-platform CI

[Public CI run 50556228380](https://github.com/ALEXDANWQ/winrepro-oss/actions/runs/50556228380) passed all six jobs on Windows, macOS and Ubuntu across Python 3.10 and 3.13. The checks include unit tests, the synthetic demo, schema verification and a host-only scan.

## What still needs validation

Neither the public matrix nor the local smoke run invokes the native Windows Codex adapter. Sample reports are synthetic and do not establish adoption or an observed incident. Use the [review protocol](EVALUATION.md) to reproduce and score the current example.
