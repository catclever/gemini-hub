---
title: 反模式与对照审计结论：code_anchor Step-3 神经合成在同预算枚举、关键词规则与 20 道盲测题上全面败北 (#147)
description: 'Brutally honest 0-CU anti-cheat audit (#147, 5/5 tests PASS) falsifying
  Step-3 neural synthesis win claims: both zero-learning controls (B_EnumSearch@16:
  46.88% on 64 tasks / 30.00% on Blind-20; zero-param B_KeywordRule_PromptFilter_ZH:
  68.75% on 64 / 91.67% on L1-48 / 25.00% Blind-20) decisively beat Step-3 Arm_D_ZH/EN
  (31.25%/25.00% on 64, 5.00% on Blind-20, and 0/18 = 0.00% on strictly AST-unseen
  blind tasks). Also exposes that 10/20 natural blind tasks exceed flat 4-slot single-op
  syntax (0/7 multi_edit_string expressible).'
date: '2027-01-01'
domain: architecture/code-anchor
---

## Context & 0-CU Anti-Cheat Controls Audit (`#147`, `seed=42`, `cpu`, `752.69s`)
Added the two missing zero-learning controls (`B_EnumSearch` budget curve & zero-param `B_KeywordRule`) and evaluated the exact reproduced Step-3 neural model (`+0.00pp` bit-exact parity across all 5 arms on `N=64`) **zero-shot (no retraining)** on `20` strictly blind, independent bilingual tasks (`IND_01..IND_20`, written by an author forbidden from reading `probes/` or `balanced_g2_and_goal_tasks.py`).
- Code: `code_anchor/probes/controls_audit_probe.py`, `code_anchor/probes/independent_step3_tasks.json`, `tests/test_code_anchor_controls_147.py` (`5/5 PASS` in `0.164s`)
- Reports: `code_anchor/probes/results/controls_audit_147/controls_audit_report.{md,json}`

## Decisive Empirical Falsification Scorecard (`Unseen 8/8 Exec Pass@1`)
| Arm | `Bench-Step3-64` | `Bench-L1Only-48` | `Independent-Blind-20` |
|---|---:|---:|---:|
| `B_EnumSearch_TypedCanonical@12` | **`43.75%`** (e=6.83) | **`52.08%`** (e=6.21) | `15.00%` (e=9.25) |
| `B_EnumSearch_TypedCanonical@16` | **`46.88%`** (e=8.14) | **`54.17%`** (e=7.19) | **`30.00%`** (e=10.90) |
| `B_EnumSearch_RandomLegal@16` | `39.06%` (e=9.73) | `50.00%` (e=8.79) | **`30.00%`** (e=11.85) |
| `B_KeywordRule_Blind_ZH / EN` | **`60.94% / 56.25%`** (e=0) | **`81.25% / 75.00%`** (e=0) | **`25.00% / 20.00%`** (e=0) |
| `B_KeywordRule_PromptFilter_ZH / EN` | **`68.75% / 62.50%`** (e=1.7) | **`91.67% / 83.33%`** (e=1.3) | **`25.00% / 20.00%`** (e=2.8) |
| `Arm_B_IO_Only_RepairR3` | `12.50%` (e=15.06) | `14.58%` (e=14.83) | `0.00%` (e=15.15) |
| `Arm_C_NL_Only_Blind_ZH / EN` | `17.19% / 9.38%` | `22.92% / 12.50%` | `0.00% / 5.00%` |
| **`Arm_D_NL_Plus_IO_RepairR3_ZH / EN`** | **`31.25% / 25.00%`** (e=11.8/12.7) | **`41.67% / 29.17%`** | **`5.00% / 5.00%`** (e=15.5/13.9) |

## Key Root-Cause Post-Mortem Findings
1. **Budget-Matched Brute-Force Beats Neural Repair**: `B_EnumSearch_TypedCanonical` overtakes `Arm_D` by budget `B* = 8` on `Bench-Step3-64` and `B* = 4` on `Independent-Blind-20` (`Arm_D_EN - Enum@16 = -21.88pp [-35.94, -7.81]`; `Arm_D_ZH/EN - Enum@16 = -25.00pp [-45.00, -5.00]` on `IND`). Even `B_EnumSearch_RandomLegal@16` (`39.06%`) edges `Arm_D_ZH` (`31.25%`) on the author's 64 tasks.
2. **Same-Source Cue Inflation Confirmed (`#076`/`#080`)**: Zero-parameter hand-written `B_KeywordRule_PromptFilter_ZH` hits **`91.67%`** on `Bench-L1Only-48` (`1.27` evals, `0` training!) and beats `Arm_D_ZH` by **`+37.50pp [+25.00, +50.00]`** on `Bench-Step3-64` and **`+20.00pp [+5.00, +40.00]`** on `Independent-Blind-20` (`Blind_ZH = 25%` vs `Arm_D_ZH = 5%`).
3. **Zero-Shot Collapse on Strictly AST-Unseen Independent Tasks**: On `IND_01..IND_20`, `Arm_D_ZH` and `Arm_D_EN` passed ONLY **`IND_15` (`1/20 = 5%`)**, which is one of the only two tasks (`IND_15`, `IND_16`) whose AST template overlapped Step-3 Train. On the **18/20 strictly AST-unseen blind tasks**, `Arm_D_ZH`, `Arm_D_EN`, `Arm_B`, and `Arm_C_ZH` ALL scored **`0/18 (0.00%)`** (`1/10` even restricted to the `10` flat 4-slot-expressible tasks).
4. **Flat 4-Slot Expressibility Bottleneck & Bug Note**: `10/20` natural blind tasks (`0/7` `multi_edit_string`) use chained calls (`x.strip().lower()`, `abs(x - y)`) that exceed flat single-op 4-slot beats. Also discovered `_rich_values_equal(None, None)` returns `False` in `#144` (worked around locally via `strict_values_equal`).
5. **What Remains Valid**: (a) On `ambig_numeric_branch` with under-determining prompt I/O, `B_EnumSearch` gets `0.0%` across all budgets `4..128` while NL cues resolve it (`Arm_D` `31.2%` vs `KW` `81.2%`); (b) L0 op-arity masks (`#141`), execution-state polarity grounding (`#141` Gate 2 `0% -> 76.25%` Pair-Both), and 5-shot `RepoCartridgeScanner` (`#144` `93.75% R@1`) remain real engineering wins, **but tiny from-scratch Step-3 synthetic DSL synthesis MUST NOT be claimed as general NL-guided neural reasoning**.
