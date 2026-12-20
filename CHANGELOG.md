# Changelog

## 0.2.0

- Publish the local scanner, synthetic demo, comparison and report tooling as an installable release.
- Add a one-command self-check for a source checkout or an installed wheel. It leaves no files on success and does not invoke Codex.
- Ship the reviewer guide, reference outputs and an explicit download and verification procedure.
- The optional native Windows Codex adapter remains experimental and outside this release’s stable scope.

## 0.2.0rc2 — release candidate

- Preserve the release-candidate version in exported snapshots and test cross-version comparison.
- Add a self-contained quick start, a result-reading guide, and a field-validation protocol.
- This does not change the native Windows adapter or imply native validation.

## 0.2.0rc1 — release candidate

- Add a local readiness command that discovers available probes without executing them or exposing executable paths.
- Include checksums, a complete source Git bundle, wheel, sdist and a reproducible release-candidate check.
- Keep the native Windows Codex adapter experimental pending a real Windows run.

## 0.1.1 — unreleased alpha

- Add offline snapshot verification and sanitized re-export.
- Exercise report import and package installation in the release checks.
- Include synthetic fixtures only. Windows adapter validation remains pending.

## 0.1.0 — alpha candidate
- Initial fixed-probe runner and experimental native Windows Codex adapter.
- Snapshot schema, context classification, regression comparison and privacy-limited exports.
- CLI, synthetic demo, unit tests, brand assets and CI definition.
- Native Windows and external adoption validation pending. Not yet published.
