---
id: surface_map_offline_pipeline_070
title: 构建 36F 通用多材质 Surface Map 离线生成管线与首批 4 株标杆打样
status: in_review
priority: high
tags:
- surface-map
- material-pipeline
- video36
session: conversation://5fbe959c-d7c4-4cb0-b95e-fbaaa1536fd0
---

# 构建 36F 通用多材质 Surface Map 离线生成管线与首批 4 株标杆打样

## 任务目标与背景
基于 kb/universal_surface_map_and_dual_shading_spec.md 构建 36F 通用多材质 Surface Map 离线提取管线 `tools/surface_material_pipeline.py`（支持 gemini_flow 默认本机后端并预留 sam2_video 接口），为 440px atlas_36.webp 伴生生成半分辨率 220px 无损 atlas_36_surf.webp（含单格 2px 形态学外扩、锁墨护线 B 通道与灵魂微光 A 通道）及四联审查图 `surface_preview_sheet.jpg`；扩展 `tools/plant_video36_pipeline.py::rebuild_video36_index()` 透传 `surface_atlas_file` 字段；为首批标杆样本（plant_0134 银杏、plant_0184 熊童子、plant_0099 红翠雀花、plant_0126 紫藤属）跑通生成并通过自动化单测。参考规范：kb/universal_surface_map_and_dual_shading_spec.md、kb/turntable_440px_hd_spec_and_3d_routing.md。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量与功能验证**:
  - 单元测试：`tools/.venv/bin/python -m pytest Tests/test_surface_material_pipeline_070.py -v` → **`7 passed` (`23.92s`, exit 0)**，验证了 `R/G` 整数通道无损往返（0 bit error）、半分辨率 `1320×1320` 尺寸、单格 `2px` 形态学膨胀零跨格串色、暗墨线 `B` 通道护线规则、`rebuild_video36_index()` 透传与 `sam2_video` 接口预留。
  - 4 株标杆物种实测（`backend=gemini_flow`）：
    - `plant_0134` 银杏：`F0 IoU=0.972`，`atlas_36_surf.webp = 709 KB`，`mats=[1,3]`, `slots=[0,1]`, `bark_a_max=0`（已同步写入 `video36_index.json`）；
    - `plant_0184` 熊童子：`F0 IoU=0.942`，`atlas_36_surf.webp = 105 KB`，`mats=[1,3,4,5]`, `slots=[0,1,2,3]`；
    - `plant_0099` 红翠雀花：`F0 IoU=0.906`，`atlas_36_surf.webp = 224 KB`，`mats=[2,3,4,6]`, `slots=[0,1,2,3]`；
    - `plant_0126` 紫藤属：`F0 IoU=0.928`，`atlas_36_surf.webp = 427 KB`，`mats=[1,3,4]`, `slots=[0,1,2]`。
- **交付与环境流向**:
  - 已落盘 PVE `/root/Projects/psy_garden/tools/surface_material_pipeline.py`、`tools/plant_video36_pipeline.py`、`Tests/test_surface_material_pipeline_070.py` 及 4 株 `atlas_36_surf.webp` / `surface_preview_sheet.jpg`，Mutagen 已同步至 Mac，待公主验收后合并提交并推进阶段 3。

### 复测修复记录（`exact=True` 保留 `A==0` 像素 RGB）
- 修复 [surface_material_pipeline.py](file:///Users/kael/Projects/psy_garden/tools/surface_material_pipeline.py) 中 `atlas_36_surf.webp` 保存漏传 `exact=True` 导致 `libwebp` 清零 `A==0`（非发光叶片与树干）`R/G/B` 通道的问题，并在 [test_surface_material_pipeline_070.py](file:///Users/kael/Projects/psy_garden/Tests/test_surface_material_pipeline_070.py) 增补 `A==0` 像素 `R/G` 保留断言。
- 重跑 4 株标杆物种后，磁盘 `atlas_36_surf.webp` 实测完整保留全部材质与槽位：`plant_0134`（`R={1:58028, 3:507356}`）、`plant_0184`（`R={1:59044, 3:447534, 4:50152, 5:1970}`）、`plant_0099`（`R={2:153902, 3:374309, 4:103713, 6:60}`）、`plant_0126`（`R={1:183798, 3:331052, 4:231101}`）。
- 回归测试：`tools/.venv/bin/python -m pytest Tests/test_surface_material_pipeline_070.py -v` → **`7 passed in 22.10s`**（exit 0）。
