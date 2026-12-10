---
id: garment_state_transitions_and_layering_014
title: 衣着状态变化原研：多部件分层穿脱、半褪变形与优先验证
status: backlog
priority: high
tags:
- research
- paper-doll
- xiaoan-handoff
session: null
---

# 衣着状态变化原研：多部件分层穿脱、半褪变形与优先验证

## 任务目标与背景
Origin: Cross-project architecture design from xiaoan-tamagotchi V3 (companion avatar garment state transitions).

面向多部件分层纸娃娃的「衣着状态变化（完整穿着 → 半褪/滑落 → 脱除）」专项研究与优先落地（衔接 #009 模块化 3D 部件库、#010 图纸展平管线与 #012 分层纸娃娃）：
1. **无需从头训练专用服装生成模型**：常规廓形复用标准 3D 部件 + 2D 画纸换皮，异形单品复用开源单图转 3D + 重展 UV（沿用 #009/#010 结论）；
2. **衣着形态变化机制原研**：对比并选型实现 `worn -> half_off / slipped -> removed` 穿脱与半褪变形的最优方案（如 Blender Shape Keys 形态键 / 布料 Pin Group 切换 / 少量关键状态变体网格 + UV 灯筒复用），兼顾防皮肤穿模遮挡掩码与布料自然垂坠；
3. **优先验证闭环**：在完整多动作烘焙前，优先跑通单套待机动作下的「分层独立脱衣 + 半褪状态切换」最小原型，为下游小安分身等纸娃娃应用提供无缝接入能力。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

### 补充架构约束（2026-12-10 拍板）：内衣层支持肩带滑落 / 半褪 / 脱除
- 本任务的 `worn -> strap_slipped / half_off -> removed` 状态迁移同时覆盖 **Layer 1 贴身内衣 3D 薄壳部件**（如上装肩带滑落、胸衣/底裤半褪变形与完全脱除），与 `#013` 内衣战损/湿水半透正交叠加。

- **动态解开 `body_occlusion_mask` 与内衬可见性**：当衣服/内衣切换至 `strap_slipped / half_off` 状态时，需同步放开原本被肩带或腰头覆盖区域的皮肤遮挡掩码（`body_occlusion_mask`），使底层 `Layer 0` 完整皮肤与伤痕自然露出，并确保翻折后的部件内衬不穿帮。
