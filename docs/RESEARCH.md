# Research dossier · 2026-12-15

## Hypothesis
A compact host-versus-sandbox execution matrix and regression artifact can reduce the time required to localize some agent runtime failures. Demand for this exact tool and maintainer acceptance are unproven.

## Public evidence

| Public report | Observed complaint (reporter's claim, not our reproduction) | Implication |
| --- | --- | --- |
| [Codex #44783](https://github.com/openai/codex/issues/44783) | Doctor healthy, command runner still fails | Measure execution, not just setup |
| [Codex #48755](https://github.com/openai/codex/issues/48755) | Shell works outside agent, hangs inside | Pair identical harmless probes with timeouts |
| [Codex #26803](https://github.com/openai/codex/issues/26803) | Version downgrade restores function on same host | Compare snapshots across versions |
| [Codex #18937](https://github.com/openai/codex/issues/18937) | PATH resolves unusable PowerShell alias | Distinguish missing/unavailable from observed failures |
| [Codex #54405](https://github.com/openai/codex/issues/54405) | Standalone sandbox succeeds while agent exec fails | Do not equate standalone wrapper with full agent behavior |

Issue status and relevance can change; these are problem examples, not claims that current versions remain affected.

## Existing alternatives and boundary
- [Codex doctor implementation](https://github.com/openai/codex/blob/main/codex-rs/cli/src/doctor.rs): substantial native runtime, system, sandbox and other diagnostics. Do not duplicate its full configuration coverage.
- [Official Windows sandbox smoke tests](https://github.com/openai/codex/blob/main/codex-rs/windows-sandbox-rs/sandbox_smoketests.py): prior art for direct sandbox execution. WINREPRO focuses on end-user portable paired reports and repeatable comparisons; no novelty claim for sandbox probes themselves.
- [Codex platform integration paths](https://developers.openai.com/blog/codex-as-a-platform): app-server/SDK are future candidates for full agent tool-path evidence. No API invocation in v0.1.
- [DevEx agent doctor](https://docs.devex.sh/cli-reference/agent-doctor): agent setup and auth diagnostics. WINREPRO does not inspect authentication.

## Validation plan
1. On a clean Windows VM with native Codex, record version and six paired probes. Verify marker propagation, timeout behavior and no sensitive output.
2. Repeat on at least two known-compatible Codex versions and a separate Windows host. Distinguish expected policy denials from launch failures.
3. Reproduce relevant historical issues only where safe; capture evidence with consent and label all simulated failures.
4. Ask maintainers whether reports actually reduce back-and-forth. Compare against `codex doctor` and upstream smoke tests, not a straw-man baseline.
5. Publish reproducible cases and limitations; no claimed downloads, stars, installations, or endorsements without evidence.

## Maintenance and demand
This project is maintained to improve execution triage, not to maximize a repository metric. Measure whether real reports help reviewers choose a next diagnostic step. Keep development activity, outside usage, and observed outcomes distinct.
