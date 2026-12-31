---
title: code_anchor Step-1：L0 元数掩码、平衡执行接地与目标驱动端到端合成实测 (#141)
description: '0-CU Step-1 verification (#141, 17/17 unit tests PASS) for code_anchor/:
  (1) 1A L0 Op-Arity Mask lifts real stdlib+HollyShit raw NonAR-LB Syntax/Scope from
  95.49%/95.34% to 99.85%/99.70% (4-step rollout 100%/100%, guarded 100%/100%); (2)
  1B Balanced 40-template + negated-if twin Gate-2 lifts untouched VA01..VA08 Exec
  Pass@1 from 51.56% to 80.62% (+29.06pp, Pair-Both 76.25%, 6/8 unseen templates at
  100%); (3) 1C End-to-End Goal-Conditioned Multi-Step Synthesis achieves 100% Syntax/Scope
  and first blind multi-line Execution Pass@1/Pass@4 (L1: 4.69%/10.94% vs ASTOnly
  0%/1.56%; L3Comp anonymized fn_01..fn_24: 3.12-6.25% vs NoL3 0%), exposing the single-pass
  I/O inverse-problem ceiling (3-11% at 0-CU 405-task scale).'
date: '2026-12-31'
domain: architecture/code-anchor
---

## Overview
Completed 0-CU local Step-1 hardening & goal-conditioned multi-step code synthesis verification (`#141`, `seed=42`, `cpu`, `912.0s`, `HF_HUB_OFFLINE=1`, `17/17` combined Step-0+Step-1 unit tests PASS, `0` modifications to `model/`, `training/`, or `#138` files).
- Code: `code_anchor/l0_ast/arity_mask.py`, `code_anchor/trace_sandbox/balanced_g2_and_goal_tasks.py`, `code_anchor/probes/step1_goal_synthesis_probe.py`, `tests/test_code_anchor_step1.py`
- Reports: `code_anchor/probes/results/step1_goal_synthesis_141/step1_report.{md,json}`

## 1. Sub-Check 1A (L0 Op-Arity Masking on Real `stdlib+HollyShit`) — `PASS`
- Adding deterministic `L0_OP_ARITY_MASK` conditional on snapped `Slot 0 (OP)` eliminated cross-slot arity syntax errors (`'return ='`, `'self = + +'`, `'v_new = len(:)'`, `'if indent <:'`) and adjacent-string artifacts (`"return '' ''"` -> `0.00%`):
  - `Arm 1C (Unconstrained)`: Single Syntax `95.49%` / Scope `95.34%`, 4-step rollout `97.35% / 97.35%`.
  - `Arm 1C+ (Arity-Masked, Raw NonAR-LB)`: Single Syntax **`99.85%`** (`+4.36pp`), Scope **`99.70%`** (`+4.36pp`), 4-step rollout **`100.00% / 100.00%`** (`0%` guard fallback).
  - `Arm 1C+ (Guarded)`: **`100.00% / 100.00%`** on both single-step and rollout (guard trigger rate only `1.05% / 0.38%`).

## 2. Sub-Check 1B (Balanced Gate-2 with Negated-`if` Twins on Untouched `VA01..VA08`) — `PASS`
- Expanding Train to `40` balanced operand-polarity templates paired with **negated-`if` twins** (`>` <-> `<=`, `>=` <-> `<`, `==` <-> `!=`) and a symmetric cross-gated `(h_pre, h_if, z_if)` readout (`0` template overlap, `1.000` lexical overlap, `0` inference sandbox calls):
  - `Arm 2A (AST-Only)`: Branch `50.00%`, Pair-Both `0.00%`, Exec Pass@1 `51.56%`.
  - `Arm 2B (+Exec-State Grounding)`: Branch **`80.62%`**, Pair-Both **`76.25%`** (`+76.25pp`), Exec Pass@1 **`80.62%`** (`+29.06pp [+21.56, +35.62]`, non-overlapping 95% CIs).
  - **6/8 strictly unseen templates at `100.0%`** (`VA01`, `VA02`, `VA05`, `VA06`, `VA07`, `VA08` — fixing both `#138` inversions); residual gaps: `VA03` (`0.0%`) and `VA04` (`45.0%`, shifted parity).

## 3. Sub-Check 1C (End-to-End Goal-Conditioned Multi-Step Synthesis, 0 Inference Sandbox Calls, 8 Unseen Grading Inputs)
- **End-to-end structural soundness**: **`100.00%` Syntax / `100.00%` Scope** across all generated multi-line functions (`K=4` diversity `94–100%`).
- **`Bench-1C-L1` (2–5 line pure-L1 synthesis, `405` train / `64` unseen val, `0` AST/I-O overlap)**:
  - `B0_RandomArityLegal`: Pass@1 `0.00%`, Pass@4 `0.00%`.
  - `Arm_ASTOnly_NoExec`: Pass@1 `0.00%`, Pass@4 `1.56%`.
  - `Arm_Full_Step1`: Pass@1 **`4.69%`**, Pass@4 **`10.94% [4.69, 18.75]`** (`+9.38pp [+3.12, +17.19]` over `ASTOnly`), synthesizing 5-line conditional clamps and 4-line branches passing `8/8` unseen tests blind.
- **`Bench-1C-L3Comp` (cross-repo anonymized `fn_01..fn_24` 5-shot L3 synthesis, `64` unseen val)**:
  - `B0` / `Arm_NoL3_Cartridge`: Pass@1 `0.00%`, Pass@4 `0.00%`.
  - `Arm_ASTOnly_NoExec`: Pass@1 **`6.25%`**, Pass@4 **`6.25%`**.
  - `Arm_Full_Step1`: Pass@1 `3.12%`, Pass@4 `4.69%` (synthesizing reversed-arg `t0 = fn_14(y, x); t1 = t0 - y; return t1` and 4-line `fn_10(x, y)` chains passing `8/8` unseen tests blind; `l3_plus_l3` 2-hop nested opaque calls remained `0.0%`).

## Honest Bottlenecks & Next-Stage Diagnosis
1. **Loss-Weight Interference on L3**: Heavy `3.5 * exec_mse` auxiliary scalar loss helped pure-L1 Pass@4 (`+9.38pp`) but slightly degraded L3 slot-2 alignment (`4.69%` vs `6.25%` ASTOnly); decouple or down-weight `exec_mse` on L3-call slots.
2. **Single-Pass Inverse-Problem Ceiling**: Blind 1-pass I/O-to-program synthesis from 4 raw `(x, y) -> out` numbers on 405 tiny Train tasks caps Pass@1 at `3–6%` / Pass@4 at `5–11%`. Real coding agents (and human programmers) close the inverse loop via **prompt-I/O execution-error feedback / iterative repair** (or larger-scale training + natural-language/spec conditioning alongside I/O examples).
