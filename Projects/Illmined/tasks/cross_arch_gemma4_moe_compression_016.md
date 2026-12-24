---
id: cross_arch_gemma4_moe_compression_016
title: Milestone 3：跨架构扩展实战（Gemma-4-E4B / MoE 专家稀疏压缩）
status: completed
priority: medium
tags:
- milestone-3
- gemma4
- moe
- cross-arch
session: conversation://ccb0a64c-729d-46a5-9111-de07485e5be3
---

# Milestone 3：跨架构扩展实战（Gemma-4-E4B / MoE 专家稀疏压缩）

## 任务目标与背景
Milestone 3 探索方向 3：跨架构与新模型实战——将 Illmined 沉淀的严格五维评测、ABBA 配对测速、结构化剪枝与无损投机工具链迁移至本地已缓存的异构/新架构模型（如 `google/gemma-4-E4B-it`）或 MoE 专家稀疏/裁剪场景，验证跨模型泛化性与端侧收益边界。
参考知识库：kb/qwen3_structural_pruning_laws.md、kb/mlx_qmm_l6_cliff_and_pld_optimal_defaults.md、kb/asymmetric_sparsity_architecture.md。
交接备注：来自会话 6626c5dd-3e30-49a7-82f7-b805bbd3de9d 讨论立项，尚未启动。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论（双轨验收）
- **质量与实证**：
  1. `google/gemma-4-E4B-it`（本地 `$HF_HOME` 15 GB，Q4 g64 文本主干 `3.910 GB`）完成 `T(L)` 并行验证曲线探针，复现 MLX 4-bit `L=5 (38.52ms) → L=6 (67.81ms, +76.0%)` `qmm` 内核断崖；
  2. 修复 `self_speculative/engine.py` 对非 Qwen3 架构的 `model(inputs, cache=cache)` 原生委托、`strict=False` 加载与 `RotatingKVCache.trim(n)` 环形缓冲污染 Bug，Stage A ABBA 终测（`abba_pld_gemma4_e4b_q4_n4_k4.md`）达 Overall median **`1.172×`**、High-Reuse mean **`1.292×`**（`code_refactor` **`96.09 tok/s`, `1.533×`**）、Verify **`PASS`（4/6 EXACT, 2/6 BF16_TIE, 0 FAIL）**；
  3. 新增 `structural_pruning/gemma4_ffn_pruner.py`（支持 GeGLU、PLE、18 层 KV 共享、强制 BOS pos-0），34/34 层 Residual Putri Ridge 全线 ACCEPT（MSE 降 `+60.5%~+82.0%`）；BOS 正确 5D 评测：权重 `3.910 → 3.481 GB (-11.0%)`，PPL `127.753 → 157.415`，HellaSwag-500 `56.00% → 43.40%`，ICL Dev `100.0% (23/23)` / Holdout `100.0% (21/21)`，Loop `0.0%`；
  4. 同会话配对测速（`gemma4_e4b_ffn25_speed_pld.json`）：Prefill **`+5.39%` (`1.054×`)**、Decode **`+2.80%` (`1.028×`)**，剪枝模型叠加 PLD 校验 `PASS`（4/6 `EXACT`, 2/6 `BF16_TIE`, 0 `FAIL`）。
- **交付留痕**：
  - 代码改动：`self_speculative/engine.py`、`structural_pruning/gemma4_ffn_pruner.py`；
  - 报告产物：`self_speculative/outputs/benchmark/abba_pld_gemma4_e4b_q4_n4_k4.md`、`structural_pruning/outputs/gemma4_e4b/gemma4_e4b_ffn25_speed_pld.json`、`structural_pruning/outputs/gemma4_e4b/pld_abba/abba_pld_gemma4_e4b_ffn25_q4_n4_k4.md`；
  - 知识沉淀：`kb/gemma4_e4b_cross_arch_findings.md`；
  - 注：本次未执行 `git commit/push`；原生 MoE 权重本地暂无，未纳入本轮。
