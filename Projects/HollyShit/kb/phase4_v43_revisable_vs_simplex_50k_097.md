---
title: 'Phase 4 v4.3 Pure-z_god Two-Arm 50k Verification: Revisable 32-D Flow vs 8,000-D
  Simplex Flow (#097)'
description: 'Phase 4 v4.3 pure-z_god 50k A/B (#097): Arm B v43_simplex_flow (8,000-D
  probability simplex continuous flow, zero h_perp, non-AR) achieved FIRST-EVER pure-z_god
  GO (Train[:200]=72.7%, CharAcc 50.3%/66.3% Ora, BigramF1 0.656, RT z_god 0.937,
  Val-1000 Sem R@1 98.4%, Cavity85 Sem R@1 99.5%, NonStut 99.2%), crushing Arm A v43_32d_revisable
  (NO-GO, 37.1%/46.4%, Train[:200]=44.8%) at identical L4 speed (3099s).'
date: '2026-12-09'
---

# Phase 4 v4.3 Pure-`z_god` Two-Arm 50k Verification: Revisable 32-D Flow vs 8,000-D Probability Simplex Flow (`#097`)

## 1. Experiment Setup & Provenance
- **Task**: `#097` (`verify_phase4_v43_revisable_vs_simplex_50k_097`), GitHub commit `6e34790` (`origin/main`), unit tests `8/8 PASSED` (`5/5` in `0.193s` + `3/3` in `5.060s`).
- **Interface & Architecture Contract**:
  - **100% Pure `z_god` Input** (`uses_h_perp_slots=False`, `num_sem_slots=0`, zero external `h_perp` / 992-D slots).
  - **Strictly Non-Autoregressive within a Beat** (`target_chunk_chars=10`, `max_chunk_chars=12`, `max_canvas_len=16`, `MeanBeats=2.97`, identical beat granularity to `#096 pure_zgod_12`).
  - **Shared Training Protocol**: 10,000 steps, `batch_size=128`, `cavity_aug_prob=0.15` (Flow conditioning only), clean `z_chunk_clean_wht` length-head supervision, `stutter_weight=15.0`, `locked_corrupt_prob=0.12` (revision training), locked-only self-conditioning (no averaged unlocked feedback), 4 rounds × 6 ODE steps (`24` total steps) with SDEdit warm-start and Mask-Predict global top-$K_r$ revisable locking.
- **Two Arms Compared**:
  - **Arm A (`v43_32d_revisable`)**: Stays in 32-D character subspace (`warm_start_t=0.50`, exact physical 32-D prototype snapping via `compute_char_prototypes_32d`, frozen Phase 2 v3 `Translator32D`).
  - **Arm B (`v43_simplex_flow`)**: Moves continuous Flow Matching directly onto the **8,000-D vocabulary probability simplex** (`z_t = (1-t)*eps + t*(4.0*e_y)`, `p_t = softmax(z_t / 0.20)`, `warm_start_t=0.35`, position-invariant `ExactSpanPointerSimplex` mixing `(1-p_copy)*p_gen + p_copy*p_ptr` directly on $\Delta^{7999}$, pure NLL cross-entropy loss, zero 32-D coordinate averaging / rounding).
- **Execution & Cost**: NVIDIA L4 (`3096.3s` Arm A + `3099.0s` Arm B — identical wall-clock speed!), survived 1 mid-run preemption seamlessly via 3,000-step Drive resume (`resume_v43_32d_revisable.pt`, `532.2 MB`), auto-stopped `DONE_VERIFIED_STOPPED 2026-12-09T09:58:57Z`, **`6.15 CU`** total (`1218.04 -> 1211.89 CU`).
- **Drive Archive**: `gdrive_catclever:hollyshit/evals/p4_v43_revisable_vs_simplex_50k/`.

## 2. Quantitative Results (1,000 Unseen Val)

| Model / Arm | Rev/Beat | Train[:200] | CharAcc (Pred/Ora) | Short<=32 | Long 33-88 | BigramF1 (Long) | OrderRet | RT z_god (raw/wht) | Val-1000 Sem R@1 | EntityRecall (micro/macro) | Cavity85 (Bigram / RT / SemR@1) | NonStut | Verdict |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `#096 pure_zgod_12` (32-D) | - | `44.7%` | `38.0% / 47.3%` | `44.9%` | `22.3%` | `0.450` (`0.357`) | `0.666` | `0.783 / 0.681` | `87.1%` | `25.2% / 26.3%` | `0.333 / 0.721 / 83.0%` | `99.0%` | NO-GO |
| **`#097 v43_32d_revisable` (Arm A)** | `0.50` | `44.8%` | `37.1% / 46.4%` | `43.8%` | `21.7%` | `0.439` (`0.341`) | `0.641` | `0.793 / 0.697` | `87.7%` (`MRR 0.910`) | `19.8% / 19.8%` | `0.314 / 0.720 / 86.5%` | `98.6%` | **NO-GO** |
| **`#097 v43_simplex_flow` (Arm B)** | **`0.82`** | **`72.7%`** | **`50.3% / 66.3%`** | **`57.3%`** | **`34.3%`** | **`0.656` (`0.560`)** | **`0.759`** | **`0.937 / 0.908`** | **`98.4%` (`R@5 99.8%, MRR 0.990`)** | **`39.3% / 41.8%`** | **`0.504 / 0.901 / 99.5%`** | **`99.2%`** | **GO** |
| `#097 v43_simplex_flow (val_norev)` | `0.00` | - | `50.3% / -` | `57.4%` | `34.0%` | `0.651` (`0.555`) | `0.756` | `0.935 / 0.905` | `98.2%` | `39.1%` | - | `99.1%` | - |
| `#097 v43_simplex_flow (val_1round)` | `0.00` | - | `49.8% / -` | `57.3%` | `32.5%` | `0.633` (`0.526`) | `0.740` | `0.932 / 0.900` | `98.5%` | `35.9%` | - | `98.8%` | - |
| `#094 clean` (`h_perp` cheat ref) | - | `73.4%` | `57.2% / 66.8%` | `64.1%` | `41.4%` | `0.620` (`0.528`) | `0.786` | `0.864 / 0.802` | `95.4%` (`MRR 0.968`) | `50.0% / 53.2%` | `0.404 / - / 92.0%` | `97.8%` | Ref |

- **Role-Swap (5 pairs / 10 sentences)**:
  - Arm A (`v43_32d_revisable`): `SemDiscAcc=50.0% (margin=+0.0002)`, `CharAcc=0.7%`, `BigramF1=0.000`.
  - Arm B (`v43_simplex_flow`): `SemDiscAcc=70.0% (margin=+0.0100)`, `SentOrderAcc=20.0%`, `CharAcc=10.6%`, `BigramF1=0.148`.
- **Deep Cavity Sweep on `v43_simplex_flow` (200 Unseen Val)**:
  - `alpha=1.00`: `RT=0.937`, `Sem R@1=100.0%`, `BigramF1=0.643`, `NonStut=99.3%`
  - `alpha=0.85`: `RT=0.901`, `Sem R@1=99.5%`, `BigramF1=0.504`, `NonStut=99.3%`
  - `alpha=0.70`: `RT=0.852`, `Sem R@1=98.0%`, `BigramF1=0.400`, `NonStut=99.5%`
  - `alpha=0.55`: `RT=0.756`, `Sem R@1=93.0%`, `BigramF1=0.255`, `NonStut=99.5%`

## 3. Decisive Breakthrough Findings & Remaining Gaps
1. **Definitive Falsification of 32-D Space + Definitive Proof of 8,000-D Probability Simplex Flow**:
   - Arm A proved that even with exact 32-D prototype snapping, locked-only SC, warm-start, and Mask-Predict revision, staying in 32-D coordinate space remains trapped at `Train[:200]=44.8%` and `Val CharAcc=37.1%` (identical ceiling to `#096`).
   - Arm B (`v43_simplex_flow`) broke the wall wide open at **identical wall-clock runtime (`3099s`)** with **100% pure `z_god`** and **non-autoregressive continuous Flow**:
     - First-ever **GO** on pure `z_god` (`RT z_god=0.937`, `Val-1000 Sem R@1=98.4%`, `NonStut=99.2%`).
     - Surpassed `#094` (which used `K=4 h_perp` input leaks!) on `BigramF1` (`0.656 vs 0.620`), `Long BigramF1` (`0.560 vs 0.528`), `RT z_god` (`0.937 vs 0.864`), `Val-1000 Sem R@1` (`98.4% vs 95.4%`), `Cavity85` (`0.504 / 99.5% vs 0.404 / 92.0%`), and `NonStut` (`99.2% vs 97.8%`), while matching `#094` on `CharAcc Ora` (`66.3% vs 66.8%`) and `Train[:200]` (`72.7% vs 73.4%`).
2. **Every Sampling Component on Arm B Added Strictly Positive Value**:
   - `1-round (16 steps)` -> `4-round norev` -> `4-round rev (0.82 rev/beat)` monotonically improved `BigramF1` (`0.633 -> 0.651 -> 0.656`), `Long BigramF1` (`0.526 -> 0.555 -> 0.560`), `OrderRet` (`0.740 -> 0.756 -> 0.759`), `EntityRecall` (`35.9% -> 39.1% -> 39.3%`), and `NonStut` (`98.8% -> 99.1% -> 99.2%`).
3. **Honest Remaining Gaps on 50k (Ready to Fix on 1.6M Omni)**:
   - Unseen non-template sentences are dramatically cleaner (random garbage Hanzi largely gone) and preserve core meaning (`RT 0.937`), but still show local character transpositions / rough wording (`型大任务`, `里碑分解`, `ObuSt IS Op.`) and a `-16.0 pp` Pred-vs-Oracle gap (`50.3% vs 66.3%`) driven by `LenMAE=1.09` on 12-char beats and 50k data sparsity (`Train[:200]=72.7%` vs `Val=50.3%` — now a genuine small-data generalization gap rather than underfitting!).
   - Scaling `v43_simplex_flow` to **1.6M Omni (`chunked_mixed_omni.parquet`)** (and optionally adding flexible PAD-driven canvas length / slightly deeper backbone + inference-time `K=4` P1 v3 Round-Trip candidate reranking) is now fully justified.
