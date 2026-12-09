---
title: Phase 4 v4.2 Pure-z_god Two-Arm 50k A/B Verification (#096)
description: 'Phase 4 v4.2 pure-z_god 50k A/B (#096): pure_zgod_12 beat pure_zgod_24
  (CharAcc 38.0%/47.3% Ora, Sem R@1 87.1%, NonStut 99.0%) and verified v4.2 stutter/len
  fixes, but both arms are NO-GO with Train[:200]=40.9-44.7% and severe character
  soup due to continuous 32-D Flow mode-averaging on 1-to-many pure z_god.'
date: '2026-12-09'
---

# Phase 4 v4.2 Pure-`z_god` Two-Arm 50k A/B Verification (`#096`)

## 1. Experiment Setup & Provenance
- **Task**: `#096` (`verify_phase4_v42_pure_zgod_ab_50k_096`), GitHub commit `6939942` (`origin/main`).
- **Interface Constraint**: **100% Pure `z_god`** (`uses_h_perp_slots=False`, `num_sem_slots=0`). Zero external `h_perp` / 992-D slots. Both `z_macro` and `z_chunk` are native 1024-D 6-teacher hyperspherical `z_god` vectors from frozen Phase 1 v3 (`charencoder_pt_v3_best`, `PR=60.68`).
- **Decoder-Internal Expansion**: `AnchorV4FlowDiT` internally expands `[z_macro, z_chunk]` into 4 ordered phrase guidance tokens (`z_internal_phrase_proj/order/summary`) strictly inside Left Brain.
- **v4.2 Fixes Verified**:
  1. Clean `z_chunk_clean_wht` fed to `AnchorV4ChunkLengthPredictor` even under `cavity_aug_prob=0.15` (cavity noise applied strictly to Flow DiT).
  2. `stutter_weight=15.0` (up from `0.50` in `#095`).
  3. 3,000-step atomic rolling Drive resume (`resume_*.pt`, `531.1 MB`) + 5-min lightweight PVE keepalive.
- **Arms Tested (10,000 steps, batch 64, 50k Omni train / 1,000 unseen val, NVIDIA L4)**:
  - **Arm A (`pure_zgod_24`)**: `chunk_max_len=24`, `MeanBeats=1.61` (`3520.4s`).
  - **Arm B (`pure_zgod_12`)**: `chunk_max_len=12`, `MeanBeats=2.97` (`3289.5s`).
- **Execution & Cost**: Single uninterrupted Colab L4 run (`DONE_VERIFIED_STOPPED 2026-12-09T05:00:57Z`), **5.52 CU** total for both arms (`1223.56 -> 1218.04 CU`).
- **Drive Archive**: `gdrive_catclever:hollyshit/evals/p4_v42_pure_zgod_50k/` (`phase4_v42_pure_zgod_24.pt`, `phase4_v42_pure_zgod_12.pt`, reports, run log).

## 2. Quantitative Results (1,000 Unseen Val)

| Arm | MeanBeats | CharAcc (Pred/Ora) | Short<=32 | Long 33-88 | Long BigramF1 | BigramF1 | OrderRet | RT z_god (raw/wht) | Val-1000 Sem R@1 | EntityRecall (micro/macro) | Cavity85 | NonStut |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `#093 cplus_bidir_clean` (1-rd) | ~1.61 | `33.8% / 41.7%` | `40.7%` | `17.7%` | `0.302` | `0.401` | `0.631` | `0.748 / 0.635` | `-` | `-` | `0.261` | `98.8%` |
| **`#096 pure_zgod_24` (4-rd)** | `1.61` | `31.8% / 40.0%` | `38.2%` | `16.9%` | `0.323` | `0.410` | `0.635` | `0.772 / 0.659` | `82.6%` (`MRR 0.875`) | `21.8% / 23.9%` | `0.328` | **`99.1%`** |
| `#096 pure_zgod_24` (1-rd) | `1.61` | `30.6% / -` | `37.1%` | `15.7%` | `0.289` | `0.376` | `0.610` | `0.740 / 0.617` | `77.7%` | `16.7%` | `-` | `99.2%` |
| **`#096 pure_zgod_12` (4-rd)** | `2.97` | **`38.0% / 47.3%`** | **`44.9%`** | **`22.3%`** | **`0.357`** | **`0.450`** | **`0.666`** | **`0.783 / 0.681`** | **`87.1%`** (`MRR 0.903`) | **`25.2% / 26.3%`** | **`0.333`** | **`99.0%`** |
| `#096 pure_zgod_12` (1-rd) | `2.97` | `36.5% / -` | `43.2%` | `21.1%` | `0.317` | `0.413` | `0.642` | `0.751 / 0.639` | `80.1%` | `19.4%` | `-` | `99.1%` |
| `#094 v4_k4_anchor_clean` (`h_perp` ref) | `1.61` | `57.2% / 66.8%` | `64.1%` | `41.4%` | `0.528` | `0.620` | `0.786` | `0.864 / 0.802` | `95.4%` | `50.0% / 53.2%` | `0.404` | `97.8%` |

- **Diagnostics**:
  - `pure_zgod_24`: `Train[:200] CharAcc=40.9%`, `LenMAE=1.35`, `train loss_len=0.045`, `Mean p_copy=0.129`, Role-Swap `SemDiscAcc=60.0%` (`margin=+0.0045`, `CharAcc=0.7%`, `BigramF1=0.000`). Verdict: **NO-GO**.
  - `pure_zgod_12`: `Train[:200] CharAcc=44.7%`, `LenMAE=1.06`, `train loss_len=0.035`, `Mean p_copy=0.095`, Role-Swap `SemDiscAcc=40.0%` (`margin=-0.0013`, `CharAcc=1.3%`, `BigramF1=0.000`). Verdict: **NO-GO**.

## 3. Empirical Findings & Root-Cause Diagnosis
1. **v4.2 Scalar Fixes Confirmed Effective**:
   - `stutter_weight=15.0` lifted `NonStut` from `97.6%` (`#095`) to `99.1%` (`pure_zgod_24`) / `99.0%` (`pure_zgod_12`).
   - Clean `z_chunk_clean_wht` length supervision dropped training `loss_len` from `0.165` (`#095`) to `0.035–0.045` despite `cavity_aug_prob=0.15`.
   - 4-round Anchor-Locking consistently outperformed 1-round on both pure-`z_god` arms (`Sem R@1 +4.9/+7.0 pp`, `EntityRecall +5.1/+5.8 pp`, `BigramF1 +0.034/+0.037`).
2. **Route B (`pure_zgod_12`) Set a New Pure-`z_god` Record (Beating Route A & `#093`)**:
   - Halving the beat cap (`24 -> 12` chars) lifted `CharAcc` (`31.8% -> 38.0%`), `Ora` (`40.0% -> 47.3%`), `Long` (`16.9% -> 22.3%`), `BigramF1` (`0.410 -> 0.450`), and pushed `Val-1000 Sem R@1` over the `85%` gate (`87.1%`, `MRR 0.903`).
3. **Why Both Pure-`z_god` Continuous-Flow Arms Still Produce Character Soup (NO-GO)**:
   - Even on `Train[:200]`, `CharAcc` plateaued at `40.9%` (`24`) and `44.7%` (`12`) (vs `73.4%` for `#094` `h_perp`).
   - Qualitative unseen Val outputs show exact memorization on frequent template prefixes (`1. Define your goals:`, `1. Set clear goals:`), while every non-template sentence (even 12-char `BIOS set up.` -> `BISup is sin.` / `酸o IS p Sup.`) collapses into unreadable character soup rather than fluent paraphrases.
   - **Fundamental Architectural Mechanism**: Single `z_god` (`PR=60.68`) represents a *set* of semantically equivalent paraphrases (1-to-many mapping). Parallel / 4-round continuous 32-D Flow Matching predicts continuous `x_1` coordinates directly under MSE/CE over independent positions; when multiple valid surface realizations exist for the same `z_god`, continuous Flow averages/collides across competing modes in 32-D hypersphere space, landing on invalid intermediate Hanzi characters (`走蝇`, `酸o`) instead of committing sequentially to a single grammatically fluent paraphrase.
   - By contrast, `#094` (`K=4 h_perp`) appeared cleaner only because external 992-D slots narrowed the 1-to-many distribution back toward 1-to-1 verbatim reconstruction — which conflicts with the pure-`z_god` bicameral interface requirement.
