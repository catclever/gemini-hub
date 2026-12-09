---
date: 2026-05-29
migrated_at: 2026-11-11
status: tentative
title: 动态稀疏大模型自愈蒸馏 (Alignment Distillation) 暂定方案
---

# 动态稀疏大模型自愈蒸馏 (Alignment Distillation) 暂定方案

*(迁移归档自工作区旧版 `.agent/implementation_plan.md`)*

## 目标
通过极轻量级的 Teacher-Student 知识蒸馏，让经过聚类洗牌并在深层渐进式丢弃（10%–70%）的稀疏模型重新学习缩放幸存权重，恢复长文本连贯生成能力。

## 暂定架构设想
1. **Teacher**：原版 `Qwen3-8B`（`eval` 模式，全部冻结）。
2. **Student**：聚类重排后的稀疏化 `Qwen3-8B`（仅解冻第 10–35 层被稀疏化的 MLP 投影权重，其余 Attention / LayerNorm 全部冻结）。
3. **训练目标**：Logits KL 散度对齐 Teacher 分布，使用 MLX `AdamW`（如 `lr=1e-5`）微调幸存通道缩放。

## 待决问题
- 蒸馏校准语料选型（开源百科 vs 本地长文/代码混合语料）。
- 与任务自适应稀疏曲线（保留中层 vs 裁剪高层）结合后的免训练收益对比。
