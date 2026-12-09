---
title: Gemini Omni 1.2 Flash 360° 植物转盘视频切片管线实证规范
description: Gemini Omni 1.2 Flash 生成 360° 植物旋转视频并切 36 帧 WebP 图集的实证避坑指南（v1beta 强制版本、禁用中间参考图防硬切、夹角白洞传播抠图与
  uv_y_range 着色器映射）
date: '2026-11-22'
---

# Gemini Omni 1.2 Flash 360° 植物转盘视频切片管线实证规范

## 1. SDK API 版本陷阱（google-genai >= 2.30.1）
- `google-genai >= 2.30.1` 默认 `api_version='v1'`（仅列 `gemini-omni-flash-preview`，请求 `gemini-omni-1.2-flash` 返回 404）；`v1alpha` 被 `interactions.create` 拒绝（400）。
- **必须显式传入 `http_options=types.HttpOptions(api_version='v1beta', timeout=...)` 且在 `client.interactions.create(..., api_version='v1beta')` 中保持一致**，可正常工作并挂载 `files.upload`。

## 2. 防止硬切的核心铁律（零中间参考图）
- **禁止额外传多角度 `--image-reference`**（实测在 4s 带时间戳下出现 `10.40`/`18.27` 硬切，在 6s 全无时间戳下仍出现 `18.20`/`15.29` 硬切 `cut_spike_ratio=14.39x`，且模型会居中死停在 `ref_180` 图上）。
- **有效解法（Scheme 2 · 实测 `cut_spike_ratio=1.27x`）**：只传 `first_frame` + `last_frame` 两张图（例如 `0°` 与 `180°` 3s 顺时针半圈纯插值，耗时约 47s），再用 [build_video_turntable_atlas.py](file:///Users/kael/Projects/psy_garden/tools/build_video_turntable_atlas.py) 做分段等弧长（`arclength`）均匀重采样拼接（`cut_spike_ratio=1.38x`, `stitch_seam_diff=5.778`）。

## 3. 纯白视频抠图与 Godot Atlas 阴影映射
- 仅用边缘连通白底抠图会在枝叶/叶柄交叉夹角内部留下纯白封闭空洞；通过实测孔雀竹芋奶油白条纹峰值（`r_min <= 237`），采用“内部高纯白籽点（`r_min>=240 & chroma<=16, area>=3`）在 `r_min>230 & chroma<22` 传播”即可清空内部夹角白洞而不误伤浅色条纹。
- Godot `Sprite2D` 启用 `hframes=6, vframes=6` 后，着色器里的 `UV.y` 跨越整张图集 `[0, 1]`；[plant_foliage.gdshader](file:///Users/kael/Projects/psy_garden/godot/plant_foliage.gdshader) 与 [ink_shadow.gdshader](file:///Users/kael/Projects/psy_garden/godot/ink_shadow.gdshader) 需通过 `uniform vec2 uv_y_range` 归一化 `local_uv_y`，否则受影遮挡、X-Ray 透视和地面影子衰减会全部错位。
