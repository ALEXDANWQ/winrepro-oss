# First field test: native Codex on Windows

**Purpose:** confirm compatibility of the included fixed probes on one particular setup. This is not a request to find vulnerabilities, bypass policy, or reproduce an historical attack.

Use a Windows machine you are authorized to test, a normal user shell, and a trusted native Codex executable already installed and configured. Leave security policy unchanged. Do not use a real project as a fixture.

1. Record the WINREPRO version, Windows version, Codex version and install type. Omit private paths and account identifiers.
2. Run `winrepro doctor`. If the native adapter is unavailable, record that and stop the native test.
3. Run a baseline `winrepro scan --out evidence-host`, then an explicit paired scan `winrepro scan --codex --out evidence-pair`.
4. Check that the paired report actually says `codex-sandbox-windows` and that available probes have measured outcomes. A report that says `none` is host-only, even if the command returned 0.
5. Repeat the same paired scan to a different directory without changing the environment. Compare the two observed snapshots. Record inconsistent outcomes rather than picking the most favorable run.
6. Verify and review the report before sharing. State whether the full agent workflow was separately tested; standalone sandbox execution is not equivalent to a full agent run.

Treat documented restrictions, unavailable tools and timeouts as distinct outcomes. If the wrapper does not run, record the run as blocked instead of marking it as a pass. A second person repeating the procedure is useful evidence only if their setup and outcomes are recorded separately.

**Release decision:** do not call the adapter supported until repeated native results on independently managed Windows environments agree on the documented behavior and unresolved failures are characterized. Use the [report interpretation guide](READING-REPORTS.md).
