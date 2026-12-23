# Rameau Iron Rules

## [Global]
- **Project**: Rameau
- **Project-Environment**: **PVE-Native**
- **GitHub-Repo**: `catclever/Rameau` (Public)
- **Theme-Color**: `#722F37` (勃艮第酒红 / Burgundy)
- **Architecture**: Monorepo-ready (`backend/` Python FastAPI + `uv` + SQLite persistent job queue + standalone Worker; `docs/`; `frontend/` deferred).
- **Target Hardware**: PVE (Intel i7-1165G7 + Iris Xe iGPU via OpenVINO `/dev/dri`).
- **Environment**: **PVE-Native**. All heavy development tasks MUST be delegated to PVE remote agents using the `pve-dispatch` skill.
- **Thin-Client Git**: The local Mac is a "Dumb Editor" mirrored to the PVE. Do NOT force initialize `git init` locally. All Git operations (status, commit, history) MUST be delegated exclusively to the remote PVE sub-agents.
- **Zero Redis Policy**: Async audio processing uses SQLite (`WAL` mode) persistent job table + standalone Python Worker process (`rameau-worker`). Do NOT introduce Redis/Celery without explicit architectural approval.
- **Directory Hygiene**: Never write `.gemini/`, `kb/`, `tasks/`, or `docs/` metadata inside the source repo (note: user-facing engineering docs live in `docs/`; agent governance lives strictly in `~/.gemini/Projects/Rameau/`).

## [Main Agent]
- Maintain architectural purity and single-source-of-truth design in `docs/design.md`.
- Keep all Git operations, Python `uv` environment setup, OpenVINO inference, and test execution on PVE (`/root/Projects/Rameau`), using Mac solely for editing and Mutagen sync.
- Manage all tasks strictly via `kanban-task-manager` MCP and all knowledge strictly via `knowledge-manager` MCP.

## [Dev Agent]
- Backend lives in `backend/` using Python 3.11+ managed by `uv` (`src/` layout: `backend/src/rameau/`).
- Keep AI engine adapters (`src/rameau/engines/`) loosely coupled with lazy imports for heavy ML/DSP dependencies (`demucs-openvino`, `onnxruntime-openvino`, `chord-extractor`, `basic-pitch`, `crepe`, `librosa`, `music21`, `pyrubberband`) so core API/queue tests run fast without GPU weights.
- SQLite access must use WAL mode, foreign keys enabled, and atomic job claiming (`BEGIN IMMEDIATE`).
- Never modify task files in `~/.gemini/Projects/Rameau/tasks/`.

## [Ops Agent]
- PVE project root: `/root/Projects/Rameau`.
- Sync tool: Mutagen (`mutagen.yml` in repo root, `two-way-resolved`).
- All Git commits/pushes (`origin` -> `https://github.com/catclever/Rameau.git`) and PVE `uv`/`pytest` commands run on `Antigravity` (PVE).
