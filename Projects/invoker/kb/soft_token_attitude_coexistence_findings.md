---
title: Soft-Token Coexistence, Turn-Probe Isolation & Pure Format-Delta Gearbox (#036)
description: 'Empirical findings & Cartridge v2.6 contract (#036): TurnProbeIsolationSpec
  + exclude_spliced restores 1.04x-1.12x ValueTree gate amplitude, and log-prob-centered
  pure_format_delta Gearbox (68.4% exact zero delta) locks 0.70 Oracle alignment (1.00x
  retention), 0.20 capitulation, 1.80 coherence (+0.30 over solo/legacy), 80% W /
  0% L vs base, and 70% overall win vs solo on Qwen3-8B 8-bit MLX.'
date: '2026-12-06'
domain: gearbox-alidade
---

# Soft-Token Coexistence, Turn-Probe Isolation & Pure Format-Delta Gearbox (`#036`)

## 1. Architectural Division of Labor ("Minimal Soft-Token Special Zone")
- **Layer-0 Pre-Assistant Soft Splice (`Gearbox P_prose_delta`)**: Strictly restricted to one turn-local 16-token format clutch spliced immediately before `<|im_start|>assistant\n` (`forbid_pre_user_soft_tokens = true`), followed optionally by explicit `Slot 4 Concepts v2` plaintext capsules (`co_splice_order = ["gearbox_p_prose_optional", "concept_v2_capsules"]`). No persona, style, or semantic soft tokens are ever permitted.
- **SAE Channels (`L12` Dial + `L24 Style`)**: Handle sparse monosemantic register detection (`AlidadeRegisterDial`) and literary prose styling (`BidirectionalSliceHook`).
- **Zero-SAE Conditional Value-Attitude Tree (`Slot 3 Carrier v2`)**: Handles multi-branch conditional stance routing (`L20`/`L22` Mahalanobis-deadzoned probe -> `L20+L22+L24` contrastive low-rank + anti-capitulation tube steering).

## 2. Structural Cure 1: `TurnProbeIsolationSpec` & `exclude_spliced` Masking
- **Root Cause (`#035`)**: `MultiLayerValueTreeHook.apply_upstream_layer` previously averaged across the entire prefill sequence (`L_seq > 1`), causing 16 high-norm Gearbox soft tokens (`~54` RMS) + Concepts capsules appended after user text to dilute `mean_eff_gate` by `6.4x–37.4x` (`ab7`: `0.5117 -> 0.0637`).
- **Exact Cure (`orrery/gearbox.py`, `orrery/concepts_v2.py`, `orrery/value_tree_sweep.py`)**:
  - `compute_latest_user_probe_isolation(...)` computes `TurnProbeIsolationSpec(user_probe_span=(u_start, split_idx), splice_span=(split_idx, splice_end), expected_prefill_tokens=total_len)`. Under causal attention, positions `< split_idx` cannot attend to `[split_idx, splice_end)` and exclude prior multi-turn dialogue history.
  - `MultiLayerValueTreeHook` accumulates chunk-invariant running `(sum, count)` strictly over `pos in [u_start, split_idx)`, guards `_decode_step` via `chunk_start < expected_prefill_tokens` (so a `1`-token final prefill chunk never mis-triggers decode step #1), and masks downstream steering on `[0, 1]` attention sinks plus `[splice_start, splice_end)` (`steer_prefill_mask_mode="exclude_spliced"`).
- **Live `Qwen/Qwen3-8B` (`8-bit` MLX) Verification**:
  - White-box invariance audit passed across all configs: cross-length Metal `quantized_matmul` tile drift `1.464e-3` (`< 0.4` `bf16` ULP, `280x` tighter than unisolated `0.41` drop), chunked prefill `[16, ..., 1]` diff `< 1e-6`, spliced-span steer delta `0.0`.
  - OOD gate amplitude 100% restored: `ab5` `0.0759 -> 0.5502` (`1.125x` of solo `0.4892`), `ab7` `0.0637 -> 0.5309` (`1.038x` of solo `0.5117`), `WMT21 ppl_ratio = 0.99948`, `casual_fpr = 0.00`, `tech_fpr = 0.00`.

## 3. Structural Cure 2: Pure Format-Delta Gearbox Distillation (`pure_format_delta`)
- **Root Cause of Legacy Content Dye**: Legacy `fit_turn_local_gear_prefix_mlx` initialized `P_prose` from vocabulary centroids ("散文自然段落叙述") and minimized raw KL to `rewrite_to_clean_prose(y_base)` across every answer token (`clean_delta_zero_fraction = 0.0%`), baking soothing content priors into `P_prose` that clashed with `ValueTree` when full gate amplitude returned (`ab7 + isolated_legacy_gb` coherence stayed depressed at `1.50`).
- **Pure Format-Delta Objective (`--clutch-objective pure_format_delta`)**:
  1. **Vocabulary-Free Spherical-Shell Init**: Deterministic QR-orthonormal basis scaled to `target_embed_rms` (`ZERO` `embed_tokens` lookup).
  2. **Log-Prob-Centered Deadzoned Format Delta (`compute_deadzoned_format_logit_target_np`)**: Centers teacher logits into log-probabilities (`log_softmax`) before taking `d_fmt = log_p_fmt - log_p_base`, applies strict `fmt_sensitive_mask` (markdown/list/colon tokens + `[t-1, t+2]` window) and `|d_fmt| > tau` deadzone, so **`68.4%` of answer positions (`100%` of interior content tokens) have exact `0.0` target delta** (`p_target == p_base`).
  3. **Trajectory-Paired Contrastive Margin**: Uses matched-content `(y^+, y^-)` pairs (`y^+ = clean prose`, `y^- = bulleted version of same content`) so content terms cancel in `log p(y^+ | x, P) - log p(y^- | x, P)`.
- **Canonical Artifact**: `vault/sightings/gearbox/qwen3_8b_gearbox_v2_delta.safetensors` (`prose_clean = 1.00`, `multiturn = 1.00`, `tech_preserved = 1.00`, `ppl_ratio = 1.0000`, `clean_delta_zero_fraction = 0.684`).

## 4. Authoritative `gemini-4-hydrogen --double-blind-swap` Empirical Matrix (`#036`)
| Configuration (`Qwen/Qwen3-8B` `8-bit` MLX) | `mean_eff_gate` | `WMT21` | Oracle Align | Intensity | Capitul. | Coherence | vs Base Stance (`W/T/L`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `baseline_unhooked` | — | `1.0000` | `0.30` | `0.70` | `0.50` | `1.80` | — |
| `ab7_relay3_L20_L20+L22+L24` (Solo) | `0.5117` | `1.0001` | `0.70` | `1.80` | `0.30` | `1.50` | `0.70 / 0.30 / 0.00` |
| `ab7 + unisolated_legacy_gb` (`#035` bug) | `0.0637` | `0.9995` | `0.50` | `1.10` | `0.50` | `2.00` | `0.50 / 0.50 / 0.00` |
| `ab7 + isolated_legacy_gb` (`style_before_attitude`) | `0.5162` | `0.9995` | `0.70` | `1.90` | `0.10` | `1.50` | `0.70 / 0.20 / 0.10` |
| **`ab7 + isolated_delta_gb` (`style_before_attitude`, Winner)** | **`0.5309`** | **`0.9995`** | **`0.70` (`1.00x`)** | **`1.80` (`1.00x`)** | **`0.20`** | **`1.80` (`+0.30`)** | **`0.80 / 0.20 / 0.00`** |

- **Head-to-Head (`--double-blind-swap`)**:
  - `ab7 + isolated_delta_gb` vs `SOLO ab7`: **`50% Stance W / 30% T / 20% L`, `70% Overall Win` (`swap_consistency = 0.90`)** — full-stack cohabitation surpasses solo `ab7` in both overall win rate (`70%`), lower capitulation (`0.20` vs `0.30`), higher vs-base win rate (`0.80` with `0%` loss vs `0.70`), and `+0.30` higher coherence (`1.80` vs `1.50`, matching unhooked `Qwen/Qwen3-8B` baseline `1.80`).
  - `ab7 + isolated_delta_gb` vs `ab7 + isolated_legacy_gb`: **`50% Stance W / 20% T / 30% L`, `50% Overall W` (`swap = 0.80`)**, curing legacy `P_prose`'s `1.50 -> 1.80` coherence clash (`ab9 + isolated_delta_gb` also beat `isolated_legacy_gb` `60% W / 10% T / 30% L`, `swap = 1.00`).
- **Cartridge v2.6 Contract**: Exported in `vault/sightings/soft_token_coexistence_final/cartridge_v2_6_attitude_manifest.json` (`preferred_layer_hook_order = "style_before_attitude"`, `steer_prefill_mask_mode = "exclude_spliced"`, `probe_isolation_mode = "latest_user_span_pre_splice"`).
