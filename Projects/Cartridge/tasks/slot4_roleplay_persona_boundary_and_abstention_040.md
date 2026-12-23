---
id: slot4_roleplay_persona_boundary_and_abstention_040
title: 角色扮演视角边界：默认客观旁白约定与越界“不知道”策略
status: backlog
priority: medium
tags:
- slot4
- roleplay
- persona
session: null
---

# 角色扮演视角边界：默认客观旁白约定与越界“不知道”策略

## 任务目标与背景
来自 90 次小王子全量评测（eval_v1_little_prince_results.json）的后续优化项：
1. 当前运行时（player.py / bundle_io.py / manifest.json）已默认 concept_persona=None（客观旁白视角），通用书本问答与评测应保持默认 None；
2. 当用户主动开启角色扮演（如 /concepts persona 小王子 或 飞行员）并问到“只有另一角色才知道的情节”时，Slot 4 正确屏蔽了客观卡（0/6 泄漏），但 8B 底模会顺畅胡编错误情节（且 17%–33% 回答带“这是一部充满隐喻的童话”书评壳）；
3. 待 Slot 3 三观病因排查完毕后，评估是否需要为角色扮演模式补齐“超出当前角色视角时的诚实不知道/轻边界”策略。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1
