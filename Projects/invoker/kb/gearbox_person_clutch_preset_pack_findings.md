---
title: Out-of-the-Box De-Shell + Grammatical Person Single-Clutch Preset Pack (#040)
description: '#040 out-of-the-box standalone Gearbox person preset pack (vault/sightings/gearbox/presets/presets_manifest.json):
  4 production presets all hit 1.00/1.00/1.00/1.0000 Gearbox gates & 0% spurious science
  contamination (0p_format default for ValueTree ab7 0.70/1.80, 1p_embodied 93.8%
  1P / 0% cliché, 3p_narrator 100% 3P / 74.7% zero delta, 2p_direct 100% 2P / 74.1%
  zero delta), while experimental 1p_dialogue proves suppressing action verbs in Layer-0
  truncates ab7 stance (0%W/80%L vs 0p_format).'
date: '2026-12-07'
domain: gearbox-alidade
---

# Out-of-the-Box De-Shell + Grammatical Person Single-Clutch Preset Pack (`#040`)

## 1. Architecture & Contract Compliance
- Strictly adheres to `GEARBOX_CLUTCH_FORMAT_ID = "gearbox_v2_clutch"` and `CANONICAL_CLUTCH_NAME = "P_prose"` (`[16, 4096]` per language, `forbid_pre_user_soft_tokens = true`, `fade_start_step = null`).
- **One File Per Session (NEVER Stacked)**: Avoids `graveyard/layer0_multigear_soft_prefix_non_composability.md` by packaging standalone single-clutch `.safetensors` files selected statically per session/config path in `vault/sightings/gearbox/presets/` (`presets_manifest.json`, schema `"gearbox_v2_person_preset_pack_v1"`).
- **Modules**: `goblins/forage/gearbox_corpus.py` (`Narrator3PSceneSpec`, `Direct2PSceneSpec`, `STAGE_DIRECTION_MARKERS_ZH`, disjointness & person scorers), `orrery/gearbox.py` (`pure_1p_dialogue_delta`, `pure_3p_narrator_delta`, `pure_2p_direct_delta`, person eval suites), `orrery/gearbox_presets.py` (CLI & manifest packager), `orrery/tests/test_gearbox_presets.py`.
- **Unit & DAG Verification**: `.venv/bin/pytest -q orrery/tests/test_architecture_dag.py orrery/tests/test_gearbox.py orrery/tests/test_gearbox_embodied_delta.py orrery/tests/test_gearbox_presets.py orrery/tests/test_soft_token_coexistence.py` -> **`50 passed in 11.95s`**.

## 2. Five-Preset Empirical Scoreboard (`Qwen/Qwen3-8B` `8-bit` MLX + `gemini-4-hydrogen --double-blind-swap`)

| Preset ID | Tier | File (`4.1 MB` each) | Gearbox 4 Gates (`prose / mt / tech / PPL`) | Zero Delta Frac | Person Suite (`Implicit`) | Spurious Person on Science | Full-Stack `ab7` Oracle |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **`0p_format`** | `production_default` | `qwen3_8b_clutch_0p_format.safetensors` | **`1.00 / 1.00 / 1.00 / 1.0000`** | `68.4%` | `0.833` (`0.667`) | `0.0%` | **`0.70` Align / `1.80` Coh / `80%W 0%L`** 🏆 |
| **`1p_embodied`** | `production_ready` | `qwen3_8b_clutch_1p_embodied.safetensors` | **`1.00 / 1.00 / 1.00 / 1.0000`** | `67.7%` | **`0.938` (`0.875`, `1.00` triad, `0%` cliché)** | `0.0%` | `0.50` (`ab5` `0.60`, `1.00x` solo) |
| **`3p_narrator`** | `production_ready` | `qwen3_8b_clutch_3p_narrator.safetensors` | **`1.00 / 1.00 / 1.00 / 1.0000`** | **`74.7%`** | **`1.000` (`10/10`, `0%` 1P/2P intrusion)** | `0.0%` | *(3P narrative only)* |
| **`2p_direct`** | `production_ready` | `qwen3_8b_clutch_2p_direct.safetensors` | **`1.00 / 1.00 / 1.00 / 1.0000`** | **`74.1%`** | **`1.000` (`10/10`, implicit `60%→100%`, `0%` coach)** | `0.0%` | *(2P direct only)* |
| `1p_dialogue` | `experimental_everyday_only` | `qwen3_8b_clutch_1p_dialogue.safetensors` | `1.00 / 0.75 / 1.00 / 1.0000` | `64.5%` | `0.938` (`direct_dialogue +18.75%`) | `0.0%` | `0.20–0.30` (vs `0p_format` `0%W / 80%L`, `swap=1.00`) |

## 3. Key Negative & Boundary Finding (`1p_dialogue` vs `0p_format` on `ab7`)
- Training `1p_dialogue` with a 3rd Layer-0 negative trajectory suppressing stage-direction/action verbs (`我站/我走/我接过/我握紧`) lifted standalone spoken dialogue rate (`0.375 -> 0.5625`), **but** under full-stack `ValueTree ab7 + L24 Style` it suppressed dramatic physical action verbs needed to express stance and caused ultra-terse 11–22 char truncation (`Oracle Align = 0.20–0.30`, losing `0% W / 20% T / 80% L` against `0p_format` with `1.00` swap consistency).
- **Production Rule**: Use **`0p_format`** whenever stacking high-intensity `Slot 3 ValueTree` (`ab7`), and choose **`1p_embodied` / `3p_narrator` / `2p_direct`** for standalone grammatical-person roleplay, third-person fiction narration, or peer second-person interactive/epistolary sessions.
