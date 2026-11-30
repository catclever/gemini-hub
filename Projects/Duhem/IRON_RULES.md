# Project Iron Rules: Duhem

## [Global]
- **Project**: Duhem
- **Project-Environment**: Pure-Remote
- **GitHub-Repo**: catclever/Duhem
- **Theme-Color**: #3B4990
- **Local-Workspace**: None (Cloud-Only via Google Antigravity Remote Project `/workspace/Duhem`)
- **PVE-Test-Dir**: `/root/Projects/Duhem`
- **PVE-Dev-Server-Cmd**: `None`
- **Centralized Metadata**: `/workspace/gemini-hub/Projects/Duhem` (or `~/.gemini/Projects/Duhem`)
- **Single Source of Truth**: The GitHub repository (`catclever/Duhem`) is the sole authoritative codebase, with `/root/Projects/Duhem` on PVE serving as the Modal Cloud execution host and `runs/` trajectory archive. Do NOT create local source clones or install `modal` on Mac.
- **Language & Environment**: Python 3.9+ managed strictly via `uv` (`.venv` at `/root/Projects/Duhem/.venv` on PVE). Core offline analysis, forensics, and `unittest` suites MUST run cleanly on Python stdlib without requiring live Modal/network access.
- **Zero-Extra-Bill Modal Guardrail**: Every Modal execution MUST enforce `BillingCircuitBreaker` (`Billed Cost == $0.00` within Starter free credits and explicit `--max-budget-usd` cap).

## [Main Agent]
- **Cloud-First Execution**: When running inside the Antigravity Remote Project (`/workspace/Duhem`), execute code/forensics tasks via the cloud sandbox or sub-agents and manage `kb/` and `tasks/` exclusively via MCP (`kanban-task-manager`, `knowledge-manager`) in `/workspace/gemini-hub/Projects/Duhem`.
- **PVE Modal Execution**: Trigger live Modal canary, batch, or `--re-eval` runs on PVE (`/root/Projects/Duhem/.venv/bin/python`) after syncing commits to `/root/Projects/Duhem`.
- **Metadata Sync**: Whenever `kb/`, `tasks/`, or `IRON_RULES.md` are updated inside `/workspace/gemini-hub`, commit and push `catclever/gemini-hub` so Mac, PVE, and future cloud sandboxes stay synchronized.

## [Dev Agent]
- **Workspace Path**: `/workspace/Duhem` (or designated staging directory during initial migration)
- **Package Structure**: Keep evaluation runners under `duhem/swe_bench/`, trajectory forensics & behavioral pathology classifiers under `duhem/forensics/`, curated probe definitions under `duhem/probes/`, and stdlib unit tests under `tests/`.
- **Directory Hygiene**: Never write `.gemini/`, `kb/`, or `tasks/` inside the source repository, and keep `runs/` out of Git version control.
- **Task Boundary**: You are STRICTLY FORBIDDEN from modifying task markdown files in `tasks/`, calling `ask_question`, or calling `BypassSandbox: true`.

## [Ops Agent]
- **Git & PR Delivery**: Commit all verified changes to feature/task branches and push to `origin` (`catclever/Duhem`), syncing `/root/Projects/Duhem` on PVE on demand when running Modal evaluations or offline trajectory forensics over `/root/Projects/Duhem/runs/`.
