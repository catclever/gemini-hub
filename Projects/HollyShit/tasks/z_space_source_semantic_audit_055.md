---
id: z_space_source_semantic_audit_055
title: z_space_source_semantic_audit
status: completed
priority: medium
tags: []
session: ce5e032f-64e2-4311-974a-55cddb715c0d
---

# z_space_source_semantic_audit

## 任务目标与背景
评估 z 空间来源：Phase 1 TinyCharEncoder（basencoder_step_115000/student.pt）的蒸馏方式（teacher、蒸馏目标是 token 级还是句级、投影头），以及 z 管线（final_ln → normalize → top-32 PCA subspace_proj → 32 阶勒让德）在哪一步丢失了语义。实测：PCA 方差谱、top-32 vs 992 补空间的字符身份含量、多种表示下相邻句 vs 随机句（控制字重叠）与跨语言/同义句检索。只分析不改仓库代码。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1
