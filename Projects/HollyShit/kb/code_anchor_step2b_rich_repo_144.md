---
title: code_anchor Step-2B：多类型扩展与自动化 RepoCartridgeScanner 实测 (#144)
description: '0-CU Step-2B verification (#144, 29/29 unit tests PASS) for code_anchor/:
  (1) Rich-type 4-slot L0 compiler (str/list/dict/bounded for-loop) expands lossless
  real stdlib+HollyShit beat coverage 1.45x (3,377 -> 4,893 beats) with 99.88%/99.88%
  raw non-AR Syntax/Scope (100%/99.57% 4-step rollout); (2) RepoCartridgeScanner auto-discovers
  & filters pure multi-type functions and mounts 24 anonymized fn_01..fn_24 in 0.128s
  at 93.75% R@1 / 100% R@3 / 100% ArgOrder (0.00e+00 .pt reload diff); (3) Multi-type
  synthesis + 3-round Prompt-I/O repair reaches 37.50% Unseen_8of8_Exec_Pass@1 (+15.62pp,
  list_for_loop 12.5% -> 50.0%, str 43.8%, dict 31.2%, auto_l3 25.0%).'
date: '2026-12-31'
domain: architecture/code-anchor
---

## Overview
Completed 0-CU Step-2B verification (`#144`, `seed=42`, `cpu`, `524.82s`, `29/29` combined unit tests PASS across Step-0/1/2A/2B, `0` modifications to `model/`, `training/`, or `#138/#141/#143` files) expanding the 4-slot L0 compiler, `L0_RICH_ARITY_MASK`, and `256-D` `Sigma_t` execution state summary to strings, lists, dicts, and bounded `for`-loop accumulations (`<= 20` tokens/beat, 100% within-beat non-AR Left Brain), alongside an automated `RepoCartridgeScanner` (`0.128s` frozen-trunk 5-shot mounting + `weights_only=True` `.pt` serialization).
- Code: `code_anchor/l0_ast/rich_type_compiler.py`, `code_anchor/cartridges/repo_cartridge_scanner.py`, `code_anchor/probes/step2b_rich_repo_probe.py`, `tests/test_code_anchor_step2b.py`
- Reports: `code_anchor/probes/results/step2b_rich_repo_144/step2b_report.{md,json}`

## Quantitative Scorecard

1. **2B-1 Rich-Type Real Corpus Coverage & Arity-Masked Non-AR Soundness (`247` `stdlib + HollyShit` files, `0` file overlap)**:
   - Lossless 4-slot coverage expanded **`1.45x`** (`3,377 -> 4,893` beats, `606 -> 872` functions).
   - On `834` unseen real Val beats, raw non-AR Left Brain with `L0_RICH_ARITY_MASK` achieved **Single-Step Syntax/Scope `99.88% / 99.88%`**, **4-Step Blind Rollout `100.00% / 99.57%`** (`0%` guard; Guarded `100% / 100%`), and lifted whole-function block indentation validity from `22.41%` to **`85.34%`**.
2. **2B-2 `RepoCartridgeScanner` Automated Multi-Type Repo Mounting (`M=24` anonymized `fn_01..fn_24` = `11` real `stdlib` `bisect/string/calendar/difflib/_pydatetime` + `13` unseen `str/list/dict` helpers; `20` stateful OS functions auto-filtered from `posixpath.py`)**:
   - `Arm_NameOnly`: `R@1 = 6.94%`, `MRR = 0.1819`.
   - `Arm_0Shot_RichBodyAST`: `R@1 = 51.39%` (`+44.44pp`), `R@3 = 68.06%`, `ArgOrder = 84.72%`.
   - **`Arm_AutoScanner_5Shot` (`0.128s` frozen trunk)**: **`R@1 = 93.75%`**, **`R@3 = 100.00%`**, **`R@5 = 100.00%`**, **`ArgOrder = 100.00%`**, `.pt` reload `max_abs_diff = 0.00e+00`.
3. **2B-3 Multi-Type + Bounded-Loop + Auto-Scanned L3 Synthesis & Repair (`64` Unseen Tasks -> `8` Unseen Inputs, `0` Grading Calls)**:
   - `Arm_0_Blind_Top1` / `Arm_1_PromptFilter_K4`: `21.88% [12.50%, 32.81%]` (`100%` Syntax/Scope).
   - **`Arm_2_ExecRepair_R3`**: **`37.50% [26.56%, 50.00%]`** (`+15.62pp [+7.81pp, +25.00pp]` paired delta):
     - `list_for_loop_tasks`: `12.5% ->` **`50.0%`** (4x jump, synthesizing algebraically equivalent bounded loops!)
     - `str_tasks`: `31.2% ->` **`43.8%`**
     - `dict_tasks`: `25.0% ->` **`31.2%`**
     - `auto_l3_rich_tasks`: `18.8% ->` **`25.0%`**

## Honest Residual Bottlenecks (Setting Up Step-3)
1. **Training/Test L3 Subspace Alignment**: Training the Right Brain against `0-shot` static Body-AST vectors while mounting `5-shot` behavioral-tuned rows at test time causes spherical subspace drift (`0%` hit); always align Train L3 target vectors to the same `5-shot` frozen-trunk protocol used by `RepoCartridgeScanner`.
2. **Multi-Step String / Separator Intent Ambiguity under Pure I/O**: Pure I/O residuals are flat across multi-edit string transformations (`replace(' ', '_')` vs `replace(' ', '-')` or prefix/suffix ordering), directly motivating **Step-3 Dual-Modality Natural-Language Intent Frame + Prompt I/O conditioning**.
