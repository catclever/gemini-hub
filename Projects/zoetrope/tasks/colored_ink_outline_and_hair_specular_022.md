---
id: colored_ink_outline_and_hair_specular_022
title: 清透手绘着色器精修：彩色锁墨线、发丝天使光环与矢量线稿通道
status: completed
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

## 验证结论（并入 #023 同步交付 · 待公主体验确认）
- **质量与功能验证**：
  - 在唯一共享着色器 `web/shaders.js` 中完成：① Albedo-tinted 彩色锁墨线（`computeColoredInkColor`, `u_coloredInk`，保留连续皮肤 `Part_ID 1/3/4/5` 归组防锯齿、禁用原始法线/AO Sobel、屏幕空间自适应线宽）；② `HAIR (matId=17)` 双层动态发丝天使光环（`computeHairSpecularHalo`, `u_hairHaloStrength`）；③ 屏幕空间水彩纸纹（`getScreenGrainUv`, `u_stageSize`）与可选矢量线稿通道预留（`u_lineartStrength` / Manifest v3 `lineart_atlas`）。
  - 回归验证：`Tests/test_unified_workbench_023.py`（**12/12 passed, 0.414s**，严守 8-sampler 上限与 0 `TEXTURE8`）+ 实机浏览器 `http://127.0.0.1:18090/` 验收小安银发与公主灰紫发天使光环及彩色细墨线清晰生效、0 控制台错误。
- **交付产物**：`web/{shaders.js,player.js,index.html}`、`Tests/test_unified_workbench_023.py`、知识库 `kb/zoetrope_unified_640p_workbench_and_face_roi_spec.md`。
