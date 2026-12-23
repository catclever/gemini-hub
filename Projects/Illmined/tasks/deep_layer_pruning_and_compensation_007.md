---
id: deep_layer_pruning_and_compensation_007
title: 维度三：深层冗余层裁剪与 Prune&Comp 幅值断层补偿
status: completed
priority: medium
tags:
- milestone-1
- layer-pruning
session: conversation://6626c5dd-3e30-49a7-82f7-b805bbd3de9d
---

# 维度三：深层冗余层裁剪与 Prune&Comp 幅值断层补偿

## 任务目标与背景
Milestone 1 Step 4（维度三）：基于 Block Influence（层间表征余弦相似度）筛选中深层 2~4 个最冗余层（严格保护浅层、中层 ICL 核心与末两层），物理删层后叠加 Prune&Comp 离线权重幅值断层补偿与邻接块局部重构，完成 FFN + GQA + 层深三维合体并在 Qwen3-1.7B 冒烟验收。设计文档：/Users/kael/.gemini/Projects/Illmined/design/2026-12-23_two_stage_structural_pruning_plan.md。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
1. **质量与功能验证（单测 + M2 Max 实机单维删层 & 全三维合体冒烟）**：
   - `dev` 沙盒纯 Python 语法检查与单测：`.venv/bin/python -m py_compile ...` 退出码 `0`；`.venv/bin/python -m unittest discover -s tests -v` **58/58 passed** (`0.121s`)。
   - M2 Max Metal GPU 实机验证 1（`Qwen/Qwen3-1.7B`，单独删 2 个深层冗余层 `orig=[25, 24]` + `Prune&Comp` 幅值补偿 + 邻接块局部重构 → 4-bit 落盘重载，全程 `48.3s`）：
     - 瘦身与提速：层数 `28 -> 26`，参数 `-5.9%`，KV Cache `-7.1%`（`224 -> 208 MB`），Prefill **`+25.5%`**（`1524.3 tok/s`），Decode **`+44.1%`**（`174.7 tok/s`）。
     - 质量：虚构盲测 **95.7% PASS（22/23，0 复读）**，HellaSwag **`40.00%`（`+5.0 pp` 反超原版）**，开放生成 `Distinct-2 = 0.852`（Δ`-0.7 pp`）、`0.0%` 复读。
   - M2 Max Metal GPU 实机验证 2（`Qwen/Qwen3-1.7B`，全三维合体：`删 2 层 + 10% GQA + 15% FFN` → 4-bit 落盘重载，全程 `194.0s`）：
     - 物理瘦身：层数 `28 -> 26`，KV 头总数 `224 -> 187`（**KV Cache `-16.5%`**），参数 `1.721B -> 1.440B`（**`-16.3%`**），4-bit 权重 `0.902 -> 0.755 GB`（`-16.3%`），活跃内存 `-15.0%`，`strict=True` 无损重载。
     - 质量与速度：虚构盲测 **95.7% PASS（22/23，0 复读）**，开放生成 `0.0%` 复读，Prefill **`+40.5%`**（`1706.4 tok/s`），Decode **`+34.1%`**（`162.6 tok/s`）。
2. **交付产物**：
   - 新增 [layer_pruner.py](file:///Users/kael/workbench/Illmined/structural_pruning/layer_pruner.py)、[test_layer_pruning.py](file:///Users/kael/workbench/Illmined/tests/test_layer_pruning.py)，更新 `prune_cli.py` 与 `__init__.py`。
   - 评测报告：`structural_pruning/outputs/eval/qwen3_1.7b_drop2l_q4_fast.md` 与 `qwen3_1.7b_3d_drop2_gqa10_ffn15_q4_fast.md`。
