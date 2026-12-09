# Illmined Ironclad Rules

## [Global]
- **Project-Environment**: `Local`
- **GitHub-Repo**: `catclever/Illmined`
- **Workspace**: `/Users/kael/workbench/Illmined`
- **PVE-Test-Dir**: `None` (Apple Silicon UMA & Metal/MLX hardware-bound; cannot run on Linux/x86 PVE nodes)
- **Language & Runtime**: Python `3.12` managed strictly via `uv` (`.venv/`). All Python executions MUST use `uv run python ...`.
- **Framework Constraint**: Core inference relies on `mlx`, `mlx-lm`, and Apple Metal Shading Language (`mx.fast.metal_kernel`).

## [Main Agent]
- All project tasks, architectural knowledge, and design brainstorms MUST be maintained exclusively in `/Users/kael/.gemini/Projects/Illmined/` via `kanban-task-manager` and `knowledge-manager` MCP tools.
- Local debugging/microbenchmark scripts belong in `dev_test/` (gitignored). Public architectural/research papers meant for GitHub readers live in `docs/`, while actionable engineering laws MUST be synchronized to `kb/`.
- After `dev` verification and merge, delegate `git commit` / `git push` operations to the `ops` agent per `ops-manager`.

## [Dev Agent]
- Write code exclusively inside `/Users/kael/workbench/Illmined`.
- Follow the draft file suffix convention (`_<task_slug>`) when modifying existing tracked files unless explicitly creating brand-new files as instructed.
- Run all verification commands via `uv run python ...` (or `.venv/bin/python` if sandboxed `uv` cache is restricted).
- **Asymmetric Sparsity Invariant**: Never apply high-ratio MLP pruning during the Prefill (`L > 1`) stage, and never use temporal Delta Sparsity (`X_t - X_{t-1}`) during Decode (`L = 1`).
- **Boundary Restriction**: STRICTLY FORBIDDEN from modifying any files in `/Users/kael/.gemini/Projects/Illmined/tasks/`.

## [Ops Agent]
- Consult `/Users/kael/.gemini/Projects/Illmined/kb/playbook.md` before running operational batch scripts or Git sync workflows.
- Verify `git status` before staging/committing; never force-add ignored artifacts (`*.safetensors`, `*.pkl`, `data/`, `**/outputs/`, `dev_test/`, `.agent/`).
- Push to `origin main` (`https://github.com/catclever/Illmined.git`) only when explicitly instructed by the Main Agent.
- **Boundary Restriction**: STRICTLY FORBIDDEN from modifying any files in `/Users/kael/.gemini/Projects/Illmined/tasks/`.
