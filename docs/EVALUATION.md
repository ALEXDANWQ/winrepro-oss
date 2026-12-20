# Evaluate WINREPRO

![Synthetic reference: six probes, three matching passes and three divergences.](../assets/evidence-demo.png)

**Time:** about two minutes once you have a checkout and Python 3.10+. **Access:** no account, network access or coding agent needed for the demo. This is a review of the CLI and its evidence format, not a native Codex compatibility test.

## 01 / Reproduce the reference

From the repository root, use fresh output directories. On Windows PowerShell, run `$env:PYTHONPATH = "src"`. On macOS or Linux, run `export PYTHONPATH=src` and use `python3` below if needed.

```text
python -m winrepro demo --out review-demo
python -m winrepro verify review-demo/snapshot.json --out review-export
python -m winrepro compare review-demo/snapshot.json review-export/snapshot.json --fail-on-regression
```

Open `review-export/issue.md`. The [checked-in example](../examples/synthetic/issue.md) shows what the report should look like.

## 02 / Score the result

| Check | Pass condition | What it establishes |
| --- | --- | --- |
| Synthetic report | Marked `synthetic`; six unique probes | The demo is identifiable and repeatable. |
| Interpretation | Three `both_pass`; three `context_divergence` | Matching outcomes and differences are kept separate. |
| Verification | `valid_schema: true`, `probe_count: 6` | The report meets the schema, not that its origin is authentic. |
| Round trip | `changes: []` and exit code 0 | Verification preserved the comparison outcomes. |
| Shareable evidence | Review `issue.md` before sharing; no raw output or environment values should appear | The standard report exposes structured outcomes rather than raw logs. |

For a concrete reading: `python.spawn` is host pass / sandbox fail; `git.version` is pass / pass. Both are simulated. A difference, synthetic or real, is not a diagnosis.

## 03 / Separate evidence from open questions

- **Automated baseline:** [public CI run](https://github.com/ALEXDANWQ/winrepro-oss/actions/runs/50556228380), six jobs across Windows, macOS and Ubuntu on Python 3.10 and 3.13. It covers unit tests, the synthetic report, schema verification and the host-only scan.
- **Not established:** native Windows Codex compatibility, diagnostic accuracy on real incidents, and adoption. The experimental adapter is opt-in. The [validation notes](VALIDATION.md) show what's known.
- **Give useful feedback:** include OS, Python version, which check differed and what you expected. Attach only evidence you have reviewed. Never post credentials or raw logs. See [Contributing](../CONTRIBUTING.md).
