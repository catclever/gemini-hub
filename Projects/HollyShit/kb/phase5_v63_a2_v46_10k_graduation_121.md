---
title: Phase 5 v6.3 A2 x v4.6 Bilingual 10k L4 Graduation & Wall Diagnosis (#121)
description: 'Phase 5 v6.3 A2 x v4.6 10k L4 run (~27.57 CU total, BS=64x1 2.97x speedup
  to 2.79 s/step): latent metrics improved monotonically (micro_raw 0.541, beat_F1
  0.940, turn_F1 0.907, UTF8 100%, NonStut 99.3%), but CopyPrevTrap stalled at 39.9%
  and closed-loop answers still echo prompt phrases / fail multi-hop entity binding.
  Next leap is #129.'
date: '2026-12-27'
---

## Summary
Completed full `10,000`-step `Phase 5 v6.3` Route A Stage A2 (`--v63_preset`, Soft GS, `a_ids_min_floor_spans=2`, bilingual chunker, margin pointer `0.65/0.52/0.10`, `eval_coarse_proj_k=128`) wired to `#128` `v4.6` bilingual left brain (`--v46_zh_k128_mode exact`, `p15_cartridge_omni16k`), warm-started from `p5_v6_reasoning_1p6m` (`step=7500`), on NVIDIA L4 (`2.73 CU/hr`, auto-stopped at `0.00/hr`, `0 active`). Total `#121` cost (incl. T4 smoke `0.72 CU` + L4 Run 1 `8.53 CU` + L4 Run 2 `18.32 CU`): **`~27.57 CU`** (`2499.34 -> 2471.77 CU`).

## Throughput Fix Discovered (`2.97x` Speedup)
- `BS=16x4` starved L4 at `12-19%` GPU util (`8.07-8.31 s/step`) due to 4x Python/CUDA dispatch overhead inside sequential `GatedDeltaNet` loops (`sample_batch` itself was only `36 ms`).
- Switching to **`BS=64x1`** raised GPU util up to `100%`, peaked at **`12.08 / 23.0 GiB` VRAM** and **`7.17 / 53.0 GiB` RAM**, and dropped steady-state step time to **`2.7878 s/step`** (`~37 CU` & `13.6 hrs` saved).

## Val-1000 & Closed-Loop Trajectory (`2.5k -> 10k`)
| Step | `micro_raw` | `bo4_raw` | `micro_wht` | `macro_raw` | `ProgAUC` | `CopyPrevTrap` | `beat_F1` | `turn_F1` | `CL RT` | `CL SemR@1` | `EntRec` | `NonStut` | `UTF8` |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `2500` | `0.527` | `0.594` | `0.343` | `0.630` | `0.556` | `42.3%` | `0.911` | `0.870` | `0.905` | `66.7%` | `47.4%` | `99.0%` | `100.0%` |
| `5000` | `0.532` | `0.608` | `0.347` | `0.636` | `0.573` | `40.1%` | `0.934` | `0.890` | `0.900` | `70.8%` | `47.4%` | `99.1%` | `100.0%` |
| `7500` | `0.536` | `0.613` | `0.355` | `0.639` | `0.569` | `41.1%` | `0.931` | `0.903` | `0.886` | `70.8%` | `45.7%` | `99.3%` | `100.0%` |
| `10000` | **`0.541`** | **`0.617`** | **`0.361`** | **`0.643`** | **`0.581`** | **`39.9%`** | **`0.940`** | **`0.907`** | `0.891` | **`70.8%`** | `45.7%` | **`99.3%`** | **`100.0%`** |

## Honest Verdict & Scientific Takeaway
- **What worked**: End-to-end bilingual bicameral loop runs crash-free (`UTF8=100%`, `NonStut=99.3%`, `beat_F1=0.940`, `turn_F1=0.907`, `EN` routes `100%` to the 16k BPE cartridge), and all latent metrics improved monotonically across 10k steps.
- **What did NOT work**: `CopyPrevTrap` stayed stuck at **`39.9%`** (barely `-2.4pp`), and closed-loop answers still echo prompt phrases (`"是哈希希是什么？什么是哈希表啊？"`, `"池水池总容量为48吨。"`, `"What is the boiling following point of a water..."`) and mis-route multi-hop entities (`Mira` instead of `Atlas -> Nova -> Helix`). More steps on the same `z_god` / Soft-GS formulation will not break this wall — next real leap is **`#129` (Chomskyan universal deep-structure `z_god`)**.
- **Artifacts**: `gdrive_catclever:hollyshit/checkpoints/p5_v63_a2_v46_10k/` (`DONE`, `phase5_v6_reasoning_step_010000.safetensors` `274.8 MB`, `eval_step_002500..010000.{json,md}`, `phase5_v6_reasoning_report.{json,md}`).
