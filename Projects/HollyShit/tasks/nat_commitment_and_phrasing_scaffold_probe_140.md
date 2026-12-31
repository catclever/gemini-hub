---
id: nat_commitment_and_phrasing_scaffold_probe_140
title: 0-CU 推理期破局探针：#098 加大迭代锁定 (S1) 与检索措辞脚手架 (S2) 消除 NAT 词汤验证
status: completed
priority: high
tags:
- phase4
- phase5
- nat-symmetry-breaking
- zero-cu
- mps
session: conversation://65b02f14-c057-4f1a-b740-e0ebab41e207
---

# 0-CU 推理期破局探针：#098 加大迭代锁定 (S1) 与检索措辞脚手架 (S2) 消除 NAT 词汤验证

## 任务目标与背景
0-CU inference-only local MPS probe (pure Chinese full 1024-D, coarse_proj_k=None, disable_pointer=True, reusing #135 Arm 1 callosum_full_u_indep4 checkpoints & callosum_v0_states_cache.pt, zero training) testing phrasing symmetry-breaking inside frozen #098 NAT Left Brain without 1-NN table output: S0 baseline (num_rounds=4, K=4); S1a commitment knobs (num_rounds=8, K=16 RT-reranked); S1b stronger commitment (num_rounds=12, K=16 RT-reranked); S2 retrieval phrasing scaffold (top-3 disjoint Train micro-beats retrieved by Arm 1 u in Principal-128 and injected as extra spans into #098's existing copy-pointer pool a_ids/a_tokens alongside prompt spans while z conditioning remains Arm 1 continuous u). Gates: ZH CL RT >= 0.86, verbatim scaffold copy rate < 30%, EntRec & verbatim Chinese decode quality. Referenced KB: kb/graveyard/grave_parametric_r1024_manifold_denoiser_and_product_vq_139.md, kb/callosum_manifold_snap_and_oracle_ceiling_136.md, kb/phase4_v43_simplex_1p6m_graduation_098.md.

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论（2026-12-31，0.00 CU 本地 MPS 终局门禁触发 — `STOP_NAT_LIMIT_ASK_USER_FOR_AR_DECISION`）
- **质量与功能验证（单测单次执行复用 dev 证据）**:
  - 命令：`.venv/bin/python -m py_compile experiments/phase5_v6_reasoning/nat_commitment_scaffold_probe_task_140.py tests/test_nat_commitment_scaffold_probe_task_140.py && HF_HUB_OFFLINE=1 PYTHONPATH=. .venv/bin/python -m unittest tests/test_nat_commitment_scaffold_probe_task_140.py -v`
  - 结果：**`5/5 PASS (OK)` in `1.284s`**（实证 `num_rounds`/`k_candidates` 透传无截断、Train 59,659 文本库对齐 `cos=1.00000`、MPS 安全 AST 审计全过）。
- **全量 MPS 4 臂实测证据（`task-5757`，`3061.9s` / `51m09s`，exit code `0`）**:
  - `S0_Baseline_R4_K4`：`ZH Val CL RT = 0.756`, `ScRT = 0.736`, `SemR@1 = 81.2%`, `EntRec = 10.2%`, `TrainVCR = 1.4%` (`110.8s`)
  - `S1a_Commit_R8_K16`：`ZH Val CL RT = 0.769 (+0.013)`, `ScRT = 0.753`, `SemR@1 = 81.2%`, `EntRec = 4.1%` (`964.7s`)
  - `S1b_Commit_R12_K16`：`ZH Val CL RT = 0.768 (+0.012)`, `ScRT = 0.762`, `SemR@1 = 81.2%`, `EntRec = 4.1%` (`1765.4s`)
  - `S2_Scaffold_Top3_R4_K4`：`ZH Val CL RT = 0.759 (+0.004)`, `ScRT = 0.755`, `SemR@1 = 81.2%`, `EntRec = 6.1%`, `ScExact = 0.0%`, `ScHighOv = 1.5%`, `ScReuse = 66.9%` (`215.5s`)
- **止损判决**：`0/3` 臂达到 `+0.05 RT` 有效提升，取消原定 Colab `#141` NAT 训练；已归入墓地 `kb/graveyard/grave_nat_commitment_scaling_and_scaffold_ceiling_140.md`，交由用户拍板是否在左脑一拍（`<=12` 字）内引入轻量逐字顺序提交。

## 交付闭环（2026-12-31）
- **Commit**: `2258af7` `feat(phase5-callosum): add #098 NAT iterative commitment and top-3 phrasing scaffold probe (#140)` — 4 files, +5281（`experiments/phase5_v6_reasoning/nat_commitment_scaffold_probe.py`、`tests/test_nat_commitment_scaffold_probe.py`、`results/nat_commitment_scaffold_140/nat_commitment_scaffold_report.{md,json}`）。
- **Push**: `origin/main` `223ff16..2258af7`。`dev` 子代理已静默回收。
