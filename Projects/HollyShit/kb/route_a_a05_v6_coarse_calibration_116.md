---
title: 'Route A Step A0.5: Real Trained v6 Right-Brain Coarse Calibration (#116)'
description: '#116 Route A Step A0.5 local MPS probe (4m16s, 0 CU) on real v6 step-7000
  checkpoint (whitener diff 0.0 vs #098, 240 clean zero-chained Val turns = 97 native
  multi-sent + 143 single-sent): (1) GT-macro TF v6_tf_fused reaches fullWht=0.650,
  Cos@64=0.728 (med 0.755), Cos@128=0.697 (med 0.720, p10=0.441), beating mu-only
  by +0.091; predicted-macro drops to Cos@128=0.383 (Macro wht_cos=0.488). (2) Real
  error geometry is NOT origin norm shrinkage (NormR=1.07-1.18) — it is prompt-mean
  angular pull (PMeanCos@128 0.312->0.406 TF / 0.495 PredMacro) + tangential noise.
  (3) Frozen #098 decode: v6_tf_fused_k128 beats full1024 (ValSemR@1 56.3% vs 54.7%,
  SwapWin 96.9%, CondSwapWin 100%) while zero_mean_baseline collapses to 0.78% R@1;
  showcase confirms k=128 cleans free-gen beats while high-pi entity copies need k=1024
  -> nested k in {64,128,256,1024}. (4) A1 GTA pairing must use TF v6_tf_fused filtered
  by Cos@128>=0.45 (never low-cos pred_macro) from existing Drive step-12500 without
  resuming old v6 first.'
date: '2026-12-23'
---

# Route A Step A0.5: Real Trained v6 Right-Brain Coarse Calibration (#116)

- **Task**: `#116` (`probe_route_a_a05_v6_real_coarse_calibration_116`), local Apple Silicon MPS (`255.0s` / `4m16s`), zero Colab CU, loaded real v6 step-7000 checkpoint (`resume_phase5_v6_reasoning.pt`, `d_model=512`, `whitener` diff vs `#098` = `0.00e+00`) + frozen `P1 v3` + frozen `#098`.
- **Code**: `experiments/phase5_v6_reasoning/route_a_probe/{v6_calibration_helpers,v6_calibration_runner}.py`, `tests/test_route_a_a05_v6_calibration.py` (`4/4 PASS` in `35.1s`).
- **Report**: `experiments/phase5_v6_reasoning/results/route_a_a05_v6_calibration_116/route_a_a05_v6_calibration_report.{md,json}`.
- **Clean Unseen Val Split** (`240` real Val turns from `corpus_planb_50k.jsonl`, ZERO chained docs: `97` native multi-sentence + `143` single-sentence, `814` total beats; `440` native multi-sentence beats). Native Val GT `CrossSentMacroCos` (`101` pairs): `raw=0.5010 (med 0.4887)`, `wht=0.3223 (med 0.2886)`.

## Part A0.5-1 — Real v6 Step-7000 Subspace Error Geometry (814 Clean Val Beats)
| Variant | FullWht (m/med) | Cos@32 (med) | Cos@64 (m/med/p10~p90) | Cos@128 (m/med/p10~p90) | NormR@64/128 | PMeanPred/GT@128 | NN@64/128 |
|---|---:|---:|---:|---:|---:|---:|---:|
| v6_tf_mu (GT macro) | 0.554/0.561 | 0.704 | 0.655/0.666 | 0.617/0.627 | 1.099/1.036 | 0.263/0.312 | 0.630/0.557 |
| v6_tf_flow (GT macro) | 0.645/0.662 | 0.791 | 0.726/0.753 | 0.695/0.715 | 1.132/1.072 | 0.379/0.312 | 0.718/0.657 |
| **v6_tf_fused (GT macro + ptr)** | **0.650/0.666** | **0.796** | **0.728/0.755** (`0.49~0.93`) | **0.697/0.720** (`0.44~0.91`) | **1.124/1.068** | **0.406/0.312** | **0.719/0.658** |
| **v6_pred_macro_fused (v6 macro)** | **0.374/0.364** | 0.494 | 0.424/0.433 (`0.06~0.78`) | **0.383/0.378** (`0.05~0.73`) | **1.180/1.079** | **0.495/0.312** | **0.757/0.702** |

Predicted Macro vs GT `wht_cos`: mean `0.4882` (med `0.5130`, p10 `0.1918`, p90 `0.7382`). Pointer `pi`: TF micro mean `0.1172` (`>=0.5`: `5.9%`), PredMacro micro `0.1588`, Macro `0.0824`.

## Part A0.5-2 — Frozen #098 Decode, Degraded Swap & Mean Ablation (`128` Val Beats / `64` Swap)
| Condition | WhtGT | RT_cos | ValSemR@1 | BigramF1 | NonStut | SwapDelta | SwapWin% | CondSwapWin% |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| gt_k128 | 0.8731 | 0.8713 | 98.4% | 0.4185 | 99.80% | +0.5435 | 100.0% | 100.0% |
| v6_tf_fused_full1024 | 0.6677 | 0.6750 | 54.7% | 0.1972 | 99.77% | +0.3290 | 96.9% | 100.0% |
| **v6_tf_fused_k128** | 0.6439 | **0.6762** | **56.3%** | 0.1910 | **99.91%** | **+0.3598** | **96.9%** | **100.0%** |
| v6_tf_fused_k64 | 0.5888 | 0.6281 | 47.7% | 0.1277 | 100.0% | +0.3042 | 96.9% | 100.0% |
| v6_pred_macro_fused_k128 | 0.3271 | 0.4474 | 12.5% | 0.0489 | 99.84% | +0.1554 | 85.9% | 100.0% |
| **zero_mean_baseline** | 0.2203 | 0.3152 | **0.78%** | **0.0016** | 100.0% | -0.0216 | **43.8%** | **0.0%** |

## Key Engineering Conclusions for A1 (`phase4_v44`) & A2
1. **Calibrated Real Error Geometry (NOT origin norm shrinkage!)**: Because v6 outputs unit-normalized vectors scaled to `phys_radius`, `NormR@64/128 = 1.07–1.18` (never shrinks toward 0). Real v6 error is **angular pull toward the turn's prompt-mean vector** (`PMeanCos@128`: `0.312 -> 0.406` TF / `0.495` PredMacro, i.e. `+0.09~+0.18`) plus spherical tangential noise across `Cos@128 ∈ [0.40, 0.85]`.
2. **Projecting v6 to `k=128` helps free generation (`ValSemR@1 54.7%->56.3%`, `SwapDelta +0.329->+0.360`), while high-`pi` pointer copy needs `k=1024`**: In A0.5-3 showcase, `proj_k128` beat `full1024` on free-gen Chinese (`zh_ai_data_analysis` `RT=0.863 vs 0.849`), whereas verbatim entity copy (`zh_luxury_car_rewrite`, `zh_aapl_stock`) lost surface spelling beyond 128-D (`RT 0.901->0.764`). Solution: A1 trains nested `k ∈ {64, 128, 256, 1024}` so closed-loop routes free-gen beats to `k=128` and high-`pi` clean prompt-pointer copies to `k=1024`.
3. **GTA Pairing Anti-Collapse Guard (`Cos@128 >= 0.45`)**: Real v6 (`step-12500` on Drive) can directly generate GTA pairs for A1 WITHOUT retraining v6 first, **strictly using Teacher-Forced `v6_tf_fused` filtered to `Cos@128 >= 0.45`** (>90% of TF beats pass). NEVER pair low-cosine `v6_pred_macro` beats (`<0.45`, which represent alternative valid answers like "减轻心理压力" vs "寻求专业帮助") with GT text — that would teach `#092` posterior collapse.
4. **Pause v6 Colab Training Until A1 + Soft GS (A2)**: Do not resume old v6 from step 12,500; run A1 first using step-12500 GTA cache, then test closed-loop before building A2 (Soft GS calibrated to native `wht_cos=0.3223`).
