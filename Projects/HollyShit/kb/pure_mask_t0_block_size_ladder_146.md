---
title: Pure t=0 Masked Simplex Block-Size Ladder (4->2->1) Findings & Audit Errata
  (#146)
description: '[Corrected with Audit Errata] 0-CU MPS #146 confirms relative monotonicity
  b=1 > b=2 > b=4 under zero-leak pure t=0 masked decoding (zero #120/#142 leak, 2.1%
  VCR), while flagging 3 pre-Colab risks to isolate in #147: (1) Arm1-noise vs Left-Brain
  capacity conflation in Val_CE_t0=4.295, (2) Train-table bigram inflation + low-temp
  phrase loops, (3) #092 collapse risk & L>24 latency crossover on scaling.'
date: '2027-01-01'
domain: architecture
---

# Pure `t = 0` Masked Simplex Block-Size Ladder LoRA Probe (#146) [含审计勘误]

## 1. Experimental Setup & Zero-Leak Guarantee
- **Objective**: Isolate symmetry-breaking granularity (`block_size = 4 -> 2 -> 1` characters per wave) on top of frozen `#098` (`SimplexFlowBrocaV43`, `64,536,643` params, `base_weights_max_abs_diff = 0.00e+00`) under a **pure `t = 0` masked simplex regime** (zero `t_row * gamma` ground-truth leak: `z_t = 0.0`, `t_slot = 0.0` on all unlocked slots, verified by forward pre-hook unit test).
- **Adapter & Training**: Identical `LoRA(r=16, alpha=16.0, 2,211,872 params)` per arm (`T0_PureMask_B4`, `T1_PureMask_B2`, `T2_PureMask_B1`), `1,600` steps/arm (`bs=64`, `lr=3e-4`, `prefix_dropout_prob=0.25`, `sample_temp=0.55`, `top_k=12`), `0.00 CU` on Apple Silicon MPS (`3079.5s` total).
- **Dataset**: Disjoint real `#135` Arm 1 Chinese micro-beats (`Train=17,642` beats / `3,600` turns, `Val=1,934` beats / `400` turns, `74,644` Train CJK bigrams). Note: training pairs map **Arm 1 predicted `z` (`cos_to_GT = 0.51`) -> GT target text**.

## 2. Empirical Scorecard (Monotonic `4 -> 2 -> 1` Law)

| Arm | `Val_CE_t0` | `ZH_BgHit (TrainTable, Beat/CL)` | `CondSwap (Win / Margin)` | `ZH Val CL RT` | `CL SemR@1 (16p)` | `NonStut` | `DistBigram` | `CL_Trap` | `Fwd/Beat` | `WallTime (Beat/CL)` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `GT_Natural_ZH` | - | `79.5% / 79.0%` | - | - | - | - | - | - | - | - |
| `S0_Frozen098` | `7.808` (out-of-regime) | `69.5% / 69.8%` | `100.0% / 0.367` | `0.751` | `81.2%` | `99.7%` | `0.876` | `71.8%` | `24.00` | `149.6s / 134.4s` |
| `T0_PureMask_B4` | `5.246` | `60.1% / 60.3%` | `100.0% / 0.324` | `0.718` | `68.8%` | `93.0%` | `0.887` | `77.4%` | `2.80` | `44.4s / 43.2s` |
| `T1_PureMask_B2` | `4.888` | `63.5% / 64.8%` | `99.2% / 0.323` | `0.717` | `87.5%` | `97.4%` | `0.877` | `75.6%` | `4.99` | `45.8s / 47.5s` |
| **`T2_PureMask_B1`** | **`4.295`** | **`80.0% / 80.9%`** | **`98.4% / 0.323`** | `0.717` | `87.5%` | `99.9%` | `0.852` | `70.4%` | `9.44` | `122.4s / 68.0s` |

## 3. Verified Core Finding & Critical Audit Errata (Must Check Before Colab!)
1. **Verified Finding (Relative Monotonicity Stands)**:
   - Under zero-leak pure `t=0` masked commitment, **`b=1` (`T2`) strictly dominates `b=2` (`T1`) and `b=4` (`T0`)** by `+16.1pp / +20.6pp` on `ZH_BgHit` across both 256 single-beat and 140+ closed-loop beats, with zero base weight mutation (`0.0`), zero `#142` training leak (`z_t == 0.0`), zero verbatim memorization (`TrainBank_VCR = 2.1%`), and real `length_predictor` (no GT length leak).
2. **Audit Erratum 1 — `Val_CE_t0 = 4.295` Conflates Right-Brain Noise and Left-Brain Capacity**:
   - Because `T2` was trained on `Arm1_pred_z (cos_to_GT = 0.51) -> GT text`, `Val_CE_t0 = 4.295` mixes irreducible Right-Brain noise with Left-Brain capacity/data limits. We CANNOT attribute it primarily to Left-Brain size until an **Oracle GT `z_god` control arm** separates the two (deferred to `#147`). Also watch for distribution mismatch if Left Brain learns to "denoise Arm 1" and then pairs with an upgraded B1 Right Brain.
3. **Audit Erratum 2 — `80.9%` "Matching GT" Is Inflated (Withdraw Absolute Parity Claim)**:
   - `ZH_Bigram_HitRate` used a **Train-set bigram table** (favoring Train-fitted `T0/T1/T2` over unfitted `S0`); `T2` had lowest diversity (`DistBigram = 0.852`), exhibited phrase-level looping (`NonStut` only catches adjacent 1-char repeats), and decoded with low temperature (`temp=0.55, top_k=12`) vs `S0`'s ODE best-of-K. Only the **relative `b=1 > b=2 > b=4`** advantage stands until re-audited with an external disjoint bigram table, phrase-repeat metric, and matched temperature sweep (`#147`).
4. **Audit Erratum 3 — `CondSwap = 98.4%` Does NOT Guarantee Immunity to `#092` Collapse Upon Scaling**:
   - `CondSwap` margin is healthy (`0.323` vs `S0 0.367`), but tested only on **short beats (`<=20` chars)** with a **weak `2.2M` LoRA**. Stronger LM capacity + longer prefixes historically amplify `#092` posterior collapse; scaling gates MUST track **per-position `z`-dependency (`ΔCE(pos)` and positional `CondSwap` margin)** and stress-test `L <= 40` (`#147`).
5. **Audit Erratum 4 — Speedup & Minor Metrics**:
   - Wall-clock speedup of `T2` vs `S0` is **`1.2×` single-beat** (`149.6s -> 122.4s`) and **`2.0×` closed-loop** (`134.4s -> 68.0s`), NOT `2.5×` (which was forward-pass count only). Because `T2` scales linearly with beat length `L`, it becomes **slower than `#098` (`24` fwd/beat) once `L > 24` chars**.
   - `S0`'s `Val_CE_t0 = 7.808` is out-of-regime (not comparable to `T0/T1/T2`), and `CL SemR@1 +6.3pp` (`81.2% -> 87.5%`) is only `1/16` prompt difference (noise).
