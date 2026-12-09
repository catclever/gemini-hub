---
id: glb_studio_ao_camera_rig_lighting_062
title: GLB 转盘升级相机绑定 Studio PBR 与 8 向 HBAO 光照消除平淡发虚
status: completed
priority: high
tags:
- 3d
- glb
- lighting
- hbao
- turntable
session: 5d790e93-04e6-43ef-b03b-bd7f64dac343
---

# GLB 转盘升级相机绑定 Studio PBR 与 8 向 HBAO 光照消除平淡发虚

## 变更概述
升级 `tools/render_glb_turntable.py` 解决 TRELLIS.2 GLB 在纯 Unlit 模式下棱沟平淡、反差偏低导致的清晰度发“肉”问题，保留 100% 旋转亮度零闪烁与 `unlit_glb` 向后兼容：

- **C99 G-Buffer + 8向 HBAO + 相机绑定 Studio PBR**：
  - [render_glb_turntable.py](file:///Users/kael/Projects/psy_garden/tools/render_glb_turntable.py) 新增 `metallicRoughnessTexture` 解析与线性光空间两遍着色器 `render_studio_rgba`。
  - 相机空间 3 点摄影棚柔光（Wrapped Key + Fill + Hemisphere）配合 8 方向 4 半径地平线环境光遮蔽（HBAO，带彩色多反弹 AO 防暗部发灰）及表皮高光/轮廓光；所有灯光向量固定在相机空间，消除旋转明暗闪烁。
  - 新增 `--shading {studio,unlit}`（默认 `studio`，`light_strength=0.88`, `ao_strength=0.80`）、`--ao-strength`、`--cell-size`、`--ssaa` 参数，保留 Python API 默认 `unlit_glb` 兼容。
- **plant_0050 金琥重渲染与单测**：
  - 重渲染草稿 `src/assets/turntable_lab/plant_0050_video36/atlas_36.webp`（`published: false`）。
  - [test_render_glb_turntable_061.py](file:///Users/kael/Projects/psy_garden/Tests/test_render_glb_turntable_061.py) 新增合成波纹棱球对比单测 `test_studio_ao_lighting_enhances_contrast_without_rotation_flicker`。

## 验证结论
- **单元测试**：`uv run --offline --with pillow --with numpy python -m unittest Tests/test_render_glb_turntable_061.py -v` -> **`Ran 2 tests in 7.826s · OK`**。
- **清晰度/一致性量化实测 (`plant_0050`, `sample_trellis2.glb`)**：
  - 高频对比锐度 `lap_var` 从 Pure Unlit `5268.4` 提升至 Studio Crisp (`L=0.88, AO=0.80`) **`6087.4`（+15.5%）**；HBAO 槽谷衰减 `[5%, 50%, 90%] = [0.535, 0.849, 0.979]`。
  - 全 36 帧旋转亮度 `fg_luma`: `min=97.63, max=101.66, std=1.225`（零闪烁）；`IoU min=0.929, median=0.933, 35->00=0.935`；`max_white_px=0`；`atlas_36.webp` = `736,764 bytes`。
- **视觉与同步验收**：人工查验 `plant_0050_trellis2_lighting_compare.jpg`、`plant_0050_trellis2_studio_vs_orig.jpg` 与 `plant_0050_trellis2_studio_contact_sheet.jpg`；已执行 `mutagen sync flush psy-garden` 同步到 PVE 供 Botanist Studio 即时预览。

## 验证结论
- [x] 核心逻辑已实现并通过验证
