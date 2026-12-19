# Security policy

## Privacy and execution model

WINREPRO runs fixed commands from locally installed executables discovered on PATH. Use a trusted Python installation, PATH and native Codex binary. Do not run this tool from an elevated shell unless independently required by your own workflow. The tool does not read repository code, agent logs, auth files or environment values for export, and performs no network request of its own. Subprocesses inherit their normal execution environment; the tool cannot guarantee the behavior of third-party binaries. The Codex sandbox may perform ordinary initialization.

Public artifacts contain fixed probe IDs, status, duration, exit codes, normalized version, OS family and adapter name. Raw stdout is temporarily held in an OS-managed temporary file and discarded; stderr is discarded. Unknown snapshot fields are dropped on import. Do not treat this as comprehensive secret detection or a guarantee against malicious executables or deliberately encoded secrets. Review every report before sharing. Outputs are unsigned.

The timeout covers the foreground process; descendant cleanup and stronger resource limits remain future work. Output directories should be trusted local locations. The experimental adapter must be validated on Windows before broad deployment.

## Reporting a vulnerability

Use GitHub private vulnerability reporting if enabled by the repository maintainer. Otherwise contact the maintainer privately using their public GitHub contact information; do not post exploit details or personal data in public issues. Include tool version and a minimal safe reproduction.

Supported versions: latest alpha only. No warranty; see Apache-2.0.
