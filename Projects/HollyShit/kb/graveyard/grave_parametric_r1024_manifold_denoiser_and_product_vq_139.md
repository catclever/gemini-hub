---
title: '反模式与止损结论：无词表纯连续 R^1024 参数化流形去噪器 (GeodesicCFM / 乘积子空间 VQ) 无法消除 #098 NAT 相位撞车
  (#139)'
description: '0-CU MPS Step 1A gate (#139, 543.4s) falsifies blind R^1024->R^1024
  parametric Callosum manifold denoisers ahead of #098 NAT Left Brain (0/2 ready for
  Colab Step 1B): R1 GeodesicCFM degraded ZH CL RT (0.759->0.741, keyword soup) and
  R2 ProductSubspace (16x64D x 256) collapsed (CL RT 0.517, wht 0.177). Proves P1
  v3 1024-D is holistically coupled across dimensions (non-factorizable into linear
  blocks) and a blind continuous MLP without discrete vocabulary cannot synthesize
  a single-phrasing 896-D character fingerprint to prevent #098 parallel NAT multimodality
  collision. Also documents bidirectional PyTorch MPS<->CPU float64 decoupled cast
  rule.'
date: '2026-12-31'
domain: architecture/phase5-corpus-callosum
---

## Context & 0-CU Gate Purpose (`#139`, Apple Silicon MPS, `543.4s` / `9m06s`, `0.00 CU`)

Route 1 Step 1A gate ([callosum_manifold_refiner_v1.py](file:///Users/kael/workbench/HollyShit/model/callosum_manifold_refiner_v1.py), [callosum_parametric_denoiser_probe.py](file:///Users/kael/workbench/HollyShit/experiments/phase5_v6_reasoning/callosum_parametric_denoiser_probe.py), [test_callosum_parametric_denoiser.py](file:///Users/kael/workbench/HollyShit/tests/test_callosum_parametric_denoiser.py) `7/7 PASS` in `2.509s`, report [parametric_denoiser_report.md](file:///Users/kael/workbench/HollyShit/experiments/phase5_v6_reasoning/results/callosum_parametric_denoiser_139/parametric_denoiser_report.md)) testing whether `#136`'s 59,659-sentence 1-NN table lookup (`CL RT = 0.923`) can be replaced by a **blind continuous `R^{1024} -> R^{1024}` parametric manifold denoiser** (`ZERO` sentence bank at inference) ahead of `#098` NAT Left Brain (`coarse_proj_k=None`, pure Chinese `1024-D`, `2,000` steps, `bs=256`, `lr=1e-3` on `59,659` Train micro / `8,952` Train macro vectors).

## Empirical Scorecard (Pure Chinese Full-1024 Closed Loop & Val Micro)

| Arm | Val Micro `wht_gt` | Val `nn_cos_1024` | ZH Val `CL RT` | ZH `CL SemR@1` | `Spoken VCR (>0.98)` | `Gate 1 (RT>=0.86)` | `Step 1B Ready` |
|---|---:|---:|---:|---:|---:|:---:|:---:|
| `C1a_gt_full1024 (#136 ref)` | `1.000` | `0.694` | **`0.935–0.956`** | `100.0%` | - | Ref | - |
| `C2a_HardTrain1NN (#136 59k-table)` | `0.478` | `1.000` | **`0.918–0.923`** | `37.5%` | `100.0%` | Table Lookup | - |
| `R0_NoRefiner_ZH1024` | **`0.621`** | **`0.688`** | **`0.759`** | **`87.5%`** | `0.0%` | Baseline | - |
| `R1_GeodesicCFM` | `0.595` | `0.664` | **`0.741 (-0.018)`** | `81.2%` | `0.0%` | **FAIL** | **NO** |
| `R2_ProductSubspace (16x64D x 256)` | `0.177` | `0.324` | **`0.517 (-0.242)`** | `6.2%` | `0.0%` | **FAIL** | **NO** |

## Root-Cause Post-Mortem (Two Falsified Hypotheses & One Unified Law)

1. **FALSIFIED — Orthogonal Product-Subspace Vector Quantization (`R2`, `16 x 64-D x 256`) Destroys Single-Sentence Character Coherence (`RT = 0.517`)**:
   - Even with `95%` normalized code entropy (`CodePPL = 190/256`), single-stage 256-code quantization in `64-D` suffers severe spherical covering distortion (`nn_cos = 0.324`), AND `P1 v3` `1024-D` sentence vectors are **holistically coupled across all 1024 dimensions** rather than factorizable into 16 independent linear blocks. Combining block prototypes from different training sentences produces half-character collisions (`"请ny节正的:#.LaSe公的时落:def"`).
2. **FALSIFIED — Blind Continuous `R^{1024} -> R^{1024}` Geodesic CFM Denoiser (`R1`) Without Discrete Vocabulary Cannot Synthesize Valid `P1 v3` Sentence Vectors (`RT = 0.741`)**:
   - Conditioning `R1` on full `u_noisy` created a noisy identity-copy path, and more fundamentally, the valid sentence manifold $\mathcal{M}_{\text{sent}} = \text{P1\_v3}(\mathcal{L}_{\text{ZH}}) \subset S^{1023}$ is the image of **discrete grammatical Chinese token sequences**. A blind `8M` MLP in continuous `R^{1024}` with zero access to discrete tokens/embeddings cannot invent a self-consistent `896-D` exact character-bag fingerprint for ONE specific phrasing, so its output stays in the multi-phrasing off-manifold zone (`RT = 0.741`, identical keyword soup).
3. **Unified NAT Multimodality Law (`#074` + `#098` + `#118` + `#136` + `#139`)**:
   - `#098` (`SimplexFlowBrocaV43`) predicts all 12 character slots **simultaneously in parallel (NAT)**. Whenever a conditioning vector $\tilde{u}$ is compatible with multiple surface phrasings (coarse intent), parallel slots independently pick characters from different phrasings $\to$ **keyword soup (NAT multimodality collision)**, even after `20.24 CU` of coarse Left-Brain training (`#118` `v4.4` `GTA RT = 0.687`).
   - `#098` ONLY speaks fluent Chinese (`RT >= 0.92`) when fed the exact `1024-D` `P1 v3` fingerprint of **one single committed phrasing** (`C1a` GT or `C2a` 1-NN). Because a blind `R^{1024}` MLP (`R1/R2`) cannot commit to one discrete phrasing without knowing discrete tokens, **phrasing symmetry-breaking MUST occur where discrete tokens or iterative slot-level commitment exist (inside the Left Brain / discrete bridge, e.g., mask-predict / iterative token lock / lightweight AR or block-AR drafter, OR retrieval-assisted phrasing bank)** — NEVER via a blind `R^{1024} -> R^{1024}` continuous vector denoiser.

## Additional Engineering Pitfall Recorded (PyTorch MPS `float64`)
- On PyTorch MPS, single-call `.to(device="cpu", dtype=torch.float64)` on an MPS tensor AND `.to(device=mps_device, dtype=torch.float32)` on a CPU `float64` tensor both throw `TypeError: Cannot convert a float64 Tensor to MPS`. Always decouple device transfer and dtype cast onto CPU (`.detach().cpu().to(dtype=torch.float64)` and `.to(dtype=torch.float32).to(device=mps_device)`).
