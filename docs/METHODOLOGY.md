# Methodology

The experimental unit is a single fixed command in a per-scan temporary working directory containing a synthetic ASCII marker file. The host command runs directly; the optional Windows adapter prepends `codex.exe sandbox windows --` to the same argv. The executable is discovered once per scan. Windows shell scripts (`.cmd`/`.bat`) are not launched implicitly. The fixture and commands are not sourced from user projects.

| Probe | Measurement |
| --- | --- |
| python.spawn | Interpreter starts and emits the expected marker |
| fixture.read | Interpreter can read the synthetic fixture and emit marker |
| shell.cmd | cmd.exe emits expected marker, AutoRun disabled |
| shell.powershell | Windows PowerShell emits marker with profile disabled |
| git.version | Git command returns exit 0 |
| node.version | Node command returns exit 0 |

A marker check requires an exact output line. Exit 0 without the expected marker is a failure for marker-based probes. Git and Node version checks measure exit status only. Unavailable probes are distinct from timeouts and failures. Elapsed duration is approximate wall-clock time, not a benchmark of model speed.

## Limits
- Standalone sandbox execution and full agent tool execution are different paths. Neither a pass nor fail establishes behavior of every agent command.
- A single scan is an observation. Repeat scans and compare matched conditions; OS build, policy, environment, background processes and binary changes are potential confounders.
- The synthetic workspace may be outside the expected sandbox writable roots; all probes are read/execute only, and intentional policy denials may occur.
- Timeout bounds the direct subprocess, not necessarily every descendant on every OS. Native process-tree validation is a release gate.
- No write-policy tests or automatic repair in this version. No safety claims about user projects.
- Snapshots are locally generated and unsigned; a third party can alter them. Treat as reports, not cryptographic attestations.
