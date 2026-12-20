# WINREPRO · Execution evidence

**SYNTHETIC** — Windows / codex-sandbox-windows
Agent version: `unknown` · Tool: `0.2.0rc2` · Timeout: 10s

**3 context divergence(s)** — host passed, sandbox failed or timed out.

| Fixed probe | Host | Sandbox | Observation |
|---|---|---|---|
| `python.spawn` | pass | fail | context_divergence |
| `fixture.read` | pass | fail | context_divergence |
| `shell.cmd` | pass | pass | both_pass |
| `shell.powershell` | pass | fail | context_divergence |
| `git.version` | pass | pass | both_pass |
| `node.version` | pass | pass | both_pass |

Run the same WINREPRO version with `winrepro scan --codex --out evidence` on Windows.
The sandbox adapter does not exercise the entire agent tool-call path. A divergence is not proof of a defect; access restrictions may be intentional.
No raw command output, repository paths, environment values or credentials are included by the report schema.
Review before sharing. Synthetic reports are examples only.
