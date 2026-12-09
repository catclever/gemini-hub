---
id: verify_orthogonal_role_pooler_and_dual_llm_quads_080
title: 正交角色探针池化器与本地零下载双模型四元组验证实验（冻结主干 vs 放开顶层 2 层）
status: completed
priority: high
tags:
- verification
- phase1
- pooling
- compositional-semantics
session: conversation://c4922229-f5b6-4e5a-b901-ece4521cd349
---

# 正交角色探针池化器与本地零下载双模型四元组验证实验（冻结主干 vs 放开顶层 2 层）

## 任务目标与背景
零网络下载、零修改仓库源码，在 scratch/struct_pooler_verify_079/ 验证：(1) 仿照 32-D 字头在 992-D 补空间构建正交双舱 Role-Query Cross-Attention 池化器 [z_topic || z_struct]；(2) 本地缓存真人复述对 (LCQMC/BQ/AFQMC) + bge-large-zh 老师 + Qwen2.5-7B-Instruct 改写与 Gemma-3-4B-IT (备选 Qwen3-8B) 盲审对称四元组；(3) 2x2 消融对比冻结主干 vs 放开 P1 顶层 2 层（带 32-D h_sub 锚定保护）vs 算术平均对照，在严格隔离的 #077 独立测试集与 LCQMC/AFQMC 验证集上评测被动句、双重否定、换词互换与同话题几何校准。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- 质量验证（严格离线零下载 `HF_HUB_OFFLINE=1`）：
  1. 沙盒空跑：`verify_079.py --dry_run --device cpu --steps 60 --batch_size 16`，exit 0（133.7s；修复 Markdown 表头后恢复复跑 9.8s exit 0），`leaked_exact_sentences=0`、`leaked_blocklist_in_llm_train=0`、`val_train_overlap=0`。
  2. 主窗口全量 MPS 实跑：`/Users/kael/workbench/HollyShit/.venv/bin/python /Users/kael/.gemini/antigravity/brain/c4922229-f5b6-4e5a-b901-ece4521cd349/scratch/struct_pooler_verify_079/verify_079.py --out_dir /Users/kael/.gemini/antigravity/brain/c4922229-f5b6-4e5a-b901-ece4521cd349/scratch/struct_pooler_verify_079 --device mps`（Stage A/B/C 生成及向量化见 `task-107`，Stage D–F 四组 1200 步训练与盲考 `task-119` 耗时 `2747.6s`，exit 0）。
  3. 实测关键指标：
     - 数据：`LCQMC/BQ/AFQMC` 共锚点三元组 `4,800` + 隔离验证 `1,500+1,500`；`Qwen2.5-7B-Instruct` 改写 + `google/gemma-3-4b-it` 盲审（`0.60/0.40`）留下 `564` 条验证三元组（`leaked_exact=0`）。
     - 32-D `h_sub` 保真（500 未见句 / 6,850 token）：`arm3` 均值 `0.99962`（最小 `0.99043`）、`arm4` 均值 `0.99982`（最小 `0.99642`），`||W h_perp|| max <= 6.31e-6`。
     - 校验顺序与检索：`calib_same_topic > calib_unrelated` 全部通过；`z_topic` 相比 `arm0 s_pool`（LCQMC `0.7653` / AFQMC `0.6139`）升至 `arm1` `0.7844/0.6446`、`arm4` `0.7846/0.6587`。
     - `#077` 组合语义全军覆没：`arm1/arm2/arm3/arm4` 在 `z_struct` 上 `sum4` 仅为 `3/55`、`6/55`、`8/55`、`9/55`（`T1a ≤ 2/14`, `T2 ≤ 4/14`, `T4 ≤ 1/14`，`arm3 role_drift role_eff=+0.0004`），`MeanPoolMLP` 对照（`9/55`）略胜 `RolePooler`（`8/55`）。根因：`corpus_planb_50k` 种子多缺双可对调实体导致 LLM 负例退化为插删否定词、`ju_p1` 仅 `20/564` 条且模板单一，训练仍靠字袋+否定词过关。
- 交付：纯实验验证（[verify_079.py](file:///Users/kael/.gemini/antigravity/brain/c4922229-f5b6-4e5a-b901-ece4521cd349/scratch/struct_pooler_verify_079/verify_079.py)、[report_079.md](file:///Users/kael/.gemini/antigravity/brain/c4922229-f5b6-4e5a-b901-ece4521cd349/scratch/struct_pooler_verify_079/report_079.md)），零改动 `/Users/kael/workbench/HollyShit` 源码（`git status` 未新增或修改任何追踪文件），结论已归档 `kb/orthogonal_role_pooler_and_llm_quad_verification_079.md`。
