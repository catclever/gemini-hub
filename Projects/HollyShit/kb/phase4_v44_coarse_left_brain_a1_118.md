---
title: Phase 4 v4.4 Coarse-Conditional Left Brain (Route A Stage A1) Results (#118)
description: '#118 Route A Stage A1 complete on Colab L4 (20.24 CU, stopped at 0.00/hr,
  weights local + Drive): 203,691 filtered step-12500 GTA beats + 20k-step warm-started
  v4.4 coarse Left Brain. Coarse/GTA improved (clean_k64 BF1 +0.121, clean_k128 BF1
  +0.084, v6_tf_k128 RT +0.026 / BF1 +0.067; Gate 3 PASS: SwapWin 95.3%, CondSwap
  100%, ZM_R@1 1.6%), while k=1024 dropped CharAcc 73.2%->44.4% / EntRec 73.5%->61.5%
  (80-item MPS side-by-side audit shows real 1-2 char/digit/space drops like ''GCD
  (108, 36)''->''GCD (108, 6)'', ''2008''->''08'', ''outputs''->''outpts'', due to
  ~10.5% k=1024 ratio + z_chunk_clean_wht=None). Use #098 for pi>=0.5 verbatim copy
  (or rebalance k=1024), and focus next on Right Brain A2 (Soft GS + English + pointer
  pi).'
date: '2026-12-24'
---

# Phase 4 v4.4 Coarse-Conditional Left Brain (Route A Stage A1) Results (#118)

- **Task**: `#118` (`train_phase4_v44_coarse_left_brain_colab_118`), Colab L4 (`gpu-l4-s-ut-ass1a1-1ktiih00i3oq5`), single uninterrupted run (`~7h29m`), total cost **`20.24 CU`** (`3373.28 -> 3353.04 CU`, stopped cleanly at `0.00/hr`, `0` active assignments).
- **Code**: GitHub `origin/main@53e6460`, `training/{phase4_v44_coarse_utils,cache_phase4_v44_gta_cuda,phase4_v44_eval_suite,train_phase4_v44_coarse_left_brain_cuda}.py`.
- **Stage A1-Prep (`gdrive_catclever:hollyshit/data/p4_v44_gta_cache/`)**: `65,000` turns (`52,000` omni + `13,000` 50k, `661` exact Val-1000 dups removed), `9` FP16 shards, **`203,691 / 247,497` beats kept (`82.3%` pass `Cos@128 >= 0.45`)**, `cos128_mean=0.825`, `ptr_pi_mean=0.321`, `val_gta_eval_pack.pt` (`20.19 MB`), `pca_basis_v44.pt` (`4.20 MB`).
- **Stage A1-Train (`gdrive_catclever:hollyshit/checkpoints/p4_v44_coarse_left_brain/` & local `checkpoints/p4_v44_coarse_left_brain/`)**:
  - `phase4_v44_coarse_left_brain.safetensors` (`295,152,124` B / `281.5 MB`, bundles `pca.mu_sub / pca.V_all / pca.evr_cumsum`), `eval_step_{000000..020000}.{json,md}`, `phase4_v44_coarse_left_brain_report.{json,md}`, `resume_v44_coarse_left_brain.pt` (`807.6 MB`).

## 4-Gate Scorecard Progression (Step 0 `#098` -> Step 20,000 `v4.4`, final `Val-1000`)
| Split / Metric | Step 0 (`#098`) | Step 5k | Step 10k | Step 15k | Step 20k (`Val-1000`) | Δ vs S0 |
|---|---:|---:|---:|---:|---:|---:|
| **`clean_k64`** `RT / SemR@1 / BF1` | `0.727 / 86.7% / 0.188` | `0.763 / 88.3% / 0.271` | `0.764 / 88.3% / 0.297` | `0.772 / 91.4% / 0.304` | **`0.776 / 86.7% / 0.308`** | **`+0.049 / 0 / +0.121`** |
| **`clean_k128`** `RT / SemR@1 / BF1` | `0.854 / 98.4% / 0.369` | `0.843 / 96.1% / 0.418` | `0.857 / 98.4% / 0.426` | `0.856 / 96.1% / 0.442` | **`0.862 / 95.3% / 0.453`** | **`+0.007 / -3.1pp / +0.084`** |
| **GTA `v6_tf_k64`** `RT / SemR@1 / BF1` | `0.608 / 44.5% / 0.104` | `0.610 / 46.9% / 0.128` | `0.623 / 51.6% / 0.144` | `0.625 / 50.0% / 0.157` | **`0.618 / 45.3% / 0.157`** | `+0.010 / +0.8pp / +0.053` |
| **GTA `v6_tf_k128`** `RT / SemR@1 / BF1` | `0.662 / 56.3% / 0.161` | `0.665 / 54.7% / 0.185` | `0.681 / 56.3% / 0.209` | `0.672 / 53.1% / 0.200` | **`0.687 / 56.3% / 0.228`** | **`+0.026 / 0 / +0.067`** |
| **Gate 3 Swap / CondSwap / ZM_R@1** | `100% / 100% / 0.0%` | `96.9% / 100% / 0.8%` | `98.4% / 100% / 2.3%` | `96.9% / 100% / 1.6%` | **`95.3% / 100% / 1.6%`** | **PASS** |
| **`k1024_retention`** `RT / R@1 / CA / Ent / NS` | `0.986 / 100% / 73.2% / 73.5% / .992` | `0.962 / 100% / 45.9% / 58.0% / .990` | `0.963 / 99.5% / 46.5% / 61.0% / .989` | `0.964 / 100% / 47.0% / 60.0% / .991` | **`0.963 / 98.3% / 44.4% / 61.5% / .988`** | `-0.024 / -1.7pp / -28.8pp / -12.0pp` |

## Empirical Root Cause of `k=1024` Regression (80 Unseen Val Side-by-Side Decode Audit)
- Local MPS audit (`#098` vs `v4.4`, `k=1024, K=4`, `80` unseen Val): `CharAcc 0.7505->0.5182`, `BigramF1 0.8657->0.7743`, `RT 0.9826->0.9645`, `SemR@1 1.0->1.0`, `EntityRecall 0.7470->0.6506`, `NonStut 0.9897->0.9888`.
- **Exact mechanism observed in outputs**: NOT harmless paraphrasing — `v4.4` frequently **drops 1–2 chars/digits/spaces per beat** (which amplifies into massive exact-position `CharAcc` drops) and introduces minor word doubles:
  - `#72`: `# This script ... outputs ...` -> `#This script ... outpts ...` (`CA 1.00->0.01`, `RT 0.994`)
  - `#15`: `GCD (108, 36)` -> `GCD (108, 6)` (digit dropped!)
  - `#58`: `March 30, 2008.` -> `Marchh 30, 08.` (`20` dropped!)
  - `#79`: `购物清单：- 3瓶牛奶- 2包面包- 1瓶橄榄油` -> `购物单：- 3瓶牛奶- 面包- 1瓶榄油`
  - `#60`: `以下是一些常见的原因：1. 缺乏重复练习：` -> `以下是一些常常见的：1. 缺乏复练习：`
- Cause: only `~10.5%` clean `k=1024` per batch + `z_chunk_clean_wht=None` trained `AnchorV4ChunkLengthPredictor` and Flow heads on `89.5%` coarse/noisy inputs, softening exact char/digit locking.
- **Takeaway & Recommended Fix**:
  1. `v4.4` genuinely improved **coarse/GTA fluency & fidelity** (`clean_k64 BF1 +0.121`, `clean_k128 BF1 +0.084`, `v6_tf_k128 RT +0.026 / BF1 +0.067`) with zero posterior collapse (`CondSwap=100%, ZM_R@1=1.6%`).
  2. For **`k=1024` verbatim entity/number copy**, do NOT rely on `v4.4` directly: either (a) dual-weight inference (`pi>=0.5 -> #098`, free-gen -> `v4.4`), or (b) quick polish stage with higher `k=1024` share (35–40%) + clean length head supervision.
  3. Next real bottleneck for readable end-to-end paragraphs is **Right Brain A2** (v6 `pred_macro` is only `Cos@128=0.38`, English still word-salad, `ptr_pi` stuck at `0.03–0.19 < 0.5`).
