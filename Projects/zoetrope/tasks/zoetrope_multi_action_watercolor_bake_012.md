---
id: zoetrope_multi_action_watercolor_bake_012
title: Stage 4B：升级走马灯多动作灯筒烘焙、分层纸娃娃与水彩锁墨着色器
status: backlog
priority: high
tags:
- roadmap
- stage-4b
- webgl2
- watercolor
- uv-reel
session: null
---

# Stage 4B：升级走马灯多动作灯筒烘焙、分层纸娃娃与水彩锁墨着色器

## 任务目标与背景
路线图 Stage 4B（Zoetrope 2D 走马灯烘焙与水彩手绘质感升级出口）：将 3D 资产工厂的成果按需离线烘焙为超轻量纯 2D 走马灯贴图（供纯 2D 网页/小组件/2D 游戏场景与实时涂鸦工坊使用）。

### 核心目标与交付
1. **WebGL2 水彩手绘着色升级（立即去 3D 塑料味）**：将 `web/shaders.js` 中的平滑 3D 漫反射升级为**水彩阶梯晕染（Watercolor Cel-Ramp）**，并利用 `reel_aux` 的 `Part_ID` 与法线/深度跳变叠加粗细自然的手绘**锁墨外描边**。
2. **多动作灯筒批量烘焙与动作切换器**：扩展 `baker/` 接入真实 `Armature` 与 Stage 4A 动作片段，首批烘出 `走路 Walk`、`挥手 Wave`、`转圈 Twirl`、`托腮 Chin-Rest` 多条循环灯筒，在 WebGL2 播放器加入 0ms 动作切换器（同一张涂鸦画纸即时演活全部动作）。
3. **多部件分层纸娃娃深度合成**：支持将素体、发型、上衣、下装/裤裙分别烘成独立图层灯筒，按 `reel_aux` 深度/部件序实时叠层合成，实现纯 2D 层的自由换发型与上下装混搭。

备注：其中「水彩阶梯晕染 + 锁墨外描边」与「首批多动作切换」可直接在现有 Phase 1 MVP 之上优先落地，无需等待 Stage 3 全部完工。起源对话：`conversation://dcaf8740-0d87-4a14-a6a7-a41d87b40c30`；参考规范：`kb/zoetrope_uv_reel_architecture_and_mvp.md`。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1
