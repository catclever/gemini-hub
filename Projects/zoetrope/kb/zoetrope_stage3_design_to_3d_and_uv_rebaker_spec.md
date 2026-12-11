---
title: Zoetrope Stage 3 图纸驱动双轨管线与正背可读 UV 重烘焙规范 (V1.0)
description: 归档 Zoetrope Stage 3 (#010) 图纸驱动双轨管线、Surface Map 自动提取、glTF 缝焊接与 Cycles
  正背可读 UV 重烘焙规范及 Colab L4 TripoSR 实测基准。
date: '2026-12-11'
---

# Zoetrope Stage 3 图纸驱动双轨管线与正背可读 UV 重烘焙规范 (V1.0)

- **生效日期**：2026-12-11
- **适用模块**：`pipeline/{__init__.py,surface_map.py,uv_rebaker.py,fast_track.py,exotic_track.py}`、`assets/pipeline/`、`Tests/test_design_pipeline.py`
- **关联任务**：`design_to_3d_and_uv_unwrapper_010`

---

## 1. 双轨路由架构

1. **轨 1 · 常规廓形快路径 (`pipeline/fast_track.py`)**：
   - 输入纯白底正背 A-pose 2D 立绘（如 `#015` 公主与小安立绘），自动前景分割提取左右半区紧包围盒，对齐映射至规范 `1024×1024` 可读画纸（`sheet_albedo.webp`，`≥16px` 边缘扩张防接缝溢白），自动生成 `512×512` 无损 `Surface Map`（`sheet_surf.webp`），并导出 52 骨可驱动 `.glb`。
2. **轨 2 · 异形单品 3D 生成 + 可读 UV 重烘焙 (`pipeline/exotic_track.py` + `pipeline/uv_rebaker.py`)**：
   - **可插拔单图转 3D 后端**：支持 `LocalGlbImportBackend`（直接吞入 Colab GPU 产出的开源 `TripoSR` / `Hunyuan3D-2` / `TRELLIS` `.glb`）与 `ProceduralExoticFallbackBackend`（96 岛碎片 UV 紫金巫师帽离线自测基准）。
   - **挂点对齐与防粘连绑骨**：按槽位目标尺寸归一化，自动识别 TripoSR 等坐标朝向（`(-90°, 0°, 0°)` 扶正），吸附至 Stage 1 标准挂点并严格单骨绑定（如 `headwear_slot → mixamorig:Head`，杜绝整身单网格腿裙粘连）。
   - **正背双平面可读 UV 重烘焙器（核心铁律）**：
     1. **glTF 缝焊接必做**：glTF 2.0 导出会沿 UV 缝切分共享顶点，导入重展前必须先记录 `before_uv` 指标再执行 `bmesh.ops.remove_doubles(dist=1e-4)` + 连通分量过滤（清理 `<2%` 面的 Marching Cubes 悬浮微噪点），同时保留逐 Loop 的 `UVMap_Raw` 供 Cycles 烘焙源采样；
     2. **前后朝向切分 + 规整双栏**：按面法线 `-Y`（左正 `[0.04..0.46]`）/ `+Y`（右背 `[0.54..0.96]`）切分并平滑去噪，保证中缝 `gutter ≥ 20px`、`overlap = 0 px`；
     3. **Cycles 纹理迁移**：以 `UVMap_Raw` 驱动源材质、目标激活新 `UVMap` 跑 `1024×1024` Cycles Bake（`margin=16`），实测将本机 96 岛巫师帽压至 **`2` 岛（`-97.92%`）**、将 Colab NVIDIA L4 真实 `TripoSR` 104,530 面巫师帽从 **`4,531` 岛压至 `5` 岛（`-99.89%`，`gutter=81px`，`0` 重叠）**。

## 2. 半分辨率无损 Surface Map 自动生成 (`pipeline/surface_map.py`)
- 输出 `512×512` 无损 `RGBA8` WebP：`R = Material_ID`（对齐 `baker/uv_encoding.py`）、`G = Color_Slot`（`0..4`）、`B = Ink_Protect`（基于亮度与 Sobel 边缘自动提取赛璐璐暗墨护线）、`A = Soul_Glow`（高光呼吸层），并执行离散边缘扩张防止 `NEAREST` 采样接缝噪点。

## 3. 复现命令
```bash
/Users/kael/Projects/zoetrope/.venv/bin/python pipeline/exotic_track.py --run-demo
/Users/kael/Projects/zoetrope/.venv/bin/python -m unittest Tests/test_design_pipeline.py -v
```
