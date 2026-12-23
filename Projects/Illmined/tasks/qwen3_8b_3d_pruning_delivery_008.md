---
id: qwen3_8b_3d_pruning_delivery_008
title: Qwen3-8B 正式三维真剪枝、4-bit 落盘与五维评测报告
status: completed
priority: high
tags:
- milestone-1
- qwen3-8b
- benchmark
session: conversation://6626c5dd-3e30-49a7-82f7-b805bbd3de9d
---

# Qwen3-8B 正式三维真剪枝、4-bit 落盘与五维评测报告

## 任务目标与背景
Milestone 1 Step 5：基于已打通的三维真剪枝引擎，对本地 Qwen/Qwen3-8B 执行正式三维剪枝与单层局部重构（目标物理参数量从 8.2B 压至 ~5.5B-6.0B，导出原生 4-bit 瘦身成品），跑完五维评测与多篇虚构盲测，产出完整对比报告并沉淀 KB。设计文档：/Users/kael/.gemini/Projects/Illmined/design/2026-12-23_two_stage_structural_pruning_plan.md。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## Qwen3-8B 第一轮严格帕累托实测记录（500 题 HellaSwag + 16K PPL + 3 Dev/3 Holdout ICL + 5 轮 ABBA 配对测速）
完整报告：`structural_pruning/outputs/eval/rigorous_8b/qwen3_8b_pareto_summary.md`
- **`Qwen3-8B` Q4 g64（基线）**：`4.291 GB` / `KV 288 MB` / `PPL 11.809` / `HellaSwag-500 56.60%` / `ICL Dev 95.7%` / `Holdout 100.0%` / `0/6` 复读。
- **`Qwen3-8B` Q3 g32**：`3.815 GB (-11.1%)` / `PPL 14.111` / `HellaSwag 54.20%` / `Holdout 100.0%` / `0/6` 复读 / ABBA Prefill **`-9.8%`** / Decode **`-5.7%`**（更慢）。
- **`Qwen3-8B` Q3 g64**：`3.338 GB (-22.2%)` / `PPL 15.666` / `HellaSwag 55.60%` / `Holdout 100.0%` / `1/6` 复读 / ABBA Prefill **`-2.6%`** / Decode **`-0.6%`**（无提速）。
- **`FFN 25% sensitivity` Q4**：`6.832B (-16.6%)` / `3.579 GB` / `PPL 24.853` / `HellaSwag 46.80%` / `ICL Dev 100.0%` / `Holdout 100.0%` / `1/6` 复读 / ABBA Prefill **`+21.4%`** / Decode **`+13.2%`**。
- **`3D (Drop3L+GQA12+FFN20 sens)` Q4**：`6.448B (-21.3%)` / `3.378 GB` / `KV 232 MB (-19.4%)` / `PPL 36.814` / `HellaSwag 47.20%` / `Holdout 90.5%` / `5/6` 复读 / ABBA Prefill **`+30.2%`** / Decode **`+20.1%`**。
- **关键根因诊断**：`profile_qwen3_ffn_sensitivity` 用 `y_rms` 做层间归一化时，被 `Qwen3-8B` 浅层（`L00–L04, L06, L16`）与末两层（`L34–L35`）的超大激活异常值拉高分母，导致这 9 个核心层全被打到 `-45%` 封顶（`12288->6784`）；且 `3D` 连续删掉了相邻的 `L30, L31, L32`。

## 验证结论

### 1. 质量验证（Quality Verification）
- **单测与 Metal 集成回归**（复用 `dev` + live GPU 验收记录）：
  - `uv run --no-sync pytest -q`：**`76 passed in 1.670s`**（含 `tests/test_mlx_integration.py` 真实 Apple Silicon Metal GPU 端到端测试）。
- **核心算法修复验证（`y_rms` 离群值归一化陷阱 + 浅/末层护栏 + `max_consecutive_drops=2`）**：
  - `Qwen/Qwen3-8B` `FFN 25%`（`6.832B` 参数，Weight `3.579 GB`，`-16.6%`）在完全相同的压缩率下，修复前 `sens v1`（`L00-L04`/`L34-L35` 被误剪 `-45%`）WikiText-2 16K PPL 为 `24.853`；修复后 `sens v2`（`median_t(||h_mid||_2)` + 浅/末层 `<=10%` 护栏，`L00=12288, L01-04/L34-35=11072`）PPL 降至 **`20.329`（-4.52）**。
- **严格 5D 评测与同进程 5-trial ABBA 配对测速证据**（报告：[qwen3_8b_pareto_summary_v2.md](file:///Users/kael/workbench/Illmined/structural_pruning/outputs/eval/rigorous_8b/qwen3_8b_pareto_summary_v2.md)、[paired_8b_ffn25_sens_v2_q4.md](file:///Users/kael/workbench/Illmined/structural_pruning/outputs/eval/rigorous_8b/paired_8b_ffn25_sens_v2_q4.md)）：
  - `Q4 g64 Baseline` (`8.191B`, `4.291 GB`, `KV 288 MB`): PPL `11.809`, HellaSwag-500 `56.60%`, ICL Dev `95.7%`, Holdout `100.0%`, Loops `0/6`.
  - `Q3 g32` (`8.191B`, `3.815 GB`): PPL `14.111`, HellaSwag `54.20%`, Holdout `100.0%`, Loops `0/6`, Paired Prefill `-9.8%`, Decode `-5.7%`.
  - `Q3 g64` (`8.191B`, `3.338 GB`): PPL `15.666`, HellaSwag `55.60%`, Holdout `100.0%`, Loops `1/6`, Paired Prefill `-2.6%`, Decode `-0.6%`.
  - **`FFN 25% sens v2` (`6.832B`, `3.579 GB`)**: PPL `20.329`, HellaSwag `47.20%`, ICL Dev `95.7%`, Holdout `90.5%` (PASS, 0 ICL loops), Open-Gen Loops `1/6`, Paired Prefill **`+18.5%`** (`323.3 vs 267.7 tok/s`), Paired Decode **`+12.4%`** (`52.3 vs 46.5 tok/s`, IQR `0.031x`, 5/5 trials faster).
  - `3D (Drop3L+GQA12+FFN20 sens v1)` (`6.448B`, `3.378 GB`, `KV 232 MB -19.4%`): PPL `36.814`, HellaSwag `47.20%`, ICL Dev `82.6%`, Holdout `90.5%`, Loops `5/6`, Paired Prefill `+30.2%`, Decode `+20.1%`.

### 2. 交付追踪（Delivery Trace）
- **本地 Git 提交**：`dde9549` on `main`（继 `8754426` 后第 2 笔本地提交，`9 files changed, 1194 insertions(+), 88 deletions(-)`，按指令未 `git push`）。
- **知识沉淀**：已通过 `knowledge-manager` MCP 录入 `kb/qwen3_8b_pruning_empirical_verdict.md`。
- **独立产物**：`structural_pruning/outputs/pruned/qwen3_8b_ffn25_sens_v2_q4/`（4-bit 独立剪枝权重目录，gitignored）。

### 3. 验收关单（2026-12-23）
- 用户确认将 `3D v1`（`sens v1` + 连续删层 `L30–L32` + training-free 硬叠三维）及「无恢复训练的激进 3D 联合剪枝」边界沉淀至负向知识库 [graveyard/training_free_aggressive_3d_pruning_boundary.md](file:///Users/kael/.gemini/Projects/Illmined/kb/graveyard/training_free_aggressive_3d_pruning_boundary.md)，同时注明 `sens v2 + max_consecutive_drops=2 + 恢复蒸馏/QLoRA` 仍属未证伪边界。
- 里程碑一 `#008` 正式验收完成，本地代码提交 `8754426` + `dde9549`（未推送远端）。
