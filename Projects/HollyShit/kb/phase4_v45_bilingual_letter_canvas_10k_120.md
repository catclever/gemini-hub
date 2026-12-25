---
title: 'Phase 4 v4.5 双语 40 槽字母画布 10k 实测结论与两大瓶颈定位 (#119 / #120)'
description: 'Phase 4 v4.5 (#119/#120) 10k L4 results (13.26 CU, stopped 0.00/hr):
  clean_k128/k64 & Gate 3 anti-collapse PASS (SwapWin 98.4%, CondSwap 100%, ZM_R@1
  2.3%) and short EN beats (''1. Set clear goals:'', ''8, 12, 16, 24, 32.'') hit 100%,
  but revealed two hard walls: (1) unconditioned single-weight regime collision (k1024_zh
  CharAcc 46.6% / LenMAE 1.24 vs #098 73.2% / 0.49 -> needs rho_cond micro-conditioning
  + #098 warm-start); (2) 36-slot raw ASCII letter NAT phase collision (en_k1024 RT=0.9604,
  LenMAE=1.01 yet EnValid%=61.6%, ''apple banana orange.''->''appane ban tenaorange.''
  -> motivates P1.5 on-demand P1-derived mountable word cartridges).'
date: '2026-12-25'
---

# Phase 4 v4.5 10k Empirical Results & Two Architectural Bottlenecks (`#119` / `#120`)

## 1. Run Provenance & Delivery
- **Tasks**: `#119` (`bilingual_chunker_and_whole_word_simplex_sampler_119`) & `#120` (`train_phase4_v45_bilingual_coarse_left_brain_colab_120`), commit `c6b21d6d20977ad8d79b2f168f75783f9a9bb7ec`.
- **Colab Execution**: NVIDIA L4 (`gpu-l4-s-ut-asso1b0-1mdv1nocgf4qs`, `BS=32x8`, `eff_bs=256`, `10,000` steps, `lr=6e-5 -> 1e-5`), warm-started from `#118` `phase4_v44_coarse_left_brain.safetensors`, `50%` clean (`35%` exact `k=1024` + `2.5x` `len_loss_weights`) / `25%` calibrated degraded / `25%` real Chinese GTA (`p4_v44_gta_cache`), `en_online_ratio=0.45`, `max_canvas_len=40`, `whole_word_lock=True`, `en_lexicon_penalty_weight=0.15`, `boost_alnum_ptr=True`.
- **Cost & Artifacts**: **`13.26 CU`** (`3353.04 -> 3339.78 CU`, auto-stopped cleanly at `0.00/hr`, `Active assignments: 0`). Weights & 5-Gate reports archived on Drive (`gdrive_catclever:hollyshit/checkpoints/p4_v45_bilingual_coarse_left_brain/`) and locally (`checkpoints/p4_v45_bilingual_coarse_left_brain/`).

## 2. 5-Milestone Trajectory (`Step 0 -> 2500 -> 5000 -> 7500 -> 10000`)

| Metric | Step 0 (`v4.4`) | Step 2500 | Step 5000 | Step 7500 | **Step 10000 (Val-600)** |
|---|---:|---:|---:|---:|---:|
| **`k1024_bilingual_all` RT / SemR@1** | `0.9481 / 0.9900` | `0.9622 / —` | `0.9664 / 1.0000` | `0.9664 / 1.0000` | **`0.9685 / 0.9967`** |
| **`k1024_zh_sub` CharAcc / EntRec / LenMAE** | `0.4460 / 0.6084 / 1.715` | `—` | `0.4433 / 0.5804 / 1.304` | `0.4560 / 0.5664 / 1.411` | **`0.4660 / 0.6197 / 1.238`** |
| **`k1024_en_sub` CharAcc / BigramF1 / LenMAE** | `0.2315 / 0.4823 / 14.83` | `—` | `0.4105 / 0.6601 / 1.262` | `0.4318 / 0.6738 / 1.214` | **`0.4406 / 0.6838 / 1.223`** |
| **`clean_k128` RT / SemR@1 / BigramF1** | `0.8649 / 0.9297 / 0.4766` | `—` | `0.8768 / 0.9766 / 0.4733` | `0.8756 / 0.9531 / 0.4831` | **`0.8800 / 0.9688 / 0.4930`** (PASS) |
| **`clean_k64` RT / SemR@1 / BigramF1** | `0.7998 / 0.9141 / 0.3607` | `—` | `0.8080 / 0.8906 / 0.3862` | `0.8031 / 0.8906 / 0.3769` | **`0.8122 / 0.9062 / 0.3873`** (PASS) |
| **`v6_tf_fused_k128` RT / SemR@1 / BigramF1** | `0.7032 / 0.6016 / 0.2348` | `0.6931 / 0.5625 / —` | `0.7046 / 0.5781 / 0.2462` | `0.6990 / 0.5469 / 0.2526` | **`0.6922 / 0.5234 / 0.2418`** |
| **Gate 3 `SwapWin% / CondSwap% / ZM_R@1`** | `93.8% / 100% / 0.0391` | `90.6% / —` | `96.9% / 100% / 0.0312` | `98.4% / 100% / 0.0156` | **`98.4% / 100% / 0.0234`** (PASS) |
| **`en_clean_k1024` RT / LenMAE / EnValid%** | `0.8795 / 12.81 / 56.25%` | `— / — / 55.7%` | `0.9588 / 1.094 / 60.65%` | `0.9607 / 1.039 / 58.26%` | **`0.9604 / 1.008 / 61.60%`** |
| **`en_clean_k128` RT / LenMAE / EnValid%** | `0.8810 / 12.31 / 51.95%` | `0.9187 / — / 58.2%` | `0.9262 / 4.477 / 60.83%` | `0.9334 / 4.234 / 56.42%` | **`0.9279 / 4.141 / 59.48%`** |

## 3. Root-Cause Architectural Findings & Next Direction (`P1.5` Mountable Lexicon + `v4.6`)
1. **Wall 1 — Unconditioned Single-Weight Regime Collision (`k=1024` vs Coarse `k=64/128/GTA`)**:
   - Without an explicit fidelity scalar `rho_cond in [0, 1]`, exact `k=1024` (`cos=1.0`) and coarse/GTA (`cos~0.63`) vectors are indistinguishable on the `RMS~1.0` whitened sphere (`#116`). The single unconditioned network converges to a posterior compromise (`LenMAE ~1.24-1.44` across `k=1024/128/64`, `CharAcc=46.6%` vs `#098`'s `73.2% / 0.49`).
   - **Solution**: Add zero-initialized fidelity micro-conditioning `rho_cond` to both `SimplexFlowBroca` and `AnchorV4ChunkLengthPredictor`, and warm-start directly from sharp `#098` weights.
2. **Wall 2 — 36-Slot Raw ASCII Letter NAT Phase Collision (`EnValid%` plateau at `61.6%` despite `RT=0.9604, SemR@1=100%, LenMAE=1.01`)**:
   - Short 3-word English beats decoded verbatim at Step 10k (`'8, 12, 16, 24, 32.'`, `'1. Define your goals:'`, `'1. Set clear goals:'`), while 5-6 word beats collided letter-by-letter across 36 parallel ASCII slots (`'apple banana orange.' -> 'appane ban tenaorange.'`, `'To build an effective team dynamic,' -> 'To bat and five duciptition iynaum,'`), rewarded at `RT=0.96` by P1's char n-gram bag (`#077`).
   - **Solution (`P1.5` On-Demand Mountable Lexicon Cartridges + `v4.6`)**: Keep frozen `P1 v3` untouched (`#086`) and intra-beat non-AR (`#097`), keep `IDs 0..7999` char bedrock always mounted, and project on-demand P1-encoded word cartridges `phi_P1(w) = [z_god(w), s_pool(w), psi_spell(h_sub(w))]` onto dynamic whole-word simplex vertices (`<=12-16` morpheme/word slots for both ZH and EN) with dynamic sub-cartridge + 15% unmount dropout and `gamma(V_active) = gamma_0 + tau * ln(V_active / 8000)` SNR invariance.
