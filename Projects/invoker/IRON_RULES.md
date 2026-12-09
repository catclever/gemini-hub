# Invoker (Magician / Alchemy v2) Ironclad Rules

## [Global]
- **Project-Environment**: `Local`
- **Theme-Color**: `#5B2E6B` (Arcane Amethyst (秘法紫晶))
- **Unified Source Root**: `/Users/kael/workbench/magician` (Git root containing `arcana/`, `goblins/`, `astromancy/`, `orrery/`, `alchemy/`, `golemry/`).
- **PVE-Test-Dir**: `None`
- **Hardware Topology**: Local 64GB Unified Memory Mac (Apple MLX + local small-model PoC) + Google Colab Pro (CUDA `bf16` heavy extraction & full SAE/Meta-Furnace training).
- **Legacy Preservation**: Never delete or overwrite existing 2024–2025 historical scripts in `alchemy/`, `goblins/`, or `golemry/`. All modern code follows the **Magician Arcane Architecture & Naming Charter** (`-y` arcane discipline suffix):
  - `arcana/`: universal shared foundation (pluggable `backends/` `MLXBackend`/`TorchBackend`/`MockBackend`, backbone loading & hooks in `conduit.py`, dual-provider judge in `oracle.py`, PPL/repetition/leakage metrics in `metrics.py`). ZERO imports from `goblins`, `astromancy`, or `orrery`.
  - `goblins/forage/`: corpus acquisition, cleaning, cataloging, and Tier-B/Gearbox intake (`ledger`, `sieve`, `almanac`, `vault_intake`, `quarry`, `gleaner`, `gearbox_corpus`). ZERO imports from `astromancy` or `orrery`.
  - `astromancy/` (占星术): standalone SAE furnace forging, calibration, sighting, and parallel orbits discipline (`flux`, `plate`, `rings`, `ephemeris`, `chart`, `forge`, `tide` soft clamping, `rehearsal` Step-3 showcase, `oculus` narrow Probe Service Facade defining `FeatureProbe`, `astromancy/sighting/`, `astromancy/orbits/`). ZERO imports from `orrery`. Never introduce stage-number names (`step1`, `step3`) or cross-module private `_` imports.
  - `orrery/` (天体仪): top-level live neural-circuit & Scheme C dynamics package (`zenith` 4-floor probe, `conjunction` `#014` sparse bridge, `alidade` `#018`/`#021` context-gated register furnace & gearbox, and reserved `afterglow` `#013`/`#015` plasticity). Consumes SAE probe primitives EXCLUSIVELY via `astromancy.oculus` (and heldout eval/touchstone helpers via `astromancy.rehearsal` / `astromancy.sighting`).
  - `vault/`: gitignored local artifacts (`corpora/`, `furnaces/`, `cards/`, `bridges/`, `orbits/`, `sightings/`).
- **Data Purity Rule (Route 2B)**: STRICTLY FORBIDDEN from using LLMs to positively synthesize fictional philosophical essays or persona positive samples. All positive training text MUST be 100% authentic human multi-author text. (Allowed exception: LLM-generated *questions/prompts* for Logic-layer KL distillation; they are prompts, not style positives.) Known machine-translated sets (PAWS-X zh train, Chinese-STS-B) are banned.
- **Corpus Tier Rule**: Tier-A (reproducible: PKU Paraphrase Bank, public-domain Bible versions, public-domain translations with translator died ≤1975; NIST08/WMT21 eval-only) is the primary training source. Tier-B (copyrighted) = ONLY files the user personally places in gitignored `vault/corpora/private_local/`; agents MUST NEVER search, scrape, or download from shadow libraries. Tier-B raw text / aligned pairs never enter Git, logs, public datasets, or released data cards. Tier-B intake checks: translator attribution vs. copyright page, punctuation OCR integrity (——/……/；), publication year < 2022.
- **Cross-Platform Precision Rule**: Colab trains/extracts in `bf16`; local Mac MLX MUST run `8-bit` or `bf16` (NEVER `4-bit` for SAE soft clamping due to residual drift).
- **Qwen3.5 Hybrid Attention Rule**: When hooking `Qwen3.5-9B`, NEVER hook `linear_attention` (Gated DeltaNet) layers; hook ONLY `full_attention` anchor block outputs (`Layer 19` / `Layer 23`).
- **Virtual Environment**: Use `uv` at the unified repo root `/Users/kael/workbench/magician` (`pyproject.toml` + `.venv`) for `arcana`, `goblins/forage`, `astromancy`, and `orrery`.
- **Metadata & Secret Hygiene**: Never place `.gemini/`, `kb/`, `tasks/`, or `docs/` inside `/Users/kael/workbench/magician`. Never commit plaintext API keys or `HF_TOKEN`.

## [Main Agent]
- Follow the v2.1 Roadmap & Scheme C progression (`#013` `orrery/afterglow.py` dynamic threshold sensitization, `#014` `orrery/conjunction.py` sparse bridge, `#015` multi-timescale plasticity, `#018`/`#021` `orrery/alidade.py` register furnace & gearbox). Keep `astromancy/orbits/` (`SubspaceBank`) as a parallel research track, NOT on the critical path.
- `astromancy/orbits/` must never serve as both training-pair miner and evaluation judge; the independent judge is `astromancy/sighting/touchstone.py` (`StylometricJudge`) + held-out authors + `arcana/oracle.py` blind review.
- Always invoke `kb_audit` before presenting major technical proposals and keep Kanban synchronized via `kanban-task-manager` MCP.
- Always slice this file and inject ONLY `[Global]` + the matching role section into sub-agents.

## [Dev Agent]
- Write new code strictly inside the appropriate top-level discipline under `/Users/kael/workbench/magician`: `arcana/` (shared foundation), `goblins/forage/` (corpus), `astromancy/` (SAE forging, `tide`, `rehearsal`, `oculus`, `sighting`, `orbits`), or `orrery/` (live neural-circuit mechanisms & dynamics) — respecting the strict 4-layer acyclic DAG (`arcana <- goblins.forage <- astromancy <- orrery`) and consuming SAE probe primitives from `orrery/` exclusively through `astromancy.oculus`. Never touch 2024–2025 legacy scripts in `alchemy/`, `goblins/`, or `golemry/`.
- Keep all backbone integrations behind `arcana.conduit.BackboneAdapter` supporting `Qwen3-8B`, `Qwen3.5-9B`, and `Gemma 4`.
- **Soft Clamp Rule**: NEVER apply `alpha * softplus(c - f)` to inactive sparse features (degenerates to a constant v1-style vector). Use A) amplify-active-only, B) near-threshold floor (`theta - delta < z <= theta`), and/or C) punctuation/function-word position mask.
- **orbits SubspaceBank Rule**: start with supervised `Content` + `Style` + unnamed `Residual` slots; grow new slots only when new supervision exists (freeze old slots + HSIC orthogonality); per-sample presence gate `g_k(x)`; NO unsupervised free-competing slots.
- **Activation Streaming Rule**: On Colab, generate activations on-the-fly (forward only up to the target layer + shuffle buffer); do not cache full activation datasets to disk.
- All exported SAE/Meta-Furnace weights MUST be framework-agnostic `.safetensors` compatible with both PyTorch (Colab) and Apple MLX (`Cartridge v2`).
- Dual-provider LLM utility (`arcana/oracle.py`) must support both OpenAI-compatible APIs and Google `google-genai` SDK via environment variables only (zero hardcoded keys).
- Never trigger interactive popups, `BypassSandbox: true`, or raw task file edits; escalate via `[ESCALATE_TO_PARENT]` if needed.

## [Ops Agent]
- Before staging/committing legacy files in `magician`, scan for plaintext tokens (especially `golemry/experimental station.ipynb`) and ensure secrets are redacted first.
- Never force-push or upload large weights (`.safetensors`, `.pt`, activation caches) to Git.
- Ensure `.gitignore` covers `vault/` and `vault/corpora/private_local/` (plus legacy `alchemy/data/private_local/`) and all raw/aligned corpus shards before any commit.
