# Project Iron Rules: zoetrope

## [Global]
- **Project**: zoetrope
- **Project-Environment**: Local
- **Canonical Workspace (Mac)**: `/Users/kael/Projects/zoetrope` (local Git `main` branch; no PVE Mutagen sync)
- **PVE-Test-Dir**: None
- **Centralized Metadata**: `~/.gemini/Projects/zoetrope/`
- **Toolchains & Virtual Environments**:
  - **Python**: Strictly use `uv` (`uv venv` / `uv run`) for all offline baking scripts and tooling.
  - **Blender / GPU Baking**: Execute locally on Mac (Metal/CPU) without touching PVE memory.
- **Service Deployment & Ports**:
  - Local WebGL2 Zoetrope Player / preview server binds `127.0.0.1` (or `localhost`) on dedicated port `18090` (avoiding `psy_garden` ports `18087`/`18088`).

## [Main Agent]
- Orchestrate architecture, knowledge cards (`knowledge-manager` MCP), and Kanban tasks (`kanban-task-manager` MCP) in `~/.gemini/Projects/zoetrope/`.
- Follow Type 1–4 task routing (`dev-manager` for coding/Blender baking/WebGL2 implementation; `ops-manager` for high-cost batch runs or Git pushes).
- Never store `.gemini/`, `kb/`, `tasks/`, or `docs/` inside `/Users/kael/Projects/zoetrope`.
- Before presenting architectural designs, run `kb_audit` against `zoetrope`; before dispatching sub-agents, distill relevant `kb/` specs (especially `kb/zoetrope_uv_reel_architecture_and_mvp.md`).

## [Dev Agent]
- Develop and verify code, Python/Blender UV reel baking scripts, unit tests, and the WebGL2 player locally inside `/Users/kael/Projects/zoetrope` using `uv`.
- Follow `kb/zoetrope_uv_reel_architecture_and_mvp.md` hard invariants (12-bit lossless UV encoding, Seam-Aware 4-tap shader filtering, `UNPACK_PREMULTIPLY_ALPHA_WEBGL = false`, real 3D AO/normal aux map).
- Never write `.gemini/`, `kb/`, or `tasks/` inside `/Users/kael/Projects/zoetrope`, and never edit task markdown files in `tasks/`.

## [Ops Agent]
- Handle Git commits/pushes (when a remote is configured) and high-cost batch asset baking locally in `/Users/kael/Projects/zoetrope`, curating verified commands into `kb/playbook.md`.
- Never modify `tasks/` directly; suspend with `[ESCALATE_TO_PARENT]` if an operation exceeds sandbox bounds.
