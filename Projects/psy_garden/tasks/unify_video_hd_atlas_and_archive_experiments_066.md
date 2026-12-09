---
id: unify_video_hd_atlas_and_archive_experiments_066
title: 沉淀 3D 避坑结论、升级 Video 36F 至 440px 高清并归档 3D 实验脚本
status: completed
priority: medium
tags:
- video36
- kb
- archive
session: 17a5742c-a0d8-4257-87f1-28db90899b2f
---

# 沉淀 3D 避坑结论、升级 Video 36F 至 440px 高清并归档 3D 实验脚本

## 变更概述
沉淀单图转 3D 网格模型四家盲测避坑结论，统一升级 Video 36F 雪碧图集至 `440px` Retina 高清规格，并将 3D 实验脚本规范归档。

### 变更内容
1. **知识库与墓碑沉淀**：
   - 墓碑记录：`kb/graveyard/2026_12_01_single_image_3d_mesh_foliage_postmortem.md`（记录 `TRELLIS v1` / `Hunyuan3D-2.1` / `Step1X-3D` / `TRELLIS.2` 在手绘细叶乔木上的系统性失效与禁用结论）。
   - 活跃规范：`kb/turntable_440px_hd_spec_and_3d_routing.md`（确立 `440×440` 单格 / `2640×2640` 图集 / `target_crown_h=376.0` / `root_anchor=[220,424]` 统一高清规范与双轨路由）。
2. **Video 36F 管线升级 440px 高清**：
   - 更新 [build_video_turntable_atlas.py](file:///Users/kael/Projects/psy_garden/tools/build_video_turntable_atlas.py)：默认 `cell_size=440`、`target_crown_h=376.0`，边距 `edge_pad`、`bottom_margin` 与最小缩放保护按 `cell_size / 220.0` 等比缩放。
   - 更新 [plant_video36_pipeline.py](file:///Users/kael/Projects/psy_garden/tools/plant_video36_pipeline.py)：新增 `--cell-size`（默认 `440`）与 `--crown-h` 参数，所有 5 条导出路径（`4quarter` / `openloop` / `single360` / `2half`）统一切至 440px 规格。
3. **3D 实验代码归档**：
   - 将 [render_glb_turntable.py](file:///Users/kael/Projects/psy_garden/tools/legacy_scripts/3d_glb_experiments/render_glb_turntable.py)、[colab_gpu_probe.py](file:///Users/kael/Projects/psy_garden/tools/legacy_scripts/3d_glb_experiments/colab_gpu_probe.py) 及 `/tmp/` 下的 15 个 Colab bake-off 脚本统一归档至 `tools/legacy_scripts/3d_glb_experiments/` 并附 [README.md](file:///Users/kael/Projects/psy_garden/tools/legacy_scripts/3d_glb_experiments/README.md)。

## 验证结论
- 语法校验：`python3 -m py_compile tools/build_video_turntable_atlas.py tools/plant_video36_pipeline.py` 退出码 `0`。
- 实机切片验证：执行 `uv run --offline --with numpy --with pillow --with scipy --with imageio --with imageio-ffmpeg python tools/plant_video36_pipeline.py --plant-id plant_0134 --mode openloop --stages atlas` 成功重切银杏图集，输出 `cell_w=440, cell_h=440, atlas_w=2640, atlas_h=2640, root_anchor_px=[220.0, 424.0], root_uv_y=0.9636, crown_h=291.71, webp_bytes=1811940, published=true`，`video36_index.json` 同步成功。
- 视觉验收：已通过 `read_file` 核验新版 [plant_0134 video_36_contact_sheet.jpg](file:///Users/kael/Projects/psy_garden/src/assets/turntable_lab/plant_0134_video36/video_36_contact_sheet.jpg) 清晰度、对齐基线与 36 帧一致性。
- 归档清理：`tools/` 顶层与 `/tmp/bakeoff*` 已无残留 3D 实验脚本，全部收口在 `tools/legacy_scripts/3d_glb_experiments/`。

## 验证结论
- [x] 核心逻辑已实现并通过验证
