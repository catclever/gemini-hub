---
id: design_to_3d_and_uv_unwrapper_010
title: Stage 3：打通图纸驱动的 3D 模型组装/生成与正背可读 UV 展平管线
status: completed
priority: high
tags:
- roadmap
- stage-3
- image-to-3d
- uv-unwrap
session: conversation://9e92b546-bfb3-4871-bd91-3d1c44ac016b
---

# Stage 3：打通图纸驱动的 3D 模型组装/生成与正背可读 UV 展平管线

## 任务目标与背景
路线图 Stage 3（图纸驱动 3D 生成与画纸展平管线）：支持从任意 2D 角色/单品图纸自动生成或组装带标准骨骼的新 3D 模型与可涂鸦画纸。

### 核心目标与交付
1. **双轨路由机制**：
   - **常规廓形路由（快路径）**：匹配 Stage 1/2 已有基模与部件廓形，将 2D 原画自动展平投影至规范 `1024×1024` `Sheet`（Albedo）并生成半分辨率无损 `Surface Map`（`Material_ID`、`Color_Slot`、`Ink_Protect`、`Soul_Glow`）；
   - **全新异形部件路由（3D 生成路径）**：针对库里没有的独特发型、大帽子、不对称披风或专属单品，通过开源单图 3D 生成（如 `Hunyuan3D` / `TRELLIS`）生成 3D 网格 → 自动对齐并绑定至 Stage 1 对应骨骼挂点（`UniRig` / 挂点吸附）→ 避免整身单网格导致裙腿粘连。
2. **人眼可读 UV 重烘焙器**：将单图 3D 默认的碎片化三角 UV 重投影烘焙为整齐直观的「正面 / 背面双平面画纸（`1024×1024`）」及伴生 `Surface Map`，保证右侧画纸依然可供手绘涂鸦与 Oklab 实时换色。
3. **验收标准**：输入 1 张特征鲜明的 2D 角色/配饰原画，端到端产出可直接驱动的标准绑骨 `.glb` + 整齐正背面画纸贴图 + `Surface Map`。

前置依赖：`base_body_parametric_mannequins`、`modular_3d_part_library`。起源对话：`conversation://dcaf8740-0d87-4a14-a6a7-a41d87b40c30`。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

### 补充架构约束（2026-12-10 拍板）：完整纯皮肤 Sheet 与分体部件内衬
- **素体纯皮肤 Sheet 必须全身完整绘制（严禁在被衣物遮挡部位留白）**：生成 `Layer 0` 素体皮肤画纸时，肩、胸、腰胯等被立绘默认内衣/外衣遮住的区域必须按完整人体皮肤补全绘制，确保 `#013` 破损穿透与 `#014` 半褪/脱除后露出真实皮肤，不留空白或涂黑。

### 架构实施要点（2026-12-11 确认）
- **核心模块**：`pipeline/{__init__.py,surface_map.py,fast_track.py,exotic_track.py,uv_rebaker.py}`、`assets/pipeline/`、`Tests/test_design_pipeline.py`。
- **轨 1（常规廓形快路径 `fast_track.py`）**：输入 `#015` 公主/小安正背 A-pose 立绘，自动匹配 Stage 1/2 基模与部件，将正背原画对齐投影至规范 `1024×1024` `Sheet`（带 `≥16px` gutter 边缘扩张），并通过 `surface_map.py` 生成半分辨率 `512×512` 无损 `Surface Map`（`Material_ID`、`Color_Slot`、线稿提取 `Ink_Protect`、`Soul_Glow`）与标准绑骨 `.glb`。
- **轨 2（异形单品 3D 生成 + 可读 UV 重烘焙器 `exotic_track.py` + `uv_rebaker.py`）**：
  - 可插拔单图转 3D 适配器（支持 Colab GPU 实跑开源 `Hunyuan3D` / `TRELLIS` / `TripoSR` 产出的真实异形 `.glb`，并内置本机离线碎片化 UV 异形单品兜底保证离线 100% 可测）。
  - 自动尺度归一化 + Stage 1 标准挂点吸附与防粘连绑骨。
  - **人眼可读正背双平面 UV 重烘焙器**：自动将碎片化三角 UV 网格按朝向切分为左正面（`-Y`）/右背面（`+Y`）整齐 `1024×1024` 画纸，通过 Blender Cycles 烘焙迁移原贴图与生成 `Surface Map`，输出前后 UV 对比审查图 `assets/pipeline/pipeline_review_sheet.jpg`。

## 验证结论
- **质量与功能验证（单次单测 + Blender Cycles 端到端实测）**：
  - 单元测试：`/Users/kael/Projects/zoetrope/.venv/bin/python -m unittest Tests/test_design_pipeline_task_pipe_010.py -v` → **5/5 PASSED (`6.696s`, 0 errors, 0 failures, 0 skipped)**。
  - Blender 5.0 + Metal GPU 双轨管线实测（`pipeline/exotic_track.py --run-demo`，退出码 `0`，`20s`）：
    - 轨 1（快路径）：`kaelina` (`passed=True | gutter=193px | bones=52`) 与 `xiaoan` (`passed=True | gutter=91px | bones=52`) 正背立绘展平至 `1024×1024` Sheet + `512×512` 无损 Surface Map + 52 骨 `.glb`。
    - 轨 2（异形单品 + 正背可读 UV 重烘焙）：`exotic_witch_hat` 经 glTF 顶点缝焊接 + 前后朝向切分 + Cycles 重烘焙，UV 岛从 **`96 → 2`（`-97.92%`）**、中缝边距 `81px`、重叠 `0 px`，严格绑定至 `headwear_slot` (`mixamorig:Head`，零粘连)。
    - 总报告：`assets/pipeline/pipeline_report.json` (`all_passed=True`)，审查对比图 `assets/pipeline/pipeline_review_sheet.jpg` 目视验证清晰。
- **交付与产物路径**：
  - 正式代码：`pipeline/{__init__.py,surface_map.py,uv_rebaker.py,fast_track.py,exotic_track.py}`、`Tests/test_design_pipeline.py`（6 份草稿已通过 `merger` 归位并清理）。
  - 产物目录：`assets/pipeline/{track1_kaelina,track1_xiaoan,track2_exotic_witch_hat}/`、`assets/pipeline/pipeline_report.json`、`assets/pipeline/pipeline_review_sheet.jpg`（注：Colab GPU 实跑单图转 3D 正在后台执行，出模后可一键喂入同一 `uv_rebaker` 管线追加实测）。
  - 当前状态：`in_review`。

### Colab GPU 真实单图转 3D 联调补充（2026-12-11）
- **Colab GPU 实跑（`kaelina` / `kaelina1029@gmail.com` Pro+，NVIDIA L4 24GB，临时会话 `zoetrope-3d-010` 用完即销毁）**：
  - 使用 `stabilityai/sdxl-turbo` 生成 512×512 紫金巫师帽概念图（`assets/pipeline/colab_raw_exotic_input.png`）→ 喂入开源 `stabilityai/TripoSR` 单图转 3D + `xatlas` 贴图烘焙（耗时 `82.97s`），下载真实云端 `.glb`（`80,382` 顶点、`104,530` 面、`4,531` 个原始碎片 UV 岛、`3.86 MB`，`assets/pipeline/colab_raw_exotic.glb`）。
- **本机 `#010` 管线真实消化与验收**：
  - `pipeline/exotic_track.py --run-demo`（含悬浮微噪点清理与 TripoSR `(-90°, 0°, 0°)` 自动扶正）：`colab_exotic` 实现 **`4,531 → 5` 岛（`-99.89%`）、中缝 `gutter = 81px`、重叠 `0 px`**，精准挂载至 `headwear_slot`（`mixamorig:Head`），4 行总报告 `pipeline_report.json` 达成 **`all_passed = True`**。
  - 单元测试：`/Users/kael/Projects/zoetrope/.venv/bin/python -m unittest Tests/test_design_pipeline.py -v` → **5/5 PASSED (`6.509s`)**，更新已合并至 [uv_rebaker.py](file:///Users/kael/Projects/zoetrope/pipeline/uv_rebaker.py) 与 [exotic_track.py](file:///Users/kael/Projects/zoetrope/pipeline/exotic_track.py)。
