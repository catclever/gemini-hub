---
id: glb_440px_hd_atlas_and_retina_studio_canvas_063
title: 升级 plant_0050 为 440px 高清图集并适配 Studio Retina 预览画布
status: completed
priority: medium
tags:
- glb
- hd
- retina
- studio
- turntable
session: 5d790e93-04e6-43ef-b03b-bd7f64dac343
---

# 升级 plant_0050 为 440px 高清图集并适配 Studio Retina 预览画布

## 变更概述
将 `plant_0050`（金琥）GLB 36 帧转盘图集升级至甜点高清分辨率 `--cell-size 440 --ssaa 2`（`2640×2640` RGBA WebP，Studio HBAO 光照，`published: false` 草稿），并同步升级 Botanist Studio 预览画布为原生 Retina (`devicePixelRatio`) 高清渲染：

- **Botanist Studio Retina 画布适配**（[botanist_studio.py](file:///Users/kael/Projects/psy_garden/tools/botanist_studio.py)）：
  - `<canvas id="v36Canvas">` 固定 CSS `260×260`，在 `drawVideo36Frame()` 中按 `Math.min(window.devicePixelRatio || 1, 3)` 动态缩放到最高 `780×780` 物理像素并开启 `imageSmoothingQuality = 'high'`，保持原有锚点红点与占地椭圆叠加坐标不变。
- **`440px` 高清 GLB 36F 渲染与对比**（[atlas_36.webp](file:///Users/kael/Projects/psy_garden/src/assets/turntable_lab/plant_0050_video36/atlas_36.webp)）：
  - 通过 [render_glb_turntable.py](file:///Users/kael/Projects/psy_garden/tools/render_glb_turntable.py) 以 `--cell-size 440 --ssaa 2 --shading studio --pitch 18` 重新渲染，产出 `2640×2640` 图集（单帧 `440×440`，`crown_h=372.0`，`root_anchor_px=[220.0, 424.0]`，`webp_bytes=2,289,618`）。

## 验证结论
- **语法与格式检查**：`python3 -m py_compile tools/botanist_studio.py` 通过（退出码 0）。
- **440px 36F 指标实测 (`plant_0050`)**：图集尺寸 `(2640, 2640)`，`fg_luma: min=98.61, max=102.49, std=1.224`（零闪烁），`IoU: min=0.924, median=0.930, 35->00=0.934`，`max_white_px=0`，体积 `2.18 MiB`（`2,289,618 bytes`）。
- **视觉对比验收**：已审阅 [plant_0050_trellis2_220_vs_440.jpg](file:///Users/kael/.gemini/antigravity/brain/5d790e93-04e6-43ef-b03b-bd7f64dac343/plant_0050_trellis2_220_vs_440.jpg)，2× 局部放大下刺针边缘、顶花瓣层次与棱柱高光明显锐于原 `220px` 放大结果。
- **PVE 同步与服务重启**：已执行 `mutagen sync flush psy-garden` 并重启 `[psy_garden] env`；`curl -sSf http://127.0.0.1:18087/ | grep -c devicePixelRatio` 返回 `1`，PVE 端 `atlas_36.webp`（`2.2M`）已就绪。

## 验证结论
- [x] 核心逻辑已实现并通过验证
