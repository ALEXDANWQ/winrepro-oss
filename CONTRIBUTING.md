# Contributing to WINREPRO

Small reports that make a maintainer's next step clearer are more valuable than large dumps of logs.

## Report an observed difference

Use the repository's **Diagnostic evidence** issue form. Include what you expected, which context you measured, the version and platform, and what happened across repeated runs. Say when a result could not be reproduced. Review your export and search existing issues before opening a new one. Do not submit a synthetic example as a real report. For Windows Codex compatibility, use the [field-test protocol](docs/FIELD-TEST.md).

## Change code or docs

Create a focused branch, install with `python -m pip install -e .` in a virtual environment, and run `python -m unittest discover -s tests -v`. For behavior changes, add a regression test and exercise the installed CLI. For documentation changes, run the commands you edited. Keep synthetic fixtures explicitly labeled.

Do not upload credentials, private paths, raw agent logs, or third-party code without appropriate licensing. Report sensitive issues as described in [SECURITY.md](SECURITY.md), not in a public issue. Contributions are licensed under Apache-2.0.
