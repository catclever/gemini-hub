# IRON_RULES — ai-scout (Universal Scout / 万能斥候)

## [Global]
- **Project-Environment**: `Local`
- **Primary-Workspace**: `/Users/kael/Projects/ai-scout`
- **PVE-Test-Dir**: `None`
- **Core-Stack**:
  - **Runtime & Tactical Console**: **Julia** (`Scout.jl`, strictly managed via `julia --project=.`).
  - **Local Inference Backend**: Self-hosted local/LAN inference (`llama.cpp` / `mlx_lm.server` serving quantized `.gguf` or MLX 4-bit weights; zero cloud LLM API dependency in production).
  - **Model Forge (`forge/`)**: Decoupled Python fine-tuning script (Colab GPU `Unsloth` / local `MLX-Tune`) targeting `Qwen3-4B` / `Gemma 4 E4B`. Communicates with `Scout.jl` strictly via `trajectories.jsonl` (input) and `.gguf` / MLX weights (output).
  - **Legacy v0 Prototype**: Ruby files (`scout.rb`, `Gemfile`, `idea.md`) represent the April 2026 v0 prototype; preserve or archive cleanly into `legacy/` before initial Git commit when `Scout.jl` lands.
- **Tactical Doctrine ("只探测，不破坏；只递刀，不开火")**:
  - Scout cartridges (`AppBundle`, `Web`, `Ops`, `Mobile-Static`) are strictly **read-only reconnaissance probes**.
  - Scout MUST NEVER autonomously mutate host/server state, restart services, or hijack browsers. All actionable next steps (`open <scheme/url>`, `curl ...`, `ssh ...`) MUST be emitted as evidence-backed **Command Cards** for human execution in the Commander Tactical Console.

## [Main Agent]
- All project metadata, knowledge cards, and tasks live exclusively under `/Users/kael/.gemini/Projects/ai-scout/`. Never write `.agent/`, `kb/`, or `tasks/` into `/Users/kael/Projects/ai-scout/`.
- Use `knowledge-manager` MCP (`kb_search`, `kb_read`, `kb_record`, `kb_audit`) and `kanban-task-manager` MCP (`list_tasks`, `create_task`, `update_task_status`, `update_task_content`) exclusively for KB and Kanban mutations.
- Run `kb_audit` before presenting any architectural or protocol change.
- Slice `IRON_RULES.md` (`[Global]` + target role section) when dispatching sub-agents.

## [Dev Agent]
- Always run Julia inside the project virtual environment (`julia --project=/Users/kael/Projects/ai-scout`).
- **Command Injection Immunity**: Execute external probe binaries (`rg`, `asar`, `unzip`, `otool`, `curl`, `ssh`) exclusively via Julia native `Cmd` literals (`` `rg -n $pattern $dir` ``) and `pipeline(...)`. NEVER concatenate shell strings into `sh -c`.
- **Run-Scoped Sandboxes**: Temporary extraction directories MUST use per-run UUID/timestamp paths (`/tmp/ai_scout_<run_id>`) and clean up ONLY their own path (never glob-delete `/tmp/ai_scout_*`).
- **Wire Protocol Ergonomics**: NEVER ask small local models (4B–8B) to pass double-escaped JSON strings inside tool-call parameters. Use flat probe action frames and grammar-constrained final structured output.
- **Warm Execution**: Design around a persistent REPL / Tactical Console session (and precompilable module boundaries) to avoid Julia TTFX cold-start latency on repeated recon runs.

## [Ops Agent]
- Always verify `git status` before switching branches or restoring files (note: repository was initialized with 0 initial commits during v0).
- Heavy LoRA / GRPO fine-tuning jobs under `forge/` MUST be dispatched to remote Colab GPU via the `colab` sub-agent (`colab-usage` SOP) unless explicitly running a lightweight local MLX smoke test approved by the user.
