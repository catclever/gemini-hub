---
id: colored_ink_outline_and_hair_specular_022
title: 清透手绘着色器精修：彩色锁墨线、发丝天使光环与矢量线稿通道
status: active
priority: high
tags:
- shader
- webgl2
- watercolor
- cel-shading
session: conversation://b244d413-f925-4171-8680-a5a2b4349d01
---

# 清透手绘着色器精修：彩色锁墨线、发丝天使光环与矢量线稿通道

## 任务目标与背景
针对 WebGL2 水彩/赛璐璐着色器的“清透手绘插画感”专项精修（低投入、立竿见影）：\n1. **彩色锁墨线（Colored Ink Outline）**：替代全图统一的深褐/黑灰描边，改为按局部材质底色自适应调制墨线色（`albedoLin * 0.45` 微偏暖棕/暗紫：皮肤边暖棕红、白裙边浅灰蓝、绿裙边深墨绿、银发边浅紫灰），显著提升画面清透度与高级感。\n2. **发丝天使光环（Anime Hair Specular Band）**：为 `MATERIAL_IDS["HAIR"] (17)` 增加沿发丝走向的二次元折线高光带，增强银白短发与灰紫长发的通透光泽。\n3. **离线矢量线层预留（Blender Grease Pencil Line Art）**：在 `reel.json` 规范与着色器中预留可选的抗锯齿矢量线稿叠加通道，支持未来旗舰动作灯筒的真·钢笔压感粗细变化。\n\n起源对话：`conversation://98eb6dab-9429-4bf9-8b77-070f0ae860cf`。参考：`kb/zoetrope_stage4_actions_watercolor_and_three_layer_spec.md`。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1
