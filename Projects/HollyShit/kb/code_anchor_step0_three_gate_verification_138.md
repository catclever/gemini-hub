---
title: code_anchor Step-0 零算力三门证伪探针实测结论 (#138)
description: '0-CU Step-0 three-gate falsification probe (#138) for top-level code_anchor/
  reusing universal model/ GatedDeltaNet + K=4 EMA-WTA anchors: (1) Gate 1 Slot-Competitive
  Snapping lifts real stdlib+HollyShit Syntax/Scope from 76.39%/70.98% to 95.94%/95.79%
  (blind-rollout Scope 97.35% vs 86.36% WholeBeat-Snap) and beats B1 +27.50pp on Dataflow;
  (2) Gate 2 Sigma_t->Sigma_{t+1} execution grounding breaks 100%-lexical-overlap
  collapse (Pair-Both-Right 0.00% -> 50.62%, Exec Pass@1 +10.31pp, 0 inference sandbox
  calls, 2/8 unseen templates inverted); (3) Gate 3 anonymized fn_01..fn_24 L3 cartridge
  shows 0-shot Body-AST beats #123 name-only (+25.39pp -> 34.64% R@1, 74.48% ArgOrder)
  while frozen-trunk 5-shot row tuning reaches 71.35% R@1 / 95.70% R@5 / 91.80% ArgOrder.'
date: '2026-12-31'
domain: architecture/code-anchor
---

## Overview
Executed the 0-CU offline three-gate falsification probe for the top-level `code_anchor/` sub-package (`#138`, `seed=42`, `889.25s`, `HF_HUB_OFFLINE=1`, strict one-way import boundary `code_anchor/ -> model/` reusing `GatedDeltaNetStreamV6` and `#135` Gate-3 `K=4` independent EMA-WTA anchors under `UniversalAnchorSpec 4 x 256-D = 1024-D`, within-beat non-AR `NonARSimplexCodeLeftBrain`).
- Code: `code_anchor/{protocol.py, l0_ast/python_ast_compiler.py, trace_sandbox/exec_tracer.py, cartridges/body_ast_cartridge.py, probes/universal_brain_harness.py, probes/step0_code_anchor_probe.py}`
- Tests: `tests/test_code_anchor_step0.py` (`11/11 PASSED`, `5.930s`)
- Reports: `code_anchor/probes/results/step0_code_anchor_138/step0_report.{md,json}`

## Gate 1 — Slot-Competitive Snapping vs Continuous-NoSnap & Whole-Beat-Snap
- **Real `stdlib` + `HollyShit` (0 file overlap; 100+36 Train files, 24+10 Val files, 665 beats)**:
  - `Arm 1A (Continuous-NoSnap)`: Syntax `76.39%`, Scope `70.98%`, Copy `9.02%`, Exact `6.47%` (blind rollout Scope `69.51%`).
  - `Arm 1B (WholeBeat-Snap)`: Syntax `100.00%`, Scope `91.58%` (drops to **`86.36%`** in 4-step blind rollout due to out-of-scope variable imports!), Copy `9.92%` (`17.80%` rollout), Exact `8.57%`.
  - `Arm 1C (Slot-Competitive-Snap)`: Syntax **`95.94%`** (`+19.55pp` vs `1A`), Scope **`95.79%`** (`+24.81pp` vs `1A`, `+4.21pp` vs `1B`; blind rollout **`97.35%`** vs `1B` `86.36%`!), Copy `9.92%` (vs GT self-repeat floor `8.72%`, excess `+1.20pp`), Exact `8.57%` (`+8.12pp` vs `B1`).
  - Residual ~4% syntax gap in `Arm 1C` is purely cross-slot arity mismatch from snapping slots `0..3` independently (fixable by an L0 op-arity mask).
- **`Suite-G1-Dataflow` (template-disjoint multi-step, 240 beats)**: `Arm 1C` achieves Syntax `100.00%`, Scope `100.00%`, Copy `0.00%`, Exact **`33.33%`** (`+27.50pp [+22.08, +33.75]` over zero-param `B1_RecentTypedVar` `5.83%`), Token F1 `82.25%`.

## Gate 2 — Execution-State Grounding (`Sigma_t -> Sigma_{t+1}`) on `Suite-G2`
- **Audit**: `0` template overlap (`#076`), **`1.000`** lexical token-bag overlap across all 160 Val pairs (`#080`), **`0`** sandbox calls at inference.
- `Arm 2A (AST-Only)`: Branch `50.00%`, **Strict Pair-Both-Right `0.00%`**, Exec Pass@1 `50.62%` (total constant-branch collapse on 100%-lexical-overlap pairs).
- `Arm 2B (+Exec-State Grounding)`: Branch `59.38%` (`+9.38pp`), **Strict Pair-Both-Right `50.62% [+43.12, +58.75]`** (`+50.62pp` breakthrough!), Exec Pass@1 **`60.94%`** (`+10.31pp [+3.12, +17.81]`).
- Per-template diagnosis: `Arm 2B` reached `100.0%` on unseen `VA03/VA07/VA08` and `72.5%` on `VA06`, while systematically inverting (`0.0%`, not random!) on `VA01/VA05` due to reversed-operand polarity (`b - a` vs `a - b`) across only 12 small Train templates.

## Gate 3 — Anonymized L3 Private-Function Cartridge (`fn_01..fn_24`, 24-Way)
- **Audit**: `Repo_Train=76`, `Repo_HeldOut=24` (`7` real `stdlib` + `17` compositional, `24/24` asymmetric, `0` I/O overlap, `100%` anonymization audit pass; chance `R@1 = 4.17%`).
- `Arm 3A (Name-Only / #123)`: `R@1 = 9.24%`, `ArgOrder = 52.99%`.
- `Arm 3B (0-Shot Body-AST Hot-Mount)`: `R@1 = 34.64%` (`+25.39pp`, 8.3x chance), `R@3 = 49.61%`, `R@5 = 62.63%`, `ArgOrder = 74.48%` (`+21.48pp`). Proves code AST definitions carry genuine zero-shot semantics unlike NL spelling (`#123`), but falls short of standalone 0-shot production (`>= 55%`).
- `Arm 3C (Frozen-Trunk 5-Shot L3 Row Tune)`: **`R@1 = 71.35% [67.84, 74.87]`**, **`R@3 = 91.54%`**, **`R@5 = 95.70%`**, **`ArgOrder = 91.80% [89.71, 93.75]`** (real `stdlib` `66.96%`, compositional `73.16%`; from-random 5-shot ties closely at `71.09%`, `+0.26pp`).

## Strategic Architectural Conclusions
1. **Slot-Competitive Snapping + L0 Arity Mask** solves the `#131/#135` "off-manifold soup vs whole-beat copy" dilemma in real code (keeping 4-step blind-rollout Scope Valid at `97.35%` vs `86.36%` whole-beat snap and `69.51%` no-snap).
2. **`Sigma_t -> Sigma_{t+1}` Execution Grounding** genuinely breaks `#080` lexical-bag collapse (`0.00% -> 50.62%` Pair-Both-Right with 0 inference sandbox calls); scaling Train diversity beyond 12 micro-templates is needed to eliminate reversed-operand sign inversion.
3. **L3 Repo Cartridge Strategy**: Adopt **Frozen Universal Trunk + Lightweight 5-Shot L3 Row Tuning** (reaching `71.4% R@1 / 95.7% R@5 / 91.8% ArgOrder` even with 100% anonymized `fn_01..fn_24` identifiers) rather than pure 0-shot Body-AST hot-mounting.
