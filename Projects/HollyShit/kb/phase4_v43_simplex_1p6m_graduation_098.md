---
title: Phase 4 v4.3-1.6M Pure-z_god Continuous Simplex Flow Left Brain Graduation
  Baseline (#098)
description: 'Phase 4 v4.3-1.6M (#098) pure-z_god Continuous Simplex Flow Left Brain
  graduation baseline (100k steps, 1.595M grounded omni_knowledge_corpus pairs, stabilize_bf16=True):
  5/5 PASS on both 1-sample (CharAcc 69.5%/85.6% Ora, BigramF1 0.847, RT 0.979, EntityRecall
  73.0%, NonStut 99.2%) and K=4 rerank (CharAcc 71.4%, Long 59.4%, BigramF1 0.871,
  OrderRet 0.905, RT 0.986/0.981, Sem R@1 98.7%, Role-Swap 60%/70%/80%, EntityRecall
  77.9%, LenMAE 0.49, UTF-8 Repairs 12, NonStut 99.1%), surpassing #091 oracle_h_tokens
  upper bound. Sealed at gdrive_catclever:hollyshit/checkpoints/p4_v43_simplex_1p6m/phase4_v43_simplex_1p6m.safetensors
  (290.95 MB) for Phase 5 v5 Right Brain.'
date: '2026-12-12'
---

# Phase 4 v4.3-1.6M Pure-`z_god` Continuous Simplex Flow Left Brain Graduation Baseline (`#098`)

## 1. Provenance & Frozen Contract
- **Task**: `#098` (`train_phase4_v43_simplex_1p6m_098`), GitHub `origin/main` commits `709121b` + `a701350` (unit tests `18/18 PASSED` in `9.035s`).
- **Frozen Interface Contract (Ready for Phase 5 v5 Right Brain)**:
  - **100% Pure `z_god` Input**: `uses_h_perp_slots=False`, `num_sem_slots=0`, strictly non-autoregressive within `<=12`-token micro-beats (`8,000-D` probability simplex continuous Flow, 4 rounds × 6 ODE steps, `warm_start_t=0.35`), 8-state RFC 3629 UTF-8 Viterbi readout, and frozen Phase 1 v3 (`charencoder_pt_v3_best`) `K=4` Round-Trip reranking.
  - **Architecture**: `SimplexFlowBrocaV43(n_layers=8, d_flow=512, n_heads=8, stabilize_bf16=True)` (`StabilizedBidirBrocaBlock` with FP32 per-head QK-Norm, `0.5*tanh` bounded AdaLN scales, `sigmoid` residual gates, `cond_norm / kv_norm`, and log-space `log_softmax + logaddexp` pointer-generator fusion) + `AnchorV4ChunkLengthPredictor`.
  - **Training Corpus & Dedup**: `1,546,415` grounded 8-domain multi-turn `(prompt + prior_turns, turn)` pairs from `omni_knowledge_corpus.jsonl` (`589.1 MB`) + `48,597` (`20%` mix) deduplicated `corpus_planb_50k.jsonl` pairs (`1.595M` total), with **`1,668`** exact Val-1000 duplicates strictly removed (`omni_jsonl=265`, `50k=1,403`), `head_keep=112 + tail_keep=80` active-context alignment, `cavity_aug_prob=0.15` (`alpha in [0.85, 1.00]`, Flow-only), `stutter_weight=15.0`, `locked_corrupt_prob=0.12`, `l_ref_jitter_prob=0.10`, `lr=2.5e-4 -> 1.5e-5` (`warmup=2500`), `AdamW(betas=(0.9, 0.98), eps=1e-6)`, `eff_bs=256`, `100,000` steps (`91,844.4s` total train time).
- **Production Artifacts on Google Drive (`gdrive_catclever:hollyshit/checkpoints/p4_v43_simplex_1p6m/`)**:
  - `phase4_v43_simplex_1p6m.safetensors` (`290,949,380` bytes / `290.95 MB` — unified `model.*`, `len_pred.*`, `stats.g_mean/g_std`)
  - `phase4_v43_simplex_1p6m_config.json` (`3,459` bytes — includes `"stabilize_bf16": true`)
  - `phase4_v43_1p6m_report.md` & `phase4_v43_1p6m_report.json` (`eval_step_010000` .. `eval_step_100000`)
  - Auto-stopped cleanly at `2026-12-11T15:54:08Z` (`DONE_VERIFIED_STOPPED`, `Active assignments: 0`, balance `1075.33 CU`).

## 2. Quantitative Progression & Final Graduation Scorecard (Unseen Val-1000)

| Milestone / Model | CharAcc (Pred / Ora) | Short<=32 | Long 33-88 | Long BigramF1 | BigramF1 | OrderRet | RT `z_god` (raw/wht) | Sem R@1 | Role-Swap (Pair/Sent/Disc) | EntityRecall | LenMAE | UTF-8 Rep | NonStut |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `#097 v43_simplex_flow` (50k) | `50.3% / 66.3%` | `57.3%` | `34.3%` | `0.560` | `0.656` | `0.759` | `0.937 / 0.908` | `98.4%` | `0% / 20% / 70%` | `39.3%` | `1.09` | - | `99.2%` |
| `#098 v2` Step 10k (`K=4`) | `47.1% / 66.7%` | `52.9%` | `33.7%` | `0.636` | `0.698` | `0.784` | `0.957 / 0.938` | `99.0%` | `0% / 0% / 80%` | `50.6%` | `0.98` | `65` | `98.9%` |
| `#098 v2` Step 25k (`K=4`) | `59.8% / 74.9%` | `66.1%` | `45.2%` | `0.721` | `0.783` | `0.845` | `0.972 / 0.961` | `98.7%` | `40% / 60% / 80%` | `65.6%` | `0.69` | `45` | `99.0%` |
| `#098 v2` Step 50k (`K=4`) | `65.4% / 80.4%` | `71.0%` | `52.7%` | `0.788` | `0.834` | `0.879` | `0.981 / 0.974` | `98.7%` | `0% / 40% / 70%` | `71.9%` | `0.62` | `24` | `99.0%` |
| `#098 v2` Step 75k (`K=4`) | `70.3% / 84.1%` | `76.0%` | `57.0%` | `0.819` | `0.860` | `0.896` | `0.984 / 0.978` | `98.7%` | `40% / 60% / 80%` | `74.3%` | `0.52` | `14` | `99.1%` |
| **`#098 v2` Step 100k (`1-sample`)** | **`69.5% / 85.6%`** | **`74.9%`** | **`57.0%`** | **`0.802`** | **`0.847`** | **`0.890`** | **`0.979 / 0.971`** | **`98.6%`** | **`60% / 70% / 80%`** | **`73.0%`** | **`0.52`** | **`18`** | **`99.2%`** |
| **`#098 v2` Step 100k (`K=4`)** | **`71.4%` `/ -`** | **`76.7%`** | **`59.4%`** | **`0.833`** | **`0.871`** | **`0.905`** | **`0.986 / 0.981`** | **`98.7%`** | **`60% / 70% / 80%`** | **`77.9%`** | **`0.49`** | **`12`** | **`99.1%`** |
| `#091 oracle_h_tokens` (Upper Bound) | `57.4% / 74.6%` | `67.7%` | `34.2%` | `0.732` | `0.844` | `0.911` | `0.962 / 0.948` | - | - | - | - | - | - |

- **3-Axis Paraphrase Scorecard (5/5 PASS for BOTH `1-sample` and `K=4`)**:
  - `RT z_god >= 0.85`: `0.979/0.971` (`1-sample`) | `0.986/0.981` (`K=4`)
  - `Val-1000 Sem R@1 >= 85%`: `98.6%` (`MRR 0.992`) | `98.7%` (`R@5 100.0%, MRR 0.993`)
  - `Role-Swap SemDiscAcc >= 80%`: **`80.0%` (`margin +0.0181`, `Pair Order Acc 60.0%`, `Sent Order Acc 70.0%`)**
  - `NonStut >= 99%`: **`99.2%` (`1-sample`) / `99.1%` (`K=4`)**
  - `EntityRecall >= 50%`: **`73.0% / 71.1% macro` (`1-sample`) / `77.9% / 76.2% macro` (`K=4`)**
- **Cavity Perturbation Sweep (200 Unseen Val)**:
  - `alpha=1.00`: `RT=0.980`, `Sem R@1=100.0%`, `BigramF1=0.846`, `NonStut=99.1%`
  - `alpha=0.85`: `RT=0.903`, `Sem R@1=98.0%`, `BigramF1=0.524`, `NonStut=99.3%`
  - `alpha=0.70`: `RT=0.833`, `Sem R@1=95.0%`, `BigramF1=0.388`, `NonStut=99.6%`
  - `alpha=0.55`: `RT=0.756`, `Sem R@1=91.0%`, `BigramF1=0.258`, `NonStut=99.7%`

## 3. Operational & Engineering Lessons Preserved
1. **8-Layer BF16 Pre-LN/AdaLN Stability**: Never scale 8+ layer `BidirBrocaBlock` with sustained `lr=4e-4` without per-head QK-Norm, `cond_norm / kv_norm`, bounded AdaLN scales (`0.5*tanh`), and `AdamW(eps=1e-6)` (v1 diverged at steps `21.5k..26k` with `ce_t` jumping `640x`; v2 ran all `100,000` steps with `ce_t = 0.0000`).
2. **Paired Grounded Corpus vs P0/P1 Single-Clause Table**: Phase 4 Left Brain must train on paired multi-turn grounded `(prompt, target)` corpora (`omni_knowledge_corpus.jsonl`), not P0/P1 single-clause embedding tables (`chunked_mixed_omni.parquet`), and must match `head_keep=112 + tail_keep=80` active-context truncation between training and evaluation.
3. **Colab 25-Min Preemption & 807 MB Upload Hardening**: When Drive resume checkpoints exceed 700 MB and Colab preempts every ~25-30 min, set `--save_every 500`, `rclone --drive-chunk-size 128M`, and `timeout=1200` with explicit `[SYNC]` telemetry (a single 807 MB upload took `482.7s` and would have been silently killed under `timeout=360`).
