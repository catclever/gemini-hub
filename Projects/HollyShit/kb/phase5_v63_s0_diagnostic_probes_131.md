---
title: Phase 5 v6.3 S0 0-CU 判决探针实证结论与 MPS 静默丢行修复 (#131，修正版)
description: '0-CU MPS S0 diagnostic probe (#131, corrected 2026-12-29) on Phase 5
  v6.3 step-10k + v4.6: (1) pointer snap=0.55 hurts Val wht (0.403->0.372) and adds
  +9.4pp CopyPrevTrap (30.2%->39.6%), yet no_ptr pure flow remains keyword soup; (2)
  averaging 8 real next beats reproduces 27.3% MeanTrap, 48.1% prompt overlap and
  similar soup (caveat: EN rare entities already garble at M=1); (3) K=4 branches
  collapse (pair_cos 0.814, tether 0.811) and CopyPrevTrap is amplified by the u_prev-conditioned
  geodesic flow unroll itself (anchor mu_u 9.1% -> mean branch 31.3% -> energy top1
  31.5%; macro 21.2% -> 47.0% -> 42.4%), NOT by the EnergyScorer (scorer ~random,
  OracleAcc 32.6%); (4) pred_par_E 2.4x-2.85x GT (0.324-0.385 vs 0.135), pure-flow
  orth_dir_cos 0.300 micro / 0.401 macro. Also fixed MPS safetensors load_file and
  MPS non_blocking+index_copy_ silent row-drop corruption.'
date: '2026-12-29'
---

## Overview
0-CU Apple Silicon MPS S0 suite (Task `#131`, `675.0s`, `seed=42`) on `#121` `Phase 5 v6.3` `step_010000` + `#128` `v4.6` (`zh_k128_mode=exact`, `eval_coarse_proj_k=128`) + frozen `#098` + frozen `P1 v3`. Reproduces Colab L4 `#121` metrics (`wht=0.372`, `trap=39.6%`, `CL RT=0.897`).
- Script: `experiments/phase5_v6_reasoning/s0_diagnostic_probe.py`; tests: `tests/test_s0_diagnostic_probe.py`
- Report: `experiments/phase5_v6_reasoning/results/s0_diagnostic_probe_131/s0_report.{md,json}`

## 1. S0-1 Pointer ablation (zero retraining)
| Arm | snap_thr | fused_wht | CopyPrevTrap | snap_rate | CL RT | CL SemR@1 | EntRec |
|---|---:|---:|---:|---:|---:|---:|---:|
| baseline_v63 | 0.55 | 0.372 | 39.6% | 35.4% | 0.897 | 68.8% | 46.2% |
| snap_080 | 0.80 | 0.383 | 37.2% | 24.4% | 0.895 | 75.0% | 44.9% |
| blend_only | 1.01 | 0.384 | 38.3% | 0.0% | 0.889 | 68.8% | 44.9% |
| no_ptr | - | 0.403 | 30.2% | 0.0% | 0.841 | 62.5% | 34.6% |
- Pointer snap adds +9.4pp trap and lowers wht, but disabling it only turns literal prompt copying into keyword soup; closed-loop RT/EntRec also drop. No arm is a clear win to ship.

## 2. S0-2 Conditional-mean decode
- Corpus-mined neighborhoods (n=16, real GT next beats), M=1->8: pre_norm 1.000->0.554, cos(mean,prompt) 0.320->0.382 vs cos(1gt,prompt) 0.320->0.213, MeanTrap 0%->27.3%, k1024 prompt overlap 30.0%->48.1%.
- Curated 4 domains: means decode into the same style of keyword soup as v6.3 (`Water is at pressure standard boiling standard is 10000.`, `Atl as rot He brokerthled.`).
- Caveat: single EN sentences with rare entity names already decode imperfectly at M=1 (`Atl as Service of the Healthy.`), so part of the EN soup is left-brain fidelity, not averaging.

## 3. S0-3 K=4 mode-query head audit (CORRECTED)
| Head | pair_cos | tether(mu) | anchor trap | mean-branch trap | energy-top1 trap | any-escape when anchor trapped | OracleAcc |
|---|---:|---:|---:|---:|---:|---:|---:|
| micro | 0.814 | 0.811 | 9.1% | 31.3% | 31.5% | 18.5% | 32.6% |
| macro | 0.785 | 0.845 | 21.2% | 47.0% | 42.4% | 0.0% | 43.5% |
- **Correction**: the first write-up blamed the EnergyScorer. Per-branch numbers show the trap is created by the u_prev-conditioned geodesic flow unroll itself (anchor 9.1% -> every branch ~31%); the scorer only picks ~randomly among already-trapped branches (micro 31.3%->31.5%, macro actually lowers 47.0%->42.4%).
- The flow does raise GT alignment (mu_wht 0.357 -> E_top1 0.399 -> oracle 0.465), so it learns real progression AND a prev-shortcut at the same time.

## 4. S0-4 Parallel vs orthogonal decomposition (S_known = span(u_ctx, u_prev))
- GT answer micro-beats: gt_par_E = 0.135 (86.5% orthogonal new info).
- pred_par_E: mu_u 0.224 (1.66x), energy_top1 0.324 (2.40x), fused 0.385 (2.85x). Pointer fusion lowers orth_dir_cos 0.300 -> 0.258.
- Pure flow orth_dir_cos = 0.300 (micro) / 0.401 (macro), oracle best-of-4 0.377 / 0.483: progression signal is real but weak.

## 5. Design rules carried forward
1. No low-threshold (0.55) bag-of-words cosine pointer hard snap.
2. Flow/velocity field must not use u_prev as a shortcut toward the previous beat (this, not the scorer, is the 3.5x trap amplifier).
3. Multi-mode heads need independent anchors / a commitment objective instead of a shared regressed mean mu_u.

## 6. Two PyTorch MPS production bugs fixed during S0
1. `safetensors.torch.load_file(path, device="mps:0")` is invalid in safetensors_rust -> load on CPU, cast bf16 -> target dtype on CPU, then `.to(device)` (`model/phase4_v46_cartridge_left_brain.py`).
2. CRITICAL: `cpu_idx.to("mps", non_blocking=True)` followed immediately by `.index_copy_` races on MPS and writes only row 0 (rest stay 0 or uninitialized `torch.empty` garbage). Fixed in `training/train_phase5_v6_reasoning_cuda.py` and `model/phase5_v6_reasoning_deltanet.py` via `non_blocking=(device.type == "cuda")`, `torch.zeros` + direct indexing `out_flat[idx] = src`; guarded by AST/scatter unit tests and runtime norm health checks. CUDA (all past Colab runs) was unaffected.
