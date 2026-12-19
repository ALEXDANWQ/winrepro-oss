# Roadmap

**Goal:** give a maintainer enough observable context to decide what to check next without asking for an unrestricted raw log.

## Available now

Cross-platform host probes, a synthetic walkthrough, normalized snapshots, comparison, and Markdown/SVG evidence. The standalone Windows Codex adapter is opt-in and experimental.

## Next decision: is the native adapter useful?

- Use the [field-test protocol](FIELD-TEST.md) on two independently managed Windows environments. Record both positive and negative outcomes.
- If the checks run predictably, invite maintainers to compare a reviewed report with their usual issue intake. Record whether the report avoided a clarification or changed the next diagnostic step. Do not claim a time saving without a measured baseline.
- If the wrapper path does not match the failure people are reporting, keep that limitation visible and adjust the project's scope instead of adding probes blindly.

## Later, only when evidence warrants it

A separately scoped full agent-tool adapter, additional environments, and new report formats. Preserve fixed inputs, local operation, no automatic uploads, and a clear separation between observed and synthetic records.
