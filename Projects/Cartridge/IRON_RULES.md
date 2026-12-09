# Cartridge Ironclad Rules

## [Global]
- **Project-Environment**: **Local** (Apple Silicon M2 Max 64GB Unified Memory + Google Colab CUDA Dual-Backend)
- **Workspace**: `/Users/kael/workbench/Cartridge`
- **Package & Venv Manager**: Strictly managed via `uv` (`uv run ...`). Never install packages into global system Python.
- **Scope Boundary**: Strictly use off-the-shelf pretrained SAEs (e.g., official `Qwen-Scope` `Qwen/SAE-Res-Qwen3.5-27B-W80K-L0_50` / `L0_100` or `Qwen3.5-9B` / Gemma Scope). NEVER implement from-scratch SAE pretraining or introduce heavy `sae-lens` runtime lock-in.
- **Credential Hygiene**: NEVER hardcode API keys in `pipeline/config.yaml` or source files. Always read secrets from `CARTRIDGE_LLM_API_KEY` (with `.env` fallback).
- **Cross-Platform Artifact Protocol**: All Cartridge v2 weights (`style_sae_slice.safetensors`, `keyword_patch.safetensors`, `logic_prompt.safetensors`, and per-layer `thought_L*_sae_slice.safetensors` / `style_L*_sae_slice.safetensors`) MUST be saved in framework-agnostic `.safetensors` format with `manifest.json` (`version: "2.x"`). Cartridge v1 format compatibility and `.pt` cartridge weight fallbacks are removed.
- **Cartridge v2.1 (Scheme A) Mother-Furnace & Precision Rules**: `Qwen/Qwen3-8B` mother-furnace runtime requires `8bit` MLX (`affine g64`) or `bf16` Torch (**4-bit strictly forbidden** for `v2.1` validation); `PP-MSAE` `B_delta [4096:8192]` is strictly for `Style` (never extract `Cognition`/`Worldview` from `B_delta`; use `Qwen-Scope W64K` or `B_content`).

## [Main Agent]
- Maintain centralized metadata, KB schemas, and Kanban tasks strictly inside `/Users/kael/.gemini/Projects/Cartridge/` via MCP tools (`kanban-task-manager`, `knowledge-manager`).
- Slice ONLY `[Global]` + `[Dev Agent]` when invoking `dev` sub-agents; never dump the entire `IRON_RULES.md`.
- Enforce the Single-Run Unit Test Policy: directly reuse `dev` sub-agent's verified unit test metrics unless `[POST_MERGE_TEST_REQUIRED]` is explicitly flagged.

## [Dev Agent]
- **Dual-Backend Parity (`auto | mlx | torch`)**: Every core pipeline stage (`assembler`, `logic_trainer`, `evaluate`, `play`, `compare`) MUST work on both Apple MLX (`mlx_lm` / `mlx.core`) and PyTorch/CUDA (`transformers` / `torch`) via `pipeline/backends/`.
- **MLX Hook Mandate**: On MLX, ALWAYS patch `__call__` on the Class (`LayerType.__call__` / `EmbedType.__call__`) with instance-level flags (`_is_style_layer`, `_is_concept_layer`, `_logic_prompt`) and restore in `finally` / `remove_hooks()`. NEVER patch `__call__` on an `mx.nn.Module` instance.
- **PyTorch Qwen3.5 Text-Backbone Optimization**: When loading multimodal `Qwen3.5` checkpoints (`Qwen3_5ForConditionalGeneration` / `AutoModelForCausalLM`), resolve the language model layers cleanly and support adaptive precision (`bf16` / `8bit` / `4bit`) + `gradient_checkpointing` for Stage B KL distillation.
- **SAE `b_dec` Branching (`apply_b_dec_to_input`)**: Automatically parse companion `<stem>_config.json` / `config.json` / `.safetensors` metadata. When `apply_b_dec_to_input == False` (e.g., `PP-MSAE` and `Qwen-Scope` on `Qwen3-8B`), NEVER subtract `b_dec` or fold `-W_enc_slice @ b_dec` (`pre = x @ W_enc.T + b_enc`). Fold `-W_enc_slice @ b_dec` ONLY when `apply_b_dec_to_input == True`.
- **v2.1 Zero `softplus_floor`, Bidirectional Clamping & Per-Layer Envelope**: Strictly forbid global `softplus_floor` on `v2.1` (`group_b_threshold_band` / `group_a_active_only`) and all `Cognition`/`Logic` slices; support per-layer heterogeneous SAE slices, bidirectional (`pos` boost + active-only `neg` suppression), per-layer gain envelopes (`alpha_pos_by_layer`, `alpha_neg_by_layer`, `max_delta_ratio_by_layer`), and cross-turn `theta_t = theta_base - s_t * G` threshold sensitization.
- **Draft & Testing Rules**: Write all modified/new workspace files using the `_task_<id>` draft suffix before extension, place formal unit tests under `Tests/`, and run tests via `uv run` without triggering `BypassSandbox: true` or `ask_question`.

## [Ops Agent]
- Verify `git status` and ensure zero `.bak` or `_task_*` draft files or plaintext credentials exist before committing or pushing.
