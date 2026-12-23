---
id: garment_overhaul_p3_cleanup_and_kb_056
title: 服装重构 P3：旧补丁代码退役、规范文档同步与防坑公墓归档
status: backlog
priority: medium
tags:
- garment-overhaul
- p3-cleanup
- kb-update
- graveyard
session: null
---

# 服装重构 P3：旧补丁代码退役、规范文档同步与防坑公墓归档

## 任务目标与背景
服装变形重构 P3（旧补丁退役、知识库与防坑公墓更新）：
1. 按重构方案 V3 第 5 节彻底退役已失效的过渡补丁代码（24×9 代理笼 + IDW 回映射、Step 5 夹缝投影、坐姿前半球上推掩码、膝面桥、站姿裙摆椭球与手部避裙 IK 等），并更新对应退役单测或由新质量指标门禁接管（所有断言变更须经明确记录与核准）。
2. 更新 KB 架构规范文档（`zoetrope_live_xpbd_...` / `zoetrope_live_gbuffer_...` 等），并将「9 层互不知情启发式变形器叠加引发越修越炸」归档入 `kb/graveyard/` 防坑公墓。
3. 跑通全量 Python/Node 单测 + 终版视觉回归矩阵对比图并交付验收；完成后解锁 `#048`（单图提取 3D 姿态闭环）。
前置依赖：`garment_overhaul_p2_constrained_xpbd`。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1
