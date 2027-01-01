---
title: Phase 5 v6.3 右脑笨基线审计与同轮难负例隐状态探针结论 (#149)
description: '0-CU pure-CPU Right-Brain baseline & same-turn hard-negative audit (#149,
  6/6 tests PASS, 140.7s) delivers VERDICT_READOUT_BOTTLENECK: frozen v6.3 h_t carries
  real leak-free same-turn content/discourse signal (Macro 78.1% / Hard80 82.0%, Same-Sentence
  Micro 76.1% / Hard80 74.9%, beating [u_prev, u_ctx, step_pos] by +13.9pp / +22.1pp),
  whereas #135 Arm 1''s continuous flow + Top-1 scorer throws away -30.9pp / -37.5pp
  (dropping to 47.2% Macro, worse than step-index 63.8%), directly explaining #136''s
  closed-loop collapse (AnsEntRec 15.4% TF -> 4.1% CL = dumb B1a); plus exposes prompt-span
  pointer gap (TF AnsEntRec 21.3% vs CopyPrompt 30.1%).'
date: '2027-01-01'
domain: architecture/phase5-right-brain
---

## Overview
Completed 0-CU pure-CPU Right-Brain dumb-baseline & same-turn hard-negative audit (`#149`, `device=cpu`, `0` MPS contention, `140.7s`, `6/6` unit tests PASS, `0` edits to existing files) on `#135` cached frozen `Phase 5 v6.3` states (`Train 3,600 turns / 59,659 micro / 8,952 macro`, `Val 400 turns / 2,674 micro / 1,011 macro`, `0` prompt overlap, exact 1-to-1 text alignment).
- Code: `experiments/phase5_v6_reasoning/right_brain_dumb_baseline_audit_probe.py`, `tests/test_right_brain_dumb_baseline_audit_149.py`
- Reports: `experiments/phase5_v6_reasoning/results/right_brain_baseline_audit_149/audit_report.{md,json}`
- **Final Verdict**: **`VERDICT_READOUT_BOTTLENECK`** (compounded by a prompt-span pointer gap).

## 1. Module A — Zero-Learning Dumb Baselines vs `Arm 1` (`#135/#136`)
- **Val Macro (`1,011` sentences, 100% leakage-free)**:
  - Matched Train-bank 1NN: `Arm1_Snap1NN` (`wht=0.360, orth=0.244`) significantly beats `B1c_DirectPrompt_1NN` (`0.307, 0.115`, `Δwht=+0.053*`, `Δorth=+0.129*`) and `B1a_PromptSim_1NN` (`0.255, 0.151`, `Δwht=+0.105*`), while `Arm1_ContTop1` (`0.431`) barely edges zero-learning `B1a_PromptSim_Top8Centroid` (`0.402`, `+0.028*`).
- **Text-Level Content Recall & TF-to-CL Cliff (`Val-400` & `#136 val_00..03`)**:
  - `Arm1_Snap1NN_TF` beats `B1a/B1b/B1c` by 2–3x on novel answer entities (`NovelAnsEntRec 17.5%` vs `5.7–7.9%`), **yet loses to dumb `B2a_CopyPrompt` on total `AnsEntRec` (`21.3%` vs `30.1%`) and `AnsNumRec` (`44.0%` vs `55.5%`)** due to missing prompt-span pointer copying.
  - On `#136` closed-loop `val_00..03`, `AnsEntRec` collapses from `46.3%` (Oracle GT `C1a`) -> `15.4%` (`Arm1_Snap_TF`) -> **`4.1%`** (`#136 C2a` closed-loop), falling right back to dumb `B1a_PromptSim_1NN` (`4.1%`, retrieving the exact same wrong movie `电影《黑豹》`).

## 2. Module B — Same-Turn Hard-Negative Discrimination Probe on Frozen `h_t` (`cond`, `512-D`)
Controlling for BOTH topic (candidates strictly within the same Val turn) AND discourse step-position boilerplate (`Ctrl_StepPos_Only` alone hits `63.8%` Macro / `51.8%` Same-Sentence Micro!), plus strict `#080` Hard80 subset where `Ctrl_PrevOnly_ZeroParam == 0.0%`:

| Ranker / Probe | Macro `excl` / **`Hard80`** *(100% leak-free)* | Micro Same-Sent `excl` / **`Hard80`** *(100% leak-free)* |
|---|---:|---:|
| `Ctrl_Random` | `33.8%` / `33.5%` | `31.2%` / `29.3%` |
| `Ctrl_StepPos_Only` *(confounder ctrl)* | `63.8%` / `67.6%` | `51.8%` / `47.8%` |
| `Ctrl_PrevCtx_Plus_StepPos` *(strictest non-`h_t` ctrl)* | `64.2%` / `71.6%` | `53.9%` / `55.3%` |
| **`Probe_ht_Linear`** *(ONLY frozen `v6.3 h_t`)* | **`75.4%`** / **`79.7%`** | **`76.1%`** / **`74.0%`** |
| **`Probe_ht_MLP`** *(ONLY frozen `v6.3 h_t`)* | **`78.1%`** / **`82.0%`** | **`76.0%`** / **`74.9%`** |
| **`Arm1_Pred_Top1`** *(current `#135` Callosum readout)* | **`47.2%`** / **`44.6%`** | **`54.3%`** / **`45.5%`** |
| `Arm1_Pred_OracleBo4` | `87.6%` / `86.3%` | `86.1%` / `81.6%` |

- **Decisive Deltas (95% CI)**:
  - `Probe_ht_MLP - Ctrl_PrevCtx_Plus_StepPos`: **`+13.9pp*`** (Macro, `Hard80 +10.4pp*`), **`+22.1pp*`** (Same-Sentence Micro, `Hard80 +18.7pp*`) -> Frozen `v6.3` `h_t` genuinely encodes real within-turn discourse & content progression beyond topic and step position!
  - **`Probe_ht_MLP - Arm1_Pred_Top1`**: **`+30.9pp*`** (Macro, **`Hard80 +37.5pp*`**), **`+21.7pp*`** (Same-Sentence Micro, **`Hard80 +29.3pp*`**) -> The continuous flow + weak Top-1 scorer readout (`Arm 1`) throws away ~30pp of real signal at EVERY step (scoring below `Ctrl_StepPos_Only` `63.8%` on Macro!), which compounds into `#136`'s closed-loop wrong-topic collapse (`15.4% -> 4.1%`).

## 3. Concrete Next Architectural Direction
Do NOT discard `v6.3`'s `GatedDeltaNet` backbone before fixing the readout: replace `Arm 1`'s continuous flow + weak Top-1 scorer with a **direct bilinear/MLP discrete candidate-selection readout trained with same-turn hard-negative InfoNCE** (preserving the `+29pp..+37pp` signal already inside `h_t`) paired with an **explicit prompt-span pointer** (closing the `21.3% vs 30.1%` entity / `44.0% vs 55.5%` number gap vs `B2a_CopyPrompt`), and validate directly in closed-loop rollout.
