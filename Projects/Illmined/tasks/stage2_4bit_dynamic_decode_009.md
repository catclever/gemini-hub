---
id: stage2_4bit_dynamic_decode_009
title: Milestone 2 二级火箭：4-bit 瘦身模型叠加在线动态稀疏/自投机解码
status: active
priority: low
tags:
- milestone-2
- 4bit
- dynamic-sparsity
session: conversation://6626c5dd-3e30-49a7-82f7-b805bbd3de9d
---

# Milestone 2 二级火箭：4-bit 瘦身模型叠加在线动态稀疏/自投机解码

## 任务目标与背景
Milestone 2（二级火箭）：在 Milestone 1 产出的 Qwen3 4-bit 物理瘦身模型基础上，实现在线 Decode 阶段原地 4-bit 动态稀疏（基于 mx.gather_qmm + SVDP 低秩门控，零额外内存）或无损稀疏自投机加速模式，并完成五维评测验证。设计文档：/Users/kael/.gemini/Projects/Illmined/design/2026-12-23_two_stage_structural_pruning_plan.md。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## Milestone 2 细化架构（2026-12-23，已通过 `kb_audit`）
- **设计文档**：[2026-12-23_stage2_self_speculative_decode_plan.md](file:///Users/kael/.gemini/Projects/Illmined/design/2026-12-23_stage2_self_speculative_decode_plan.md)
- **核心路线**：零额外权重、零额外 KV Cache、100% 数学无损的 **细粒度块跳过自投机解码（Granular Attn/MLP Block-Skip Self-Speculative Decoding）**。
- **四步拆解**：
  1. Step 1：真机物理可行性探针（`skip_spec.py` + `verifier.py` + 最小 `engine.py`，实测 M2 Max $\beta(K)$ / $c_{\text{draft}}$ / $\alpha$ Go/No-Go 门禁）
  2. Step 2：共享 `KVCache` 事务回滚引擎 + 置信度早停门控 + Greedy Bit-Identical & Sampling 拒绝采样无损保证
  3. Step 3：离线延迟画像与吞吐最大化坐标搜索校准器（`calibrator.py`）
  4. Step 4：5-trial ABBA 严格横向对照（原版 Q4 vs 自投机 vs 外部小草稿 `1.7B->8B` vs 二级火箭叠加）
