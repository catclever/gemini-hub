---
id: model_a_dynamic_operators_dataset_002
title: 补齐 Model A 动态演化算子 (<|A_INJECT|> 反应与 <|A_AUDIT|> 检定) 数据与训练
status: backlog
priority: medium
tags:
- scheme-b
- model-a
- dataset
session: null
---

# 补齐 Model A 动态演化算子 (<|A_INJECT|> 反应与 <|A_AUDIT|> 检定) 数据与训练

## 任务目标与背景
在 `tools/build_atom_construction_dataset.rb` 与 `generators/` 已覆盖 `<|A_SKELETON|>`、`<|A_EXPAND|>`、`<|A_INFILL|>` 静态原子构建的基础上，补齐物理世界动态演化双算子数据集生成与 LoRA 评测：

1. `<|A_INJECT|>`：处理物理交互介入后的因果连锁反应（添加/擦除/碰撞导致的原子状态增量转移）。
2. `<|A_AUDIT|>`：物理守恒与空间/时间一致性自检算子（发现违背世界铁律的状态冲突并定位修正）。
3. 形成包含静态构建 + 动态演化 + 一致性检定的完整 `Model A` 训练集与离线评测集。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1
