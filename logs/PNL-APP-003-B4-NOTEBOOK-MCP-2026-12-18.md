# PNL-APP-003 — E0.1 / B4 — Notebook MCP
Date: 2026-12-18
Overall status: PARTIAL; independent QA and fresh Codex-session discovery NOT_RUN.

EXPECTED: read-only official Gemini Notebook MCP, renewable OAuth, tools/list, get_notebook, list_sources, Freefall verification.
ACTUAL / EVIDENCE:
- Interactive zsh resolves /Users/cezarycichon/google-cloud-sdk/bin/gcloud; version 596.0.1. Existing PATH preserved.
- OAuth own Desktop client completed: gcloud exited 0, ADC saved locally. Requested scopes notebook.readonly and cloud-platform (CLI required latter; owner explicitly approved). Test account added by owner. No credentials in this report.
- Official endpoint https://notebook.googleapis.com/mcp: tools/list HTTP 200; list_notebooks HTTP 200.
- Notebook notebooks/0dd20c1c-f620-4d03-a0be-f154ab691973 (Aplikacja – Polka na Lanzarote · V2.0): get_notebook HTTP 200, no JSON-RPC error/isError; list_sources HTTP 200, one source, no error/isError.
- Local stdio adapter configured as Codex server gemini-notebook-api. Forwards to official endpoint, exposes only get_notebook/list_notebooks/get_source/list_sources/read_source_content. Uses gcloud ADC print-access-token per request; no static token in config. TLS verified with SDK CA bundle.
- Adapter subprocess regression test: initialize, tools/list (five read-only tools), get_notebook, list_sources all returned JSON-RPC results without errors; process exit 0. Fresh desktop Codex session discovery NOT_RUN; restart/new session required.
- Access-token acquisition using ADC succeeded repeatedly. Long-term unattended renewal is LIMITED: Google External/Testing refresh credentials expire after seven days; reauthorization required unless app audience changes. No app publication performed. Reference: https://developers.google.com/identity/protocols/oauth2#expiration
- Freefall observe works and returns screenshots, background mode available. Configured existing official bundled Codex executable via local Freefall config, no reinstall. Planner test stopped after six turns; pointer reports no pointer lane. Interactive control NOT PASS. Browser AX fallback used to inspect/setup OAuth.

STATUS: direct endpoint and adapter read tests PASS; durable unattended OAuth BLOCKED by Testing lifetime; Freefall control BLOCKED; independent QA NOT_RUN. Entire E0 remains BLOCKED as in PROJECT_STATE.md. No paid services, sudo, data mutation in notebooks, or credential commits.
NEXT: verify discovery from fresh Codex session; decide appropriate OAuth audience for durable personal use; repair Freefall pointer lane; independent evidence review before closing B4.
