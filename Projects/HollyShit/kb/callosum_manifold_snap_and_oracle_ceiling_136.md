---
title: 路线 A 0-CU 诊断结论：闭环真值天花板 (C1)、离流形/黑洞体检 (C3) 与流形吸附实测 (C2) (#136)
description: '#136 0-CU MPS 3-control diagnostic (C1 Oracle GT Full-1024 vs Coarse-128,
  C3 Off-Manifold/Hubness, C2 Arm 1 Closed-Loop Manifold-Snap): (1) C1a proves frozen
  P1 v3 + #098 decodes fluent Chinese at full 1024-D (RT 0.935, SemR@1 100%, k=128
  truncation costs -0.112 RT), while v4.6 English already garbles word order even
  on GT z_god; (2) C2a/C2b proves snapping onto real 1024-D sentences immediately
  turns Chinese keyword soup into fluent text (CL RT 0.794->0.925, Top10Hub 3.1% with
  zero #114 collapse); (3) HOWEVER snapped outputs are fluent wrong-topic sentences
  (CL SemR@1 62.5%->37.5%, Val wht 0.620->0.478, CL_Trap 73-79% even with tabu), proving
  frozen v6.3 Right Brain only predicts coarse topic rather than answer content/logic.'
date: '2026-12-31'
domain: architecture/phase5-corpus-callosum
---

## Experiment Overview (`#136`, 0-CU Apple Silicon MPS, `1201.9s` / `20m5s`, Zero Training)

Three-control diagnostic probe ([callosum_manifold_snap_probe.py](file:///Users/kael/workbench/HollyShit/experiments/phase5_v6_reasoning/callosum_manifold_snap_probe.py), tests [test_callosum_manifold_snap_probe.py](file:///Users/kael/workbench/HollyShit/tests/test_callosum_manifold_snap_probe.py) `5/5 PASS` in `1.700s`, report [callosum_manifold_snap_report.md](file:///Users/kael/workbench/HollyShit/experiments/phase5_v6_reasoning/results/callosum_manifold_snap_136/callosum_manifold_snap_report.md)) reusing `#135` cached states (`callosum_v0_states_cache.pt`, disjoint Train bank `micro=59,659` / `macro=8,952`, Val `micro=2,674` / `macro=1,011`, `16` held-out bilingual Val prompts + `6` curated showcase prompts) and `#135` Arm 1 checkpoints (`callosum_full_u_indep4_{micro,macro}.pt`) over frozen `P1 v3` + frozen `v6.3 10k` + frozen `#098 / v4.6` Left Brain.

## 1. C1 — Oracle GT Closed-Loop Ceiling (`disable_pointer=True`)

| Arm | `coarse_k` | Val `RT` | Val `SemR@1` | Val `EntRec` | Showcase `RT` | Showcase `NonStut` |
|---|---|---:|---:|---:|---:|---:|
| `C1a_gt_full1024` | `None (1024)` | **`0.935`** | **`100.0%`** | `58.0%` | **`0.931`** | `99.2%` |
| `C1b_gt_coarse128` | `128` | `0.823` (`vs_full 0.857`) | `100.0%` | `54.3%` | `0.842` (`vs_full 0.874`) | `99.3%` |

- **Chinese (`zh`)**: `C1a_gt_full1024` decodes fluent, accurate Chinese sentences (`RT 0.937–0.965`, e.g. `"48除以8等于6，因此装满需要6小时。"`). `k=128` truncation (`C1b`) drops `RT` by `-0.112` (`-0.16` to `-0.19` on long ZH turns) and scrambles digits/terms (`"48除以6等于18"`).
- **English (`en`)**: Even with 100% exact ground-truth `1024-D` `z_god`, `C1a` already exhibits word-order/rare-entity garbling (`"standard atmospheric standard pressure, is 100 water to boiling pressure"`, `"Atl Service as Broker Nova... rotthled"`), confirming `#128/#130`'s `v4.6` EN cartridge (`chrF ~0.50`) has its own decoder ceiling independent of the Right Brain.

## 2. C3 — Off-Manifold Distance & `#114` Hubness Collapse Audit

- **No `#114` hub collapse**: Across `2,674` Val micro queries against `59,659` Train beats, Arm 1 (`principal_128`) achieves `UniqueRatio = 74.1%` (`1,982` unique IDs), `Top10Hub = 3.1%`, `NormEnt = 0.982` (close to `val_gt`'s `90.4% / 2.0% / 0.994`), and `snap_pair_cos(K=4) = 0.065`.
- **Same manifold distance, WRONG neighborhood**: `nn_cos_128` of Arm 1 (`0.745`) matches real `val_gt` (`0.747`), **yet snapping drops GT cosine**: micro `wht 0.620 -> 0.478` (`cos128 0.684 -> 0.538`), macro `wht 0.432 -> 0.362`.

## 3. C2 — Closed-Loop Manifold-Snap Scorecard (`coarse_proj_k=None`, `disable_pointer=True`)

| Arm | `CL RT` | `CL SemR@1` | `EntRec` | `CL_Trap` | `DistBigram` | `UniqSnap` |
|---|---:|---:|---:|---:|---:|---:|
| `Arm1_#135_Trunc128 (ref)` | `0.779` | `56.2%` | `32.1%` | `77.7%` | `0.713` | - |
| `C2_NoTrunc` | `0.794` | **`62.5%`** | `35.8%` | `79.3%` | `0.721` | - |
| `C2a_HardTrain1NN` | **`0.923`** | `37.5%` | `24.7%` | `73.2%` | `0.738` | `75.4%` |
| `C2b_TurnAugTabu1NN` | **`0.925`** | `37.5%` | `28.4%` | `78.9%` | `0.784` | `94.5%` |
| `C2c_SoftPull070` | **`0.909`** | `50.0%` | **`39.5%`** | `80.0%` | `0.705` | `77.0%` |

## 4. Definitive Root-Cause Synthesis (Two Coupled Bottlenecks Separated)

1. **Fluency Bottleneck = Off-Manifold Averaging (CONFIRMED)**: Snapping Arm 1 predictions onto real `1024-D` training vectors immediately lifts `CL RT` from `0.794 -> 0.925` (`+0.131`) and turns Chinese keyword soup (`RT 0.704–0.745`) into grammatically fluent Chinese (`RT 0.903–0.985`).
2. **Semantic / Reasoning Bottleneck = Frozen `v6.3` Right-Brain State Only Predicts Coarse Topic, Not Answer Content (EXPOSED)**: Snapped sentences are fluent *wrong-topic* retrievals (Hollywood editing -> `电影《黑豹》`; 12-ton pool -> `12^3=18平方体积`; SQL primary key -> `选择哪种编程语言`; hash table -> `探索数学抽象概念`), dropping `CL SemR@1` from `62.5% -> 37.5%`, while `CL_Trap` stays `73–79%` even under per-turn tabu masking because the Right Brain state repeatedly queries the same wrong topic neighborhood.
3. **Why Unsnapped `SemR@1` Looked Higher (`62.5%`)**: A blurry centroid vector has positive cosine with many sentences in a topic cluster (scoring better on 16-way retrieval than a sharp wrong-topic sentence), while decoding to unreadable keyword soup.
4. **Architectural Implication**: Solving fluency does NOT require rigid universal grammar (`#129`) on Chinese — an on-manifold readout/denoiser suffices once predictions point to the right content. The true bottleneck for reasoning quality is **how the Right Brain (`GatedDeltaNet` + its training data/objective/scale) learns content-accurate, non-repeating latent transitions** (plus `v4.6` EN decoder ceiling on English).
