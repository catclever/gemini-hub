---
id: secondary_cloth_and_hair_spring_physics_019
title: 发尾、狐尾与裙摆二级惯性物理循环烘焙
status: backlog
priority: medium
tags:
- physics
- cloth
- animation
- baker
session: null
---

# 发尾、狐尾与裙摆二级惯性物理循环烘焙

## 任务目标与背景
利用 `#009` 已预刷的 `hair_swing`、`tail_swing` 与 `CLOTH` 顶点组，在离线灯筒烘焙前执行 2 周期惯性物理/布料预热，并通过首尾循环混合保证无缝闭环：\n1. **发尾与狐尾弹簧滞后**：走路、转圈、歪头时发梢与蓬松狐尾带 2–3 帧延迟惯性轻晃；\n2. **裙摆与斗篷真实布料飘动**：配合 12 FPS 一拍二绘本节拍，强化动画生命力。\n\n起源对话：`conversation://98eb6dab-9429-4bf9-8b77-070f0ae860cf`。前置依赖：`#009`、`#012`。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1
