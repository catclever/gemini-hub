---
title: '#129 Step-0 探针：P1 v3 跨语言命题对齐、语态/多跳绑定与逐层角色解剖结论 (#132)'
description: '#129 Step-0 probe (#132, 0 CU) dissecting frozen P1 v3 across 5 cross-lingual/syntactic
  suites: 0/5 gates passed. (1) holo_pooler energy is 95.7% h_glob arithmetic mean
  vs 4.3% 32-slot branch (mono AB/BA cos 0.977); (2) isolating holo_slots lifts canonical
  ZH-EN SVO 4-quadrant acc 4.2%->41.7% ONLY via [0,1] surface token_pos (nopos collapses
  to 0.999 AB/BA cos & 0-8% acc), causing 0-9.4% inversion on 被 passives (T2) and
  0% on 2-clause order flips vs crossed bindings (T4); (3) double negation fails (6.2%),
  single-neg Procrustes 81.2% is purely additive lexical not-vector; (4) T5 L0..L6
  token probe inverts on ZH_SVO->BEI (32.8%), EN_ACT->PASS (1.0%!), and fails ZH->EN
  (46.2%). Proves P1 v3 cannot stay frozen, [0,1] slot_pos must be removed, and ZH-EN
  parallel training must include cross-voice & clause-flip equivalence to prevent
  a linear-index SVO shortcut.'
date: '2026-12-29'
---

## Overview
Executed 0-CU Step-0 benchmark for Epic `#129` (**Task `#132`**, `126.41s` on Apple Silicon CPU in sandbox, zero CU) dissecting frozen `Phase 1 v3` (`checkpoints/p1_v3/charencoder_pt_v3_best`, `step=50745`) across its internal pathways (`z_god`, `s_pool`, `h_glob_only`, `holo_slots_only`, `holo_slots_nopos`, `slot_set_maxsim`) and token layers (`L0..L6`, `h_sub`) against `#080` lexical baselines (`lex_char_bigram`) and `surface_rel_pos`.
- Script: `experiments/zgod_chomsky_129/p1v3_crosslingual_proposition_probe.py`; Tests: `tests/test_p1v3_crosslingual_proposition_probe.py` (`4/4 PASS`)
- Report: `experiments/zgod_chomsky_129/results/p1v3_xling_probe_132/p1v3_xling_probe_report.{md,json}`
- **Overall Verdict**: **`FAIL_SURFACE_AND_LEXICAL_BAG_DOMINATED` (`0/5` structural invariance gates passed)**.

## 1. Part 0: `holo_pooler` Internal Energy Anatomy
- `||h_glob||_2 = 34.62` vs `||slot_fuse_scale * holo_fold||_2 = 7.13` (`slot/glob` norm ratio = `0.208` -> **variance/energy share: `95.7%` `h_glob` arithmetic mean vs `4.3%` 32-slot holographic branch**; `cos(h_glob, holo) = +0.012`).
- Explains directly why `p1_z_god` collapses role-swaps (`mono_zh_cos(AB, BA) = 0.977`, `mono_en_cos(AB, BA) = 0.976`).

## 2. Five-Suite Falsification Results (`T1..T5`)
1. **`T1_xling_role` (24 reversible 4-quadrant ZH/EN transitive families = 96 sents)**:
   - `p1_z_god`: `xling_vs_zswap = 0.0%` (`raw`/`centered`/`procrustes`), `xling_4quad_acc = 0.0%` (`raw`) / `4.2%` (`centered` & `procrustes`), `Delta_xling = +0.001..+0.002`.
   - Isolating the 4.3% branch `p1_holo_slots_only` (`lang_centered`) lifts `xling_4quad_acc` to `41.7%` (`mono_zh_cos` drops `0.981 -> 0.439`), **but removing `slot_pos` (`p1_holo_slots_nopos`) collapses `mono_zh_cos` back to `0.999` (`centered 0.968`) and `xling_4quad_acc` to `8.3% / 0.0%`** — proving 100% of `holo_slots`'s SVO ordering comes from surface linear coordinate `token_pos in [0,1]`, NOT syntactic role!
2. **`T2_voice` (16 Active / `把` / `被` / EN-Passive / Role-Swap families = 128 sents)**:
   - `p1_z_god`: `zh_passive_vs_actswap = 0.0%`, `xling_act->enpass_4q = 0.0%`.
   - `p1_holo_slots_only`: gets `84.4%` on `把` (where Agent stays left of Patient in `[0,1]`) but **crashes to `9.4%` on `被` passive** and `0.0%` (`Delta = -0.039`, actively inverted!) on `ZH Active -> EN Passive`, confirming `slot_pos` hard-wires surface linear order and inverts passives (`#077` trap).
3. **`T3_neg` (16 Polarity & Double-Negation families = 80 sents)**:
   - Double negation (`并非不...`): **`6.2%` (`1/16`, `Delta = -0.047`)** on `p1_z_god` (same failure as `P1 v2` in `#077`). *(Note: `slot_set_maxsim` `raw` `100%` is an uncentered substring-coverage artifact that drops to `6.2%` upon `lang_centered`.)*
   - Single-negation cross-lingual polarity reaches `81.2%` ONLY under `procrustes_loocv` (`raw 6.2%`, `centered 12.5%`), reflecting additive lexical alignment (`v_不 <-> R v_not`) that pushes double negation `2 * v_不` twice as far in the wrong direction (`Delta = -0.080`).
4. **`T4_binding` (16 2-Edge Graph Multi-Entity Binding families = 128 sents)**:
   - `p1_z_god`: `zh_flip_vs_cross = 0.0%`, `en_flip_vs_cross = 0.0%`, `xling_clauseflip_4quad = 0.0%`, `xling_binding_4quad = 12.5%..25.0%`. Swapping clause 1 and clause 2 (`A->B; C->D` vs `C->D; A->B`) changes `[0,1]` positions more than crossed-binding (`A->D; C->B`), causing 16/16 failures.
5. **`T5_tok_probe` (Disjoint-vocab Agent/Patient Linear Ridge Probe across `L0..L6`)**:
   - `in_ZH_SVO`: `L4 = 100.0%`, `L6 = 97.7%` (matching `surface_rel_pos = 100.0%`).
   - Cross-construction transfer **inverts everywhere**: `L6` `ZH_SVO -> ZH_BEI = 32.8% (AUC 0.198)`, **`EN_ACT -> EN_PASS = 1.0% (AUC 0.000, 99% inverted!)`**, and **`ZH_ALL(SVO+BA+BEI) -> EN_ALL = 45.1%..46.2%` (chance, even with Procrustes)**.

## 3. Architectural Implications for `#129`
1. **Cannot freeze `P1 v3` token states**: `T5` proves `P1 v3` `L0..L6` have zero abstract thematic role representation (`EN_ACT->PASS = 1.0%`, `ZH->EN = 46.2%`); top encoder layers + pooler must be structurally trained.
2. **Ban `[0,1]` surface `token_pos` and dominant `h_glob` mean shortcut in `z_god`**: `95.7%` `h_glob` drowns structure in a word bag, while `token_pos` breaks passives (`T2`) and clause permutation (`T4`). Replace with clause-permutation-invariant multi-slot Event-Role Frames `[PRED, ARG0, ARG1, ARG2, POLARITY]`.
3. **Warning on pure ZH-EN SVO parallel supervision**: Because both ZH and EN default to SVO, training on canonical SVO translations alone allows a `token_pos` linear-index shortcut (`41.7%` on `T1`, `0%` on `T2/T4`). Training MUST pair cross-lingual alignment with cross-voice (`Active == 被/Passive == 把`) and clause-order permutation invariance (`C1;C2 == C2;C1`), audited against both `lex_char_bigram` (`#080`) and `surface_rel_pos` (`#132`) baselines!
