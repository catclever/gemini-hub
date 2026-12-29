---
id: probe_p1v3_crosslingual_proposition_invariance_132
title: '#129 Step-0 探针：P1 v3 跨语言命题对齐、语态/多跳绑定与逐层角色基准测试'
status: completed
priority: high
tags:
- z_god
- chomsky
- probe
- cross-lingual
- mps
- 0-cu
- p1-v3
session: conversation://65b02f14-c057-4f1a-b740-e0ebab41e207
---

# #129 Step-0 探针：P1 v3 跨语言命题对齐、语态/多跳绑定与逐层角色基准测试

## 任务目标与背景
0-CU local Apple Silicon MPS Step-0 diagnostic benchmark for #129 (Chomskyan / structured z_god), testing frozen Phase 1 v3 (`charencoder_pt_v3_best`) across its internal pathways (`z_god`, `s_pool` / `h_glob` mean branch, `holo_slots_only` 32-slot branch, unfolded `(32,64)` slot states, and token layers `L0..L6`) against zero-parameter char/word unigram & bigram lexical baselines (#080 rule).

Five falsification suites (zero rule-perturbation training, symmetric balanced designs):
1. `T_xling_role` (24 balanced 4-quadrant ZH/EN families = 96 sentences): `(Z_AB, Z_BA, E_AB, E_BA)` measuring raw, whitened, language-centered, and Leave-One-Family-Out Orthogonal Procrustes cross-lingual retrieval (`Z_AB -> E_AB vs Z_BA`) and zero-lexical-overlap 4-quadrant structural margin `Delta_xling` (`Z_AB -> E_AB vs E_BA` AND `Z_BA -> E_BA vs E_AB`).
2. `T_voice` (16 balanced families): ZH SVO active vs `把` vs `被` passive vs EN passive vs same-voice/passive role-swap negatives — tests whether `P1 v3` `holo_pooler` (`slot_pos` in `[0,1]`) encodes deep thematic role or falls into `#077` surface-position inversion on passives.
3. `T_neg` (16 balanced ZH/EN families): Affirmative vs double-negation/litotes equivalent vs single-negation opposite (both intra-lingual and cross-lingual).
4. `T_binding` (16 balanced 2-edge graph families, ZH+EN): `A->B; C->D` vs clause-order flip `C->D; A->B` (same graph, flipped `[0,1]` surface positions) vs EN translation vs crossed-binding `A->D; C->B` (identical word bag, broken binding).
5. `T_tok_probe` (`#079` upgraded to `P1 v3` + bilingual): Linear Agent-vs-Patient probe across `P1 v3` layers `L0..L6` (`1024-D`) on disjoint entity/verb splits: in-construction vs `SVO->被`, `SVO+被->把`, `EN Active->EN Passive`, and `ZH<->EN` transfer.

Settles #129 design forks: (a) how much cross-lingual proposition & role alignment already exists in `P1 v3` (`h_glob` vs `holo_slots`), (b) whether `slot_pos` causes passive/clause-flip surface traps, and (c) whether frozen `P1 v3` token states carry abstract roles or `P1` itself requires structural retraining.
References: kb/encoder_compositional_meaning_probe_077.md, kb/p1_token_role_linear_probe_079.md, kb/graveyard/ranking_data_lexical_overlap_shortcut_080.md, kb/phase5_v63_s0_diagnostic_probes_131.md.

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- 质量与功能验证：
  - 单元测试（复用 `dev` 沙盒 CPU 实测）：`.venv/bin/python -m unittest -v tests/test_p1v3_crosslingual_proposition_probe.py` -> **4/4 PASS (`1.796s`)**（验证纯加性词袋 `Delta_xling == 0` vs 角色绑定 `100%`、LOFO 正交 Procrustes 零泄漏旋转还原、5 套测试集零词表/单字交叉审计及合成编码器端到端烟测）。
  - 真实 `P1 v3`（`charencoder_pt_v3_best`, `step=50745`）沙盒全量实测：`.venv/bin/python experiments/zgod_chomsky_129/p1v3_crosslingual_proposition_probe.py --p1_ckpt checkpoints/p1_v3/charencoder_pt_v3_best --device cpu --out_dir experiments/zgod_chomsky_129/results/p1v3_xling_probe_132`（`126.41s`, exit code `0`, `0 CU`）：
    - **Part 0 解剖**：`||h_glob||_2=34.62` vs `||s_fuse*holo||_2=7.13`（方差占比 **95.7% 均值词袋 vs 4.3% 槽位**）；拆解等价误差 `0.00e+00`。
    - **5 套门禁 `0/5 PASS`**：`T1` 跨语言四象限角色 `4.2%`（单独剥离 `holo_slots` 升至 `41.7%`，但去掉 `[0,1]` `slot_pos` 立刻跌回 `0.0%~8.3%` 且同语 `AB/BA cos=0.999`）；`T2` `被`字句 vs 角色互换 `0.0%`（`holo_slots` 在 `把` 上 `84.4%`、在 `被` 上崩至 `9.4%`）；`T3` 双重否定 `6.2%`；`T4` 双边图分句调换 vs 交叉错绑 `0.0%`；`T5` `L6` 逐字线性探针 `ZH_SVO->BEI=32.8%`、`EN_ACT->EN_PASS=1.0%`（99% 反转）、`ZH_ALL->EN_ALL=46.2%`。
- 交付与归档追踪：
  - 新增文件：`experiments/zgod_chomsky_129/{__init__.py, p1v3_crosslingual_proposition_probe.py}`、`tests/test_p1v3_crosslingual_proposition_probe.py`、`experiments/zgod_chomsky_129/results/p1v3_xling_probe_132/p1v3_xling_probe_report.{md,json}`。
  - KB 已归档：`kb/p1v3_crosslingual_proposition_probe_132.md`。

- Git 提交与推送闭环：`fb6ad64` (`feat(zgod-129): add P1 v3 cross-lingual proposition & syntax invariance probe (#132)`), pushed to `origin/main`。
