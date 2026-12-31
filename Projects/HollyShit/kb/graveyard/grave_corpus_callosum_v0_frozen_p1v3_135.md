---
title: 反模式与止损结论：冻结 v6.3 + 旧 P1 v3 z_god 上外挂胼胝体创新量流头证伪与 K=4 独立锚点复用结论 (#135)
description: 'Falsification of Corpus Callosum v0 innovation-flow head over frozen
  Phase 5 v6.3 + old P1 v3 z_god (#135, 0-CU MPS): Arm 2 (alpha*u_prev soft carry-over
  + Delta_t innovation) acted as a copy magnet (micro trap 8.8%->59.3%, wht 0.668->0.466,
  CL_Trap 82.3%); Arm 1 (u_prev-free full target) still suffered CL_Trap 77.7% and
  keyword soup. CORRECTED 2026-12-31: keyword soup is NOT evidence that P1 v3 z_god
  is undecodable (#098 decodes GT z_god at RT 0.979 / Sem R@1 98.7%); it comes from
  predicted vectors landing off the real-sentence manifold (top1_wht 0.47-0.67, #099
  manifold-NN 0.778), where bag-of-chars interpolation decodes as a blend of plausible
  next sentences. Gate 3 (K=4 independent EMA-WTA anchors + contrastive scorer: pair_cos
  0.820->0.233, OracleAcc 45.2%->71.3%) is a reusable component.'
date: '2026-12-31'
domain: architecture/phase5-corpus-callosum
---

## Context & Experiment Design (`#135`, 0-CU Apple Silicon MPS, `1815.3s`)

Controlled 3-arm falsification probe (`experiments/phase5_v6_reasoning/corpus_callosum_v0_probe.py`, `model/corpus_callosum_v1.py`, `tests/test_corpus_callosum_v0.py` `5/5 PASS` in `1.745s`) testing whether relocating flow matching out of frozen `Phase 5 v6.3 10k` `GatedDeltaNet` into a standalone Corpus Callosum readout layer (`CorpusCallosumReadoutV1`) and targeting the innovation `Delta_t = u_gt - b_t` cures `CopyPrevTrap` and closed-loop keyword soup **without replacing old `P1 v3` `z_god` or unfreezing the Right Brain**.

- **Cached States**: `3,600` Train turns (`micro=59,659`, `macro=8,952`) / `400` Val turns (`micro=2,674`, `macro=1,011`) extracted from frozen `P1 v3` + frozen `v6.3 10k` (`reasoning_cot_v6_sample_4k.jsonl`, `seed=42`, `1,500` steps, `bs=256`, `lr=8e-4`). Cache: `scratch/s0_data/callosum_v0_states_cache.pt`; checkpoints: gitignored `checkpoints/corpus_callosum_v0_135/`.
- **Arm 0 (`legacy_v63_no_ptr`, `13.92M`)**: Original in-brain `ModeQuerySubspaceGeodesicHeadV5` (`disable_pointer=True`).
- **Arm 1 (`callosum_full_u_indep4`, `12.22M`)**: Relocated Callosum head, `u_prev` physically stripped from prior & `vel_net`, `K=4` independent EMA-WTA mode anchors (zero shared `mu_u`), full next-beat target `u_gt`.
- **Arm 2 (`callosum_delta_v0`, `12.55M`)**: Same as Arm 1 + bounded soft carry-over background `b_t = alpha_t * u_prev + beta_t * C_ctx(s_t)` (`alpha_max=beta_max=0.65`) + polar innovation target `Delta_t = u_gt - sg(b_t)` + skip synthesis `Normalize(b_t + rho_k * Delta_hat_k)` + scheduled `u_prev` sphere jitter.

## Empirical Scorecard (`callosum_v0_report.{md,json}`)

| Arm | Micro `wht` | Micro `Trap` | `pair_cos(K=4)` | `par_E` (`gt=0.149`) | `orth_top1` | `OracleAcc` | Macro `wht` / `Trap` | `CL RT` | `CL SemR@1` | `CL_Trap` | Gates |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|
| Arm 0 `legacy_v63_no_ptr` | **`0.668`** | **`8.8%`** | `0.820` | `0.223 (1.50x)` | **`0.617`** | `45.2%` | `0.538 / 41.6%` | **`0.812`** | **`62.5%`** | **`64.5%`** | Baseline |
| Arm 1 `callosum_full_u_indep4` | `0.621` | `26.9%` | **`0.233`** | `0.277 (1.86x)` | `0.563` | **`71.3%`** | `0.432 / 39.4%` | `0.779` | `56.2%` | `77.7%` | **1/4 (Gate 3 PASS)** |
| Arm 2 `callosum_delta_v0` | `0.466` | `59.3%` | **`0.267`** | `0.265 (1.78x)` | `0.384` | `62.6%` | `0.400 / 66.3%` | `0.758` | `31.2%` | `82.3%` | **1/4 (Gate 3 PASS)** |

## Root-Cause Post-Mortem (Falsified vs Reusable)

1. **FALSIFIED — Adding `alpha_t * u_prev` Carry-Over Skip into a Flow Synthesis Head (`Arm 2`) Acts as a Direct Copy Magnet**:
   - `alpha` converged to `0.29–0.31` and `beta` saturated at `0.65`. Re-adding `b_t = alpha * u_prev + beta * C_ctx` onto an uncertain innovation vector `Delta_hat` pulled `u_hat` straight back toward `u_prev`, blowing up `CopyPrevTrap` from `8.8% -> 59.3%` (macro `41.6% -> 66.3%`, closed-loop `64.5% -> 82.3%`) while degrading `wht` (`0.668 -> 0.466`) and `orth_top1` (`0.617 -> 0.384`).
   - Inside old `P1 v3` bag-of-chars-dominated `z_god` geometry, `u_gt - b_t` is a noisy character-bag difference vector, NOT a clean semantic proposition increment.
2. **FALSIFIED — Swapping ONLY the Flow Head Over Frozen `v6.3` + Old `P1 v3` Cannot Cure Closed-Loop Trap or Keyword Soup (`Arm 1`)**:
   - Even with `u_prev` physically absent from `vel_net` and `K=4` branches fully separated (`pair_cos = 0.233`), `u_prev` remains embedded inside the frozen `v6.3` `GatedDeltaNet` hidden state `cond`, and closed-loop output is still keyword soup (`"The boiling of a point standard point and are atmospheric pressure and boiling."`) with `CL_Trap = 77.7%`.
   - Arm 0 scored `0.668 / 8.8%` on Teacher-Forced Val vs `0.403 / 30.2%` in `#131` S0 because cached teacher-forced states include `<think>` beats + ground-truth `u_macro` conditioning; closed-loop rollout (`CL_Trap=64.5%`) reveals the true unconditioned drift.
3. **REUSABLE WIN — `K=4` Independent EMA-WTA Mode Anchors + Contrastive Scorer (`Gate 3 PASS`)**:
   - Eliminating the shared regressed conditional mean `mu_u` and supervising `K=4` independent mode anchors via EMA-balanced WTA + within-sample `0.35` repulsion + `u_prev`-hard-negative contrastive scorer cured `#131` S0-3 mode collapse (`pair_cos: 0.820 -> 0.233` micro / `0.724 -> 0.177` macro, `BranchEnt = 1.38/1.386`, `OracleAcc: 45.2% -> 71.3%`). Carry this design forward together with an on-manifold readout (real-sentence snapping / flow-to-manifold) or an upgraded `z_god` (`Epic #129`).

## CORRECTION (2026-12-31) — Keyword Soup Is an Off-Manifold Prediction Problem, Not an Undecodable-z_god Problem

The original version of this record (and its index pitfall) claimed that old `P1 v3` `z_god` "decodes to keyword soup" and is itself THE bottleneck. That was an overclaim not supported by `#135`, which had no oracle-decode control:

- **Decoder side is fine on real vectors**: `#098` Left Brain decodes ground-truth `P1 v3` `z_god` at `RT 0.979`, `Sem R@1 98.7%`, `CharAcc 69.5%` (1-sample). `P1 v3` works as a decoding codebook.
- **Predictions land off the real-sentence manifold**: `#135` `top1_wht` only `0.47–0.67`; `#099` best manifold-NN cos `0.778`. In bag-of-chars geometry the region between plausible next sentences is not a third sentence but a blend of their words, so the Left Brain faithfully reads out the blend → keyword soup (the "predicting an average" failure).
- **Precise conclusion**: `P1 v3` is an adequate decoding codebook but a poor *prediction target* (its interior is semantically empty). Structured `z_god` (`#129`) would make interiors meaningful, but a cheaper path may exist.
- **Pending 0-CU diagnostic (not yet run)**: (C1) oracle ceiling — feed GT next-beat `z_god` into the same closed-loop harness; (C2) manifold snap — replace Arm 1 `K=4` branch predictions with nearest real training `z_god` (59k cached micro beats, non-learned kNN; watch for `#114`-style collapse onto a few hub sentences) before decoding; (C3) report prediction-to-nearest-real-sentence distance. Decision: C1 clean + C2 coherent → off-manifold problem, fix via snapping/flow-to-manifold; C1 clean + C2 coherent but off-topic → Right Brain state problem; C1 soup → representation bottleneck, go `#129` Stage 2B.
