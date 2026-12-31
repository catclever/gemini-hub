---
title: code_anchor Step-3：中英双语意图帧 + Prompt I/O 双模态合流通用双脑合成实测 (#145)
description: '0-CU Step-3 Dual-Modality verification (#145, 34/34 combined unit tests
  PASS across all 5 suites) for code_anchor/: Bilingual (ZH/EN) 4-slot NL Intent Frames
  + 2-3 Prompt I/O shots + 3-round Execute-and-Repair over the untouched universal
  GatedDeltaNet + non-AR SimplexFlow engine lifts Unseen_8of8_Exec_Pass@1 2.5x over
  IO-Only Repair (12.50% -> 31.25% ZH / 25.00% EN, 84.38% ZH-EN agreement, 100% Syntax/Scope),
  breaking IO-Only''s 0.0% prompt-overfit collapse on ambig_numeric_branch (-> 31.2%)
  and lifting multi_edit_string 6.2% -> 43.8% and list_loop_and_dict -> 50.0%.'
date: '2026-12-31'
domain: architecture/code-anchor
---

## Overview
Completed 0-CU Step-3 Dual-Modality (`NL 4-Slot Intent Frame + Prompt I/O + 3-Round Execute-and-Repair`) verification (`#145`, `seed=42`, `cpu`, `654.13s`, `34/34` combined unit tests PASS across all 5 `code_anchor` suites, `0` modifications to `model/`, `training/`, or `#138/#141/#143/#144` files). Proves that bilingual (`ZH`/`EN`) propositional intent frames and `I/O` execution goals share the exact same `UniversalAnchorSpec (K_e = 4 x 256-D)` geometry driving the untouched `GatedDeltaNetStreamV6` Right Brain and within-beat non-AR `SimplexFlow` Left Brain.
- Code: `code_anchor/probes/{nl_io_universal_bridge.py, step3_dual_modality_probe.py}`, `tests/test_code_anchor_step3.py`
- Reports: `code_anchor/probes/results/step3_dual_modality_145/step3_report.{md,json}`

## 1. Cross-Lingual (`ZH <-> EN`) 4-Slot Proposition Invariance (`64` Unseen Paraphrased Tasks)
- Unit-sphere norm precision: `max | ||z||_2 - 1 | = 1.19e-7`.
- `ZH <-> EN` 4-slot cosine **`0.7611`** vs shuffled `0.4883` (`+0.2728` margin).
- 64-way unseen retrieval: **`ZH -> EN R@1 = 59.38%` (`R@5 = 82.81%`)**, **`EN -> ZH R@1 = 60.94%`** (~38x random chance `1.56%`).
- End-to-end synthesis parity (`Arm_D`): `ZH = 31.25%` vs `EN = 25.00%`, task-level agreement **`84.38%`**, paired delta `+6.25pp [-3.12pp, +15.62pp]`.

## 2. Controlled 7-Arm Scorecard (`64` Unseen Tasks, `2–3` Ambiguous Prompt Shots -> `8` Unseen Grading Inputs, `0` Grading Calls)
- `B0_LexicalNearestTrain` (`#080/#105` zero-param retrieval): `4.69%` (Prompt `18.75%`)
- `Arm_A_IO_Only_Blind`: `1.56%`
- `Arm_B_IO_Only_RepairR3` (Step-2A/2B pure-IO repair baseline): `12.50%` (Prompt `29.69%`, `+17.2pp` overfit gap; **`0.0%` unseen vs `56.2%` prompt** on `ambig_numeric_branch`!)
- `Arm_C_NL_Only_Blind` (`0` prompt I/O shots): `ZH = 17.19%`, `EN = 9.38%`
- **`Arm_D_NL_Plus_IO_RepairR3` (Full Dual-Modality Bridge)**:
  - **`ZH = 31.25% [20.31%, 42.19%]`** (`100%` Syntax/Scope, **`2.5x`** `Arm_B` `+18.75pp [+7.81pp, +31.25pp]`, `+14.06pp` over `NL-Only`, `+26.56pp` over `B0`)
  - **`EN = 25.00% [15.62%, 35.94%]`** (`100%` Syntax/Scope, **`2.0x`** `Arm_B` `+12.50pp [+0.00pp, +23.44pp]`, `+15.62pp` over `NL-Only`)

## 3. Per-Family Breakthroughs & Honest Residual Limits
1. **`ambig_numeric_branch`**: `IO-Only Repair` `0.0%` -> **`Arm_D` `31.2% (ZH) / 25.0% (EN)`** (disambiguating small-sample ceiling/floor rules like `min(x - y, 10)` and `min(x + y, 16)` where small prompt shots never exceed the cap!).
2. **`multi_edit_string`**: `IO-Only Repair` `6.2%` -> **`Arm_D_ZH` `43.8%`** (solving `#144` multi-edit `x.strip().lower().replace(' ', '_')` where scalar I/O residuals were flat).
3. **`list_loop_and_dict`**: `IO-Only Repair` `37.5%` -> **`Arm_D` `50.0% (ZH) / 43.8% (EN)`** (fixing count `+= 1` vs sum `+= t1` loop errors).
4. **Residual Limit (`anon_l3_composition`, `12.5% EN / 0.0% ZH`)**: Mapping pure prose without explicit function names onto 2-hop nested 48-way directional anonymized `fn_01..fn_24` behavioral cards remains hard; in real repositories, `L2/L3` symbols carry domain docstrings/identifiers or explicit API cards rather than 100%-scrubbed `fn_xx` aliases.
