---
title: code_anchor Step-2A：Prompt-I/O 残差自修复闭环与 L3 损失解耦实测 (#143)
description: '0-CU Step-2A verification (#143, 23/23 unit tests PASS) for code_anchor/:
  subspace-decoupled ExecStateGroundingHead + 3-round Prompt-I/O Execute-and-Repair
  loop (0 unseen grading calls) lifts Bench-1C-L1 Unseen_8of8_Exec_Pass@1 5.33x (4.69%
  -> 25.00%, +20.31pp above Round-0 K=4 filter, 16/17 prompt-passing generalize) and
  Bench-1C-L3Comp anonymized fn_01..fn_24 Pass@1 5.0x (3.12% -> 15.62%, 0.00pp overfit
  gap, l3_plus_l1 2.8% -> 22.2%), while 2-hop opaque l3_plus_l3 stays 0.0% under a
  16-eval budget.'
date: '2026-12-31'
domain: architecture/code-anchor
---

## Overview
Completed 0-CU Step-2A verification (`#143`, `seed=42`, `cpu`, `884.6s`, `23/23` unit tests PASS across Step-0/1/2A, `0` modifications to `model/`, `training/`, or `#138/#141` files) implementing L3-decoupled `ExecStateGroundingHead` (`h_sem[:208]` vs `h_exec[208:256]` + `<=0.05x` L3 trunk scale) and test-time Prompt-I/O Execute-and-Repair (`R=0..3` rounds strictly over the 4 prompt I/O examples, `0` access to the 8 unseen grading inputs, Occam vacuous-branch parsimony tie-breaker).
- Code: `code_anchor/probes/{exec_repair_loop.py, step2a_repair_probe.py}`, `tests/test_code_anchor_step2a.py`
- Reports: `code_anchor/probes/results/step2a_exec_repair_143/step2a_report.{md,json}`

## Quantitative 4-Arm Scorecard (`Unseen_8of8_Exec_Pass@1`, 64 Unseen Tasks Each)

1. **`Bench-1C-L1` (Pure-L1 Multi-Step Synthesis -> 8 Unseen Inputs)**:
   - `Arm_0_Blind_Top1_Decoupled`: `3.12% [0.00, 7.81]`
   - `Arm_1_PromptFilter_K4_R0` (Round-0 `K=4` prompt filter only): `4.69% [0.00, 10.94]`
   - `Arm_2_ExecRepair_R1` (1 repair round): `14.06% [6.25, 21.88]` (`+9.38pp [+3.12, +17.19]` over `Arm_1`)
   - **`Arm_3_ExecRepair_R3_Full` (up to 3 repair rounds)**: **`25.00% [14.06, 35.94]`** (`+20.31pp [+10.94, +29.69]` over `Arm_1`, **`5.33x` `#141` Pass@1**, **`2.29x` `#141` Oracle Pass@4**; overfit gap `+1.56pp`, `16/17` prompt-passing functions passed `8/8` unseen tests; `clamp_cond_5step` `33.3%`, `arith_4step` `27.8%`, `arith_3step` `23.8%`).
2. **`Bench-1C-L3Comp` (Anonymized `fn_01..fn_24` 5-Shot Mounted L3 Composition -> 8 Unseen Inputs)**:
   - `Arm_0_Blind_Top1_Decoupled`: `1.56%`
   - `Arm_1_PromptFilter_K4_R0`: `6.25%` (recovers `#141` `ASTOnly` `6.25%` ceiling, eliminating `#141`'s `4.69%` L3 `exec_mse` inversion)
   - `Arm_2_ExecRepair_R1`: `9.38%`
   - **`Arm_3_ExecRepair_R3_Full`**: **`15.62% [7.81, 25.00]`** (`+9.38pp [+3.12, +17.19]` over `Arm_1`, **`5.0x` `#141` Pass@1**, **`0.00pp` prompt-overfit gap** — `10/10` prompt-passing compositions generalized to `8/8` unseen tests; `l3_plus_l1` jumped `2.8% -> 22.2%` [8x], `l3_plus_l1_l1` `7.1% -> 14.3%` [2x]; 2-hop nested opaque `l3_plus_l3` remained `0.0%` under a 16-candidate budget across 4,608 `48x48x2` combinations).

## Key Architectural Takeaways
1. **Prompt-I/O Execute-and-Repair Is the True Missing Inverse-Problem Loop**: Pure `K=4` Round-0 reranking gave only `+1.56pp` on `L1`, whereas feeding execution residuals `Delta_err` back into `UniversalRepairDeltaNetRightBrain` added `+20.31pp` (`4.69% -> 25.00%`) with `100%` syntax/scope validity and near-zero prompt overfitting (`0.00%–1.56%` thanks to vacuous-branch parsimony tie-breaking).
2. **Subspace-Sliced `ExecStateGroundingHead` Fixes L3 Interference**: Slicing `h_sem[:208]` vs `h_exec[208:256]` with `<=0.05x` L3 trunk gradient scale preserves `L1` execution grounding while restoring full `L3` Slot-2 callee alignment.
