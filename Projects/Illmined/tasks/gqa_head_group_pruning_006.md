---
id: gqa_head_group_pruning_006
title: 维度二：Qwen3 GQA 整组注意力头物理裁剪与 KV Cache 缩减
status: completed
priority: medium
tags:
- milestone-1
- gqa-pruning
- kv-cache
session: conversation://6626c5dd-3e30-49a7-82f7-b805bbd3de9d
---

# 维度二：Qwen3 GQA 整组注意力头物理裁剪与 KV Cache 缩减

## 任务目标与背景
Milestone 1 Step 3（维度二）：在 FFN 剪枝管线基础上扩展 Qwen3 GQA 整组注意力头物理裁剪（1 KV 头 + 对应 Q 头整组移除，零侵入兼容 head_dim=128 的 q_norm/k_norm），叠加 o_proj 闭式岭回归补偿与单块局部重构，实测验证权重内存与 KV Cache 双降。设计文档：/Users/kael/.gemini/Projects/Illmined/design/2026-12-23_two_stage_structural_pruning_plan.md。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
1. **质量与功能验证（单测 + M2 Max 实机 GQA 单剪 & GQA+FFN 联合二维剪枝）**：
   - `dev` 沙盒纯 Python 语法检查与单测：`.venv/bin/python -m py_compile ...` 退出码 `0`；`.venv/bin/python -m unittest discover -s tests -v` **47/47 passed** (`0.116s`)。
   - M2 Max Metal GPU 实机验证 1（`Qwen/Qwen3-1.7B`，单独 15.2% GQA 整组头裁剪 → 4-bit 落盘重载，全程 `25.0s`）：
     - KV Cache @2K：`224.00 -> 190.00 MB`（**`-15.2%`**），权重 `-3.1%`，Prefill **`+24.8%`**（`1515.6 tok/s`），Decode **`+28.6%`**（`156.0 tok/s`）。
     - 质量：虚构盲测 **100.0% PASS（23/23，0 复读，Δ+0.0 pp）**，HellaSwag `35.00%`（**Δ+0.0 pp 零掉点**），开放生成 `Distinct-2 = 0.873`（`+1.5 pp`）、`0.0%` 复读。
   - M2 Max Metal GPU 实机验证 2（`Qwen/Qwen3-1.7B`，平滑曲线 15.2% GQA + 20% FFN 层内联合二维剪枝 → 4-bit 落盘重载，全程 `143.4s`）：
     - 物理瘦身：参数 `1.721B -> 1.456B`（**`-15.4%`**），4-bit 权重 `0.902 -> 0.763 GB`（`-15.4%`），活跃内存 `-14.1%`，KV Cache @2K `224 -> 190 MB`（**`-15.2%`**）。
     - 速度与质量：Prefill **`+37.4%`**（`1668.6 tok/s`），Decode **`+29.8%`**（`157.4 tok/s`）；开放生成 `Distinct-2 = 0.925`（`+6.7 pp`）、`Distinct-3 = 0.987`、**`0.0%` 复读**，PPL `46.41`，虚构盲测 `82.6%`（19/23，0 复读；小模型 1.7B 中层头对精确复制偏敏感，8B 冗余更高）。
2. **交付产物**：
   - 新增 [gqa_pruner.py](file:///Users/kael/workbench/Illmined/structural_pruning/gqa_pruner.py)、[test_gqa_pruning.py](file:///Users/kael/workbench/Illmined/tests/test_gqa_pruning.py)，更新 `schedules.py` / `ffn_pruner.py` / `prune_cli.py`。
   - 评测报告：`structural_pruning/outputs/eval/qwen3_1.7b_gqa15_q4_fast.md` 与 `qwen3_1.7b_gqa15_ffn20_v2_q4_fast.md`。
