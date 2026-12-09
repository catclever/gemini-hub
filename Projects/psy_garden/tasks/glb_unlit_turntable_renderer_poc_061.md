---
id: glb_unlit_turntable_renderer_poc_061
title: TRELLIS.2 GLB 无光照透明底 36 帧转盘渲染验证
status: completed
priority: high
tags:
- glb
- trellis2
- video36
- turntable
session: 5d790e93-04e6-43ef-b03b-bd7f64dac343
---

# TRELLIS.2 GLB 无光照透明底 36 帧转盘渲染验证

## 任务目标与背景
构建无外部依赖的 Unlit（无光照去反光）透明底 GLB 36 帧转盘渲染器原型，验证 TRELLIS.2 产出的 plant_0050 金琥 .glb 在关闭 PBR 灯光后的明暗稳定性、水彩保真度与 360° 零跳变效果，并写入 plant_0050_video36 草稿供 Botanist Studio 实旋验收。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论（Dual-Track · 2026-11-30 10:46）

### Track 1 · 质量与功能验收
- **零外部依赖 GLB Unlit 转盘渲染器**（`tools/render_glb_turntable.py`）：
  - 内置 glTF 2.0 解析（支持 `EXT_texture_webp` 与 `alphaMode == "OPAQUE"` 规范遵循）及随编 C99 透视校正双线性光栅器，支持纯 `Unlit`（`--light-strength 0.0`）与 `3x` 超采样输出 36 帧原生透明底 `atlas_36.webp`。
- **`plant_0050` 金琥（`sample_trellis2.glb`，298,359 三角面）实测**：
  - **明暗彻底锁定**：36 帧前景平均亮度 `fg_luma = 112.65 .. 116.60`（波动仅 `3.95`，标准差 `std = 1.20`），完美消除浏览器 PBR 实时灯光的旋转闪烁，均值紧贴原图 `114.63`。
  - **接缝与轮廓零跳变**：全周步进 `IoU min = 0.930, median = 0.934`（末接首 `35->00 IoU = 0.935`），步进 `L1 = 17.74 .. 19.22`，`max_white_blob = 0 px`，`rx_amp_px = 0.0`。
  - 已修复初次渲染忽略 `alphaMode == "OPAQUE"` 导致 `tex0` 60.07% 非 255 alpha 通道产生顶部花座穿透小孔的问题，并通过 `read_file` 目视确认 `plant_0050_trellis2_vs_orig.jpg`、`plant_0050_trellis2_unlit_contact_sheet.jpg`、`plant_0050_trellis2_unlit_magenta.jpg` 均无破洞与白边。
- **单元测试**：
  - `uv run --offline --with pillow --with numpy python -m unittest Tests/test_render_glb_turntable_061.py -v` -> **`Ran 1 test in 3.208s · OK`**。

### Track 2 · 交付与构建轨迹
- 新增文件：`tools/render_glb_turntable.py`、`Tests/test_render_glb_turntable_061.py`。
- 试验资产：`tools/candidates/glb_lab/sample_trellis2.glb`、`src/assets/turntable_lab/plant_0050_video36/atlas_36.webp`（709,574 bytes, `published: false` 草稿）、`metadata.json`、`video_36_contact_sheet.jpg`。
- 审阅对比图：`/Users/kael/.gemini/antigravity/brain/5d790e93-04e6-43ef-b03b-bd7f64dac343/plant_0050_trellis2_vs_orig.jpg`、`plant_0050_trellis2_unlit_contact_sheet.jpg`、`plant_0050_trellis2_unlit_magenta.jpg`。
