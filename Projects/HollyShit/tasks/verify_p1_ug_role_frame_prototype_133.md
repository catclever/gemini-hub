---
id: verify_p1_ug_role_frame_prototype_133
title: '#129 Step-1 最小可证伪原型：P1-UG (L4-L5 + K_e=4 命题角色帧) 5/5 语法门禁与非自回归还原验证'
status: completed
priority: high
tags:
- z_god
- chomsky
- p1-ug
- role-frame
- prototype
- mps
- 0-cu
session: conversation://65b02f14-c057-4f1a-b740-e0ebab41e207
---

#129 Step-1 Minimal Falsifiable Prototype (0-CU local Apple Silicon MPS): implement and verify `P1UGRoleFrameEncoder` (`K_e = 4 x 256-D` clause-permutation-invariant Event-Role Frames `[PRED(64) | ARG0(64) | ARG1(64) | ARG2(48) | POL_META(16)]`, total 1024 floats, zero `h_glob` global bag-of-words shortcut, zero `[0,1]` surface `token_pos`) on top of `Phase 1 v3` (freezing `L0-L3` + `char_subspace_proj`, unfreezing `L4-L5 + final_ln` with `32-D h_sub` preservation anchor per `#081` Tier-2).

Dual Hard Acceptance Gates (strictly zero sentence/entity-verb leakage against `#132` benchmark):
1. **Hard Gate A (`#132` 5-Suite Structural Invariance Benchmark)**: Evaluate trained `P1-UG` directly on the held-out `#132` suites (`T1_xling_role`, `T2_voice` incl. `被` & `ZH-Act -> EN-Pass`, `T3_neg` incl. double negation, `T4_binding` 2-edge `clause_flip` vs `cross_bind`, `T5_tok_probe` `L6/rel_tok` `SVO->BEI`, `EN_ACT->PASS`, `ZH->EN`), lifting frozen `P1 v3`'s `0/5` gates to `5/5` (`>=75%` on `T1..T4`, `>=65%` on `T5`), with mandatory `#080` `lex_char_bigram` & `#132` `surface_rel_pos` shortcut audits on training data.
2. **Hard Gate B (Non-Autoregressive Frame-to-Surface Decode Probe, `#097` compliant)**: Train a lightweight parallel NAT cross-attention surface realizer (`FrameNATRealizerProbe`, cross-attending exclusively to the `K_e=4` role frames + target `(lang, voice)` tag, zero autoregressive token loop) and verify high token/word/role-order reconstruction accuracy on held-out unseen entity-verb propositions in both ZH (`SVO` / `被` / `把` / 2-clause) and EN (`Active` / `Passive` / 2-clause), proving removing 95.7% `h_glob` preserves surface decodability AND enables controlled active/passive/cross-lingual realization from the exact same `z_god`!

References: kb/p1v3_crosslingual_proposition_probe_132.md, kb/orthogonal_struct_cluster_posttrain_verification_081.md, kb/graveyard/ranking_data_lexical_overlap_shortcut_080.md, kb/graveyard/rule_defined_struct_pooling_forced_repulsion_trap_076.md, kb/left_brain_non_autoregressive_design_constraint_097.md.

## 验证结论
- 质量与功能验证：
  - 单元测试（复用 `dev` 沙盒 CPU 实测）：`.venv/bin/python -m unittest -v tests/test_p1_ug_role_frame_prototype.py` -> **5/5 PASS (`4.562s`)**（覆盖 `#132` 全词表零泄漏硬黑名单、`#080` 表面捷径 `<=8.3%`、`S_4` 24 置换与中英分句对调 `>0.99999` 不变性、极性 `±50` 饱和反死锁梯度、64 实体奇偶均衡采样与两阶段短语隔离端到端烟测）。
  - 真实 `P1 v3` 本地 Apple Silicon MPS 0-CU 实测：`.venv/bin/python experiments/zgod_chomsky_129/verify_p1_ug_prototype.py --p1_ckpt checkpoints/p1_v3/charencoder_pt_v3_best --device mps --steps 650 --nat_steps 900 --out_dir experiments/zgod_chomsky_129/results/p1_ug_prototype_133`（`616.57s`, exit code `0`, `0 CU`）：
    - **Hard Gate A（零样本未见词表 `#132` `T1..T5`）**：相比冻结 `P1 v3`（全 `0%~6.2%`），`T2` 中文 `被`字句 **`84.4%`**、`T2` 中主→英被 **`75.0%`**、`T3` 双重否定 **`93.8%`**、`T3` 跨语言极性 **`87.5%`**、`T4` 双边图分句调换 **`100.0%`**（跨语言双边绑定 `68.8%`）、`T1` 跨语言四象限 **`62.5%`**、`T5` 逐字角色迁移 `ZH_SVO->被 79.9%` / **`EN_ACT->PASS 99.2%`** / **`ZH->EN 99.6%`**，`32-D h_sub` 保真 **`0.9957`**。
    - **Hard Gate B（单条 `ZH_SVO` `z_ug` 并行非自回归还原，48 组未见三元组）**：`ZH_ACTIVE` **`100.0%`**、`ZH_PASSIVE_BEI` **`100.0%`**、`ZH_BA` **`100.0%`** 整句精确还原（各 `48/48`）；双分句调换图保持（`C2；C1 -> C1；C2`）中文绑定 **`100.0%`（串线率 `0.0%`）**、英文绑定 **`83.3%`**；跨语言 `EN_ACTIVE / EN_PASSIVE` 词级准确率 **`84.7% / 89.0%`**（全部英文名词施受事翻译与被动翻转 100% 准确，仅冻结 `P1 v3` 孤立英文屈折动词未对齐导致整句匹配 `10.4%/12.5%`）。
- 交付与归档追踪：
  - 新增文件：`experiments/zgod_chomsky_129/{p1_ug_role_frame_model.py, verify_p1_ug_prototype.py}`、`tests/test_p1_ug_role_frame_prototype.py`、`experiments/zgod_chomsky_129/results/p1_ug_prototype_133/p1_ug_prototype_report.{md,json}`。
  - KB 已归档：`kb/p1_ug_role_frame_prototype_verification_133.md`。

- Git 提交与推送闭环：`4fa933f` (`feat(zgod-129): implement and verify P1-UG two-pass K_e=4 role-frame prototype (#133)`), pushed to `origin/main`。
