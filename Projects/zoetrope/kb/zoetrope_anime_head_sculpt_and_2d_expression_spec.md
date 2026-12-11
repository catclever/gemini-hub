---
title: Zoetrope 同拓扑动漫头模微雕与独立 2D 动态五官表情规范 (#018)
description: '归档 #018 同拓扑 26 项 MPFB2 动漫头模微雕、TEXTURE7 零溢出 2D 动态五官叠层方案及 288×288 画质瓶颈（供主工作台整合升级任务承接）。'
date: '2026-12-11'
---

# Zoetrope 同拓扑动漫头模微雕与独立 2D 动态五官表情规范 (#018)

- **生效日期**：2026-12-11
- **适用模块**：`mannequins/{body_presets.json,build_mannequins.py}`、`web/{layered.html,layered_player.js}`、`Tests/{test_mannequins.py,test_anime_expressions.py}`

---

## 1. 同拓扑动漫头模微雕 (`mannequins/body_presets.json` · `anime_head_sculpt`)
- 在 `TargetService.bake_targets(basemesh)` 前对 `xiaoan_full` 与 `kaelina_curvy` 统一叠加 **26 项 MPFB2 面部靶点**（放大眼裂高度 `eye-height{1,2,3}-incr` 与尺度 `eye-scale-incr`、消除眼袋 `eye-bag-decr`、收缩软化鼻梁鼻翼 `nose-*`、收小厚唇与法令纹 `mouth-*`、收敛颧骨与下颌 `cheek/chin-*`），并在接地与骨骼吸附前调用 `_apply_anime_lip_seam_softening` 轻微柔化 `inner_mouth` / 唇缝（`112` 顶点，`~1.0mm`）及 `eye_socket` 边界（`52` 顶点，`~0.32mm`）。
- **零破坏不变量**：严格保持 `13,380` 顶点、`13,378` 面、`face_topology_sha256`、`uv_sha256`、`hair_slot` / `headwear_slot` 世界坐标及颅顶轮廓 `0.0000 mm` 偏差。

## 2. 零溢出 `TEXTURE7` (`u_marksTex`) 2D 动态表情叠层 (`web/layered_player.js`)
- **严格 `<= 8` 纹理单元（禁止 `TEXTURE8`）**：复用 `LAYER_PASS_HD_FRAG_SRC` 中原本闲置的 `TEXTURE7`（`u_marksTex`），**仅在绘制 `layer.id === "body_base"` 且启用动态表情时**绑定 `1024×1024` `Canvas2D` 表情纹理（`gl.LINEAR` + `gl.CLAMP_TO_EDGE` + `UNPACK_PREMULTIPLY_ALPHA_WEBGL = false`），其余 12 层仍绑定 `dummyTransparentTex`；采样走 Seam-Aware `textureGrad(...)`。
- **防过暗/防烟熏脸守卫**：在 `u_isBodyBase > 0.5` 分支中先将 `exprLin` 叠入 `albedo`，并对高亮度眼白/眼神光（`exprAlpha > 0.5 && exprLum > 0.85` 线性空间阈值，区分瓷白皮肤 `0.835`）做光亮保留；同时 `computeCleanInkContour` 继续跳过 `body_base` 内部法线/深度 Sobel。
- **支持功能**：3 帧自动眨眼（`computeBlinkFrame`）、基于舞台指针的限幅瞳孔平滑追随（`computeGazeOffset`，锚定真实眼裂透视中心 `(0.0417, 0.4107)` / `(0.1213, 0.4107)`）、4 档预设（`neutral` / `smile` / `surprised` / `shy`）及 `faceZoom` 特写开关。

## 3. 实测画质瓶颈与后续演进（供新整合任务承接）
- `xiaoan_wardrobe_16` 当前单格分辨率为 `288×288`（放大 `3.2x` 面部特写会出现锯齿颗粒），且 `hm08` 眼眶在 `1024×1024` 纹理中虹膜半径仅 `~3.7px`；当前五官仍由 JS Canvas2D 几何原语绘制，且尚未并入 `#020` 统一的主工作台 `/`（`web/index.html` + `web/player.js`）。
- 下一步整合任务需：① 清理收拢工作台入口；② 将动态 2D 表情叠层合入主工作台 `/`（兼顾 `#013` `TEXTURE7` 印章复用不冲突）；③ 升级至 `640×640` 灯筒或半身特写机位，并将五官与皮肤/服饰替换为美术级精绘 Sprite / `2048×2048` 图包（同步接入公主 `kaelina_curvy`）。
