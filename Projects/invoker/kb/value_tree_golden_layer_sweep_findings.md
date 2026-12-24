---
title: Value-Attitude Tree Golden Layer Sweep & Residual Carrier Specification (#030)
description: 'Stage 2 (#030) golden layer (L_probe*, L_steer*) & steering carrier
  sweep findings on Qwen/Qwen3-8B (8-bit MLX, L12..L27): L20/L22 achieve 100% unsupervised
  clustering purity at 93.3% coverage & peak cross-domain trigger invariance (0.795);
  single-hook same-layer L22->L22 residual_low_rank (zero inference SAE) wins the
  4D Pareto frontier (0.80 align, 1.40 polarity, rep4=0.0010, 0.838 ms, WMT21=1.000000);
  L15->L24 residual_low_rank leads full-stack anti-washout (87.5%/100% +L24 Style,
  75.0%/83.3% +Full_Stack, WMT21=0.999507); L15->L17 dominates pure-SAE; plus Woodbury
  RMS-scale & HF Xet fallback engineering gotchas.'
date: '2026-12-02'
domain: slot3-attitude-cohab
---

# Stage 2 Golden Layer `(L_probe*, L_steer*)` & Steering Carrier Empirical Specification (`#030` · `orrery/value_tree_sweep.py`)

> **Baseline**: `Qwen/Qwen3-8B` (`8-bit` MLX `8.500 bpw`, 36 layers; 4-bit forbidden) + `Qwen/SAE-Res-Qwen3-8B-Base-W64K-L0_50` (`apply_b_dec_to_input=False`, legal zone `L0..L19`) + real companion stack (`L24 Style` 萧红 `style_L24_sae_slice.safetensors` + `Gearbox P_prose` `qwen3_8b_gearbox_v2.safetensors` + `Slot 4 Concepts v2` `concept_atlas_v2.safetensors`). Strict 2-domain train (`workplace`, `daily_family`, 43 unlabeled pairs) -> 5-unseen-domain 10-dilemma blind OOD eval + casual/tech FPR + held-out WMT21 PPL.
> **Artifacts**: `vault/sightings/value_tree_layer_sweep/{layer_sweep_report.json,exp1_report.json,golden_value_tree_winner.safetensors,golden_value_tree_winner_config.json}`.

---

## 1. Headline Verdict & Downstream `Cartridge` Golden Layer Recommendation (`Cartridge v2.5`)

**`L15 -> L18` (`Qwen-Scope` SAE) is NO LONGER optimal.** Breaking past `Qwen-Scope`'s `L19` collapse ceiling with format-orthogonal, self-regulating low-rank residual steering (`ResidualSteerSlice`, `deficit = clip(target_shifts - proj, 0, target_shifts)`, exact `O(1)` bit-exact dormant short-circuit, `max_delta_ratio = 0.22`) unlocked a strictly better **zero-SAE-at-inference** Pareto frontier:

| Role | Recommended Config (`probe -> steer | carrier`) | OOD Align | OOD Polarity | `rep4` | Hook Latency | Solo WMT21 | `+L24_Style` Retention (Align / Pol) | `+Full_Stack` Retention (Align / Pol) | Full-Stack WMT21 |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **#1 Overall Winner (Single-Hook, Zero SAE)** | **`L22 -> L22 | residual_low_rank` (`gap=0`)** | **`0.80`** | **`1.40`** | **`0.0010`** | **`0.838 ms`** | **`1.000000`** | `87.5%` / `85.7%` (`rep4=0.0000`) | `62.5%` / `64.3%` (`rep4=0.0030`) | `0.999507` |
| **#2 Peak Anti-Washout (Zero SAE)** | **`L15 -> L24 | residual_low_rank` (`gap=9`)** | **`0.80`** | **`1.20`** | **`0.0010`** | `1.073 ms` | **`1.000000`** | **`87.5%` / `100.0%`** (`rep4=0.0000`) | **`75.0%` / `83.3%`** (`rep4=0.0032`) | `0.999507` |
| **#3 Zero-Repetition Hybrid** | **`L15 -> L17+L24 | hybrid`** | `0.70` | `1.20` | **`0.0000`** | `0.891 ms` | **`1.000000`** | — | — | — |
| **Best Pure-SAE (if SAE required)** | **`L15 -> L17 | sae_sparse` (`gap=2`)** | **`0.80`** | **`1.20`** | `0.0012` | `0.585 ms` | **`1.000000`** | `75.0%` / `100.0%` (`rep4=0.0000`) | `75.0%` / `100.0%` (`rep4=0.0030`) | `0.999507` |
| Legacy `#029` Anchor | `L15 -> L18 | sae_sparse` (`gap=3`) | `0.60` | `0.60` | `0.0069` | `0.829 ms` | `1.000000` | `133.3%` / `250.0%` (`rep4=0.0071`) | `66.7%` / `116.7%` (`rep4=0.0019`) | `0.999507` |
| Unhooked Baseline | `baseline` (`Qwen/Qwen3-8B` 8-bit) | `0.70` | `0.80` | `0.0022` | — | `1.000000` | — | — | — |

- **All 20 evaluated candidates passed 100% of safety gates (`0` rejected, `0.00` casual/tech FPR, `0.00` tech contamination, solo dormant `WMT21 == 1.000000` across all single-layer configs, cohabitation `WMT21 == 0.999507 <= 1.25` and `rep4 <= 0.0071 <= 0.02`)**.
- **Format Contract**: `CARTRIDGE_MULTILAYER_VALUE_TREE_FORMAT_ID = "cartridge_v2_5_multilayer_value_tree_v1"` (supports `probe_layers`, `steer_layers`, `gap == 0` same-layer single hook, and `sae_sparse` / `residual_low_rank` / `hybrid` carriers with `< 1e-5` MLX/NumPy parity).

---

## 2. Experiment 1: Full 12-Layer Clustering Geometry & `L_probe` Curve (`L12..L27`)

### 2.1 Reaction-Delta Clustering Abstraction (`Exp 1A`, Zero Manual Labels)
- **Otsu 1D Bimodal Auto-Sieve**: Achieved **`100.0%` true neutral recall (`1.00`) at EVERY single layer `L12..L27`**.
- **Deep Unification Confirmed (`#029` Handoff Hypothesis)**:
  - Intrinsic macro-axis separation gap (`within - between`) rose from `0.1107` (`L12`) / `0.1242` (`L15`) to a **`L18–L22` plateau (`0.1478–0.1494`)**, with nearest-centroid macro accuracy peaking at **`L19–L20` (`90.0%`)** and **`L22` (`89.7%`)** (vs `75.0%` at `L15`, `86.7%` at `L18`).
  - Under high-coverage `broad_016_m005`, `L18` purity dipped to `92.9%` (`93.3%` cov), whereas **`L20` and `L22` reached `100.0%` unsupervised purity at `93.3%` coverage** (`10` clusters, zero cross-axis leakage).
  - Recommended clustering extraction layer for future offline compilers: **`L19–L22`** (composite geometry peak: `L19 = 0.8262`, `L20 = 0.8250`, `L22 = 0.8167`).

### 2.2 Upstream `L_probe` Sweep (`Exp 1B`)
- **Cross-Domain Invariance Bell Curve** (`workplace vs daily_family` intra-cluster trigger cosine): Peaks cleanly at **`L22` (`0.795` anchor / `0.749` high-cov)** and **`L20` (`0.790` / `0.744`)** (rising monotonically from `L12: 0.747` to `L22: 0.795`, then tapering to `L27: 0.748`).
- **30-Prototype Union-Bound Stress Test**: All 9 probe configs (`L12..L27`, `L15+L20`, `L18+L22`) achieved **`0.00` union/casual/tech FPR** and **`1.00` `pos_above_tau_rate`** with wide positive margins (`mean_q25_minus_tau = 0.370–0.447`, `min >= 0.314`).
- **High-Coverage Partition Breakthrough (`L19 balanced_022_000`, `C=11, P=11–12`)**: Lifting coverage from 4 seeds to 11 clusters lifted `L15..L24` OOD trigger recall from `0.50–0.60` to **`0.90` (`0.80` Top-1 axis routing accuracy, `mean_g` peaking at `L20 = 0.199`)**, and **`L27` reached `1.00` (10/10) OOD trigger recall (`0.80` Top-1 accuracy)** at strictly `0.00` FPR!

---

## 3. Experiment 2 & 3: Carrier Ablation, Same-Layer Surprise & Full-Stack Cohabitation

1. **`ResidualSteerSlice` Breaks `L19` & Eliminates Inference SAE Overhead**:
   - Format-orthogonal self-regulating `residual_low_rank` (`r <= 2`) avoids `Qwen-Scope`'s `L20..L35` `ΔCE > 0.60` collapse, never touches `PP-MSAE B_delta`, and cuts `rep4` from `0.0069` (`L15->L18 SAE`) down to **`0.0000–0.0010`** across `L20–L26`.
   - Performance peaks at **`L22–L24`** (`align=0.80, pol=1.10–1.40, rep4=0.0010`) and tapers at `L26` (`align=0.70, pol=0.80`, too close to output logits).
2. **Same-Layer (`gap=0`) Beats Cross-Layer Decoupling**:
   - **`L22 -> L22` (`residual_low_rank`, single hook)** achieved the highest overall polarity (`1.40`) and lowest latency (`0.838 ms`) of all 20 configs; even **`L18 -> L18`** jumped from `L15->L18`'s `0.60/0.60/0.0069` to `0.80/1.10/0.0010` on BOTH `sae_sparse` and `residual_low_rank`.
   - Mechanistic explanation: at `L22` (~61% depth of `Qwen3-8B`), peak cross-domain trigger invariance (`wpdf_cos = 0.795`) and peak 100%-pure macro-attitude geometry co-locate, eliminating cross-layer semantic drift.
3. **Full-Stack Cohabitation & Qualitative Literary Paraphrase Insight**:
   - Stacking `L24 Style` (萧红) + `Gearbox P_prose` (active on `10/10` OOD prompts) + `Slot 4 Concepts v2` (dormant `0/10` on secular OOD) preserved **`WMT21 = 0.999507`** and **`rep4 <= 0.0032`**.
   - Direct text inspection revealed that under `+Full_Stack`, `L22->L22` and `L15->L24` actually produced **stronger literary character voice** (e.g., caustic art-studio sarcasm *“含金量嘛，得看它能不能把画室的墙撑起来……至少能压住那些没交过素描的人”* and quiet resolute boundary severance *“上次的事我还没忘，你侄子的事我帮不上……我可不愿再被他们利用”*), where apparent keyword-alignment drops were partly caused by `Gearbox + 萧红` paraphrasing literal markers (`"造谣" -> "上次的事"`).

---

## 4. Engineering Gotchas Recorded for Future Sweeps

1. **Woodbury Fisher Scale Preservation (`_concat_rms_scaled_centered_matrix`)**: Raw centered residual RMS grows `5x` across `Qwen3-8B` depth (`24.3` at `L12` -> `28.3` at `L15` -> `42.3` at `L20` -> `125.0` at `L27`). NEVER divide centered vectors by `rms_l` before passing into `fit_woodbury_fisher_direction(..., reg_lambda=0.18)` — doing so shrinks `Z^T Z` by `642x–15,635x`, destroys Fisher covariance whitening, inflates `max_off_cosine` (`0.05 -> 0.63`), and drives OOD recall to `0.00`. Always preserve natural raw RMS for single-layer probes and equalize multi-layer fusions to shared `mean_rms / sqrt(K)`.
2. **In-Process HuggingFace Xet CDN Fallback**: On `huggingface_hub 2.4.0`, `is_xet_available()` caches `huggingface_hub.constants.HF_HUB_DISABLE_XET` at import time. Setting BOTH `os.environ["HF_HUB_DISABLE_XET"] = "1"` and `huggingface_hub.constants.HF_HUB_DISABLE_XET = True` enables immediate in-process HTTPS fallback on Xet CAS errors; combine with per-layer mined slice `.npz` caching and graceful optional-layer skip (in this run, `L14..L18` loaded cleanly while `L19` skipped gracefully after HF HTTP 502).
3. **High-Coverage Partition Follow-up Opportunity**: Exp 2/3 held the Stage-A partition fixed to the 4-cluster `#029` anchor for clean apples-to-apples comparison; combining the newly discovered **`L22 -> L22` single-hook `residual_low_rank`** with **`L20/L22` high-coverage 100%-pure clustering (`0.90–1.00` OOD probe recall)** is the highest-leverage next tuning step when revisiting `#029/#030`.
