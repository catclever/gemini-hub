---
id: studio_v2_36f_and_surface_map_upgrade_073
title: Botanist Studio V2 大升级（2D 审核→36F 默认工坊 + Surface Map 切层集成）
status: completed
priority: medium
tags:
- studio-v2
- surface-map
- 36f
- architecture
session: conversation://a36a61e0-2546-4e5d-8c00-e61076a33d48
---

## 目标与定位
对 `tools/botanist_studio.py` 进行架构级大升级（Studio V2），以「**2D 原图审核 -> 36F 立体转盘（默认主资产视图）-> Surface Map 多材质切层 -> QA 门禁分流发布**」为核心流水线，并同步完成 [RGB Channels Material Separation](conversation://5fbe959c-d7c4-4cb0-b95e-fbaaa1536fd0) 遗留的 Stage 3（Studio 集成）及 `tools/surface_material_pipeline.py` 的 `SurfaceProfile` 通用化铺路。

## 用户特别强调的流程约束（新会话规划必读）
- **2D 审核环节必须保留**：不能把 2D 审核简单降级/隐藏到边缘角落；真实生产漏斗为「先生成 2D 原图 -> 2D 审核通过入库 -> 送入 36F (3D转盘) 管线 -> Surface Map 切层 -> QA 门禁发布」。
- 2D 审核与 36F 默认主视图之间的导航/布局需要在新会话中和用户进一步对齐确认。

## 已有底座与调研结论（供新会话直接复用）
1. **Surface Map 现状**（见 `kb/universal_surface_map_and_dual_shading_spec.md` 与 `tools/surface_material_pipeline.py`）：
   - **已通用 (~70%)**：440px Albedo + 半分辨率 220px 无损 RGBA8 Surface Map（单格 2px 膨胀防采空）、256 `Material_ID`（已预留植物 1..15 / 人物 16..47 / 服饰配饰 48..95 / 器物 96..127）+ 8 `Color_Slot`、Godot `256×2` LUT 与 4-tap Oklab 双层着色器（`godot/plant_foliage.gdshader`, `godot/Plant.gd`, `godot/Garden.gd` 已上线）、36 帧跨视角传播引擎 `propagate_labels_36_frames` 及 `sam2_video` 预留接口。
   - **待解耦 (~30%)**：将 `load_plant_context()`、Gemini F0 4 色提示词与解析器、`compute_soul_glow_a()`（`has_floral_accent`）和降采样禁光夹钳（`WOOD_BARK`）收拢进声明式 `SurfaceProfile` 注册表（默认 `"botanical"` 100% 兼容，便于未来零改造成本扩展石灯笼/水景/建筑家具/人物）。
   - **当前覆盖度**：仅 4/20 株（`0134`, `0184`, `0099`, `0126`）已生成 `atlas_36_surf.webp`，其余 16 株及后续 363 株待切层。
2. **旧版 `tools/botanist_studio.py` 瓶颈与改造边界**：
   - 当前为 4,151 行单文件（~2,800 行内联 HTML/CSS/JS），`renderAssetsGallery()` 强依赖旧 2D `src/assets/plants/` 文件夹导致未来纯 36F 原生资产或非植物器物隐身；`VIDEO36_FILE_ALLOWLIST` 未放行 `atlas_36_surf.webp` / `surface_preview_sheet.jpg` / `f0_semantic_map.png`。
   - **改造策略**：拆分为薄入口 `tools/botanist_studio.py` + `tools/studio_services/` + `tools/studio_ui/`；**严格保留**既有模块全局变量（`CANDIDATES_DIR`, `VIDEO36_RUNS_DIR`, `PLANTS_DIR`, `TURNTABLE_LAB_DIR`, `MANIFEST_JSON_PATH`, `VIDEO36_INDEX_PATH`）与 `/api/video36/*` 路由契约，保证 `Tests/test_botanist_studio_video36_048.py` 持续通过；严禁修改受保护文件（`tools/root_anchor_calibrator.py`, `src/styles.css`, `src/assets/plants/manifest.json`）。
3. **Studio V2 核心模块建议**：
   - **Stage 1 · 2D 原图审核漏斗**：保留并优化 2D 备选审核 -> 审核通过后可直接推送至 36F 待生产队列。
   - **Stage 2 · 36F 默认主资产工厂**：统一资产数据源（不强依赖旧 2D PNG），全局支持暗橄榄底 `#6D674E` 检视白花与边缘，展示「发布 / QA 门禁 / Surface Map」三徽章及批量切层/发布队列。
   - **Stage 3 · 440px Retina 切层与精修工作台**：同步 36 帧旋转查看 `Albedo / R 材质 / G 槽位 / B 透光锁墨 / A 灵魂微光` 与前端 Oklab 试色预演，一键触发 `gemini_flow / heuristic` 切层并查看四联 `surface_preview_sheet.jpg`。

## 交接来源
- 本卡片由会话 `9d26d51e-f955-47d5-9543-cf820d764bd5`（Phase 3b 升级与质量门禁讨论）整理归档，关联前置会话 `5fbe959c-d7c4-4cb0-b95e-fbaaa1536fd0`。请在新会话中结合用户对「2D 审核 -> 3D/36F 管线」的具体界面交互想法确认细化后再实施。

## 架构蓝图与实施交付
- 架构蓝图：[2026-12-06_studio_v2_architecture_blueprint.md](file:///Users/kael/.gemini/Projects/psy_garden/design/2026-12-06_studio_v2_architecture_blueprint.md)
- 新增知识库规范：`kb/botanist_studio_v2_and_surface_profile_spec.md`
- **Phase 1（`SurfaceProfile` 通用化注册表 + 非植物 `*_video36` 前缀兼容）**：
  - 修改 `tools/surface_material_pipeline.py`（`SurfaceProfile` 注册表含 `botanical / prop / character`、`f0_semantic_meta.json` profile 隔离与旧缓存向后兼容、`MATERIAL_LUT_SPEC` & `SURFACE_MOOD_PRESETS` 权威导出、`--profile`/`--list-profiles` CLI）、`tools/plant_video36_pipeline.py`、`tools/video36_qa_gate.py`。
  - 新增 `Tests/test_surface_profile_073.py`。
- **Phase 2（Botanist Studio V2 前后端拆分 + 抽屉布局 + WebGL Oklab 试色台）**：
  - 将 4,970 行单体 `tools/botanist_studio.py` 重构为 125 行薄入口 + `tools/studio_services/{__init__.py, runtime.py, assets_2d.py, video36_queue.py, video36.py, surface_map.py, http_server.py}` + `tools/studio_ui/{index.html, studio.css, surface_webgl.js, app.js}`。
  - 落地左侧可折叠 2D 原图审核抽屉（待审数 >0 自动展开 / =0 自动折叠）、2D 入库直推 36F 待生产队列（`tools/video36_queue.json` + 可选自动 Prep）、统一去重 36F 主资产工厂（三徽章 + Surface Map 筛选与批量切层 + 非植物资产可见）、440px Retina 多通道检视与 WebGL2/1 无损 Oklab 试色工作台。
  - 新增 `Tests/test_botanist_studio_v2_073.py`。

## 验证结论
- **质量与功能验证**:
  - JS 静态语法检查：`node --check tools/studio_ui/surface_webgl.js` & `node --check tools/studio_ui/app.js` → **0 errors (exit 0)**。
  - Phase 1 回归（PVE `tools/.venv/bin/python -m pytest -v`）：`Tests/test_surface_material_pipeline_070.py` (7/7) + `Tests/test_surface_profile_073.py` (6/6) → **13 passed in 77.23s (exit 0)**。
  - Phase 2 全量回归（PVE `NO_PROXY=127.0.0.1,localhost tools/.venv/bin/python -m pytest -v`）：`test_botanist_studio_video36_048.py` (1/1) + `test_botanist_studio_qa_074.py` (5/5) + `test_asset_soft_disable_032.py` (3/3) + `test_manifest_and_ingest.py` (5/5) + `test_botanist_studio_v2_073.py` (6/6) → **20 passed (exit 0)**；`test_video36_batch_prep_and_flow_049.py` Studio 相关全部通过（11/13，另 2 项为历史 220px `1320x1320` 尺寸旧断言）。
  - 真实工作区只读 HTTP 冒烟（临时端口 `127.0.0.1:0`）：`GET /` (200, `activeVideo36PlantId` 声明 1 次)、`GET /api/video36/list` (200, 383 条总表/20 株 Atlas/4 株 `has_surface_map=True` + 16 株待切层)、`GET /api/video36/surface/profiles` (200, 3 Profiles + 256×2 LUT + 4 预设)、`GET /api/video36/file/plant_0134/atlas_36_surf.webp` (200, `image/webp`, 801,888 B) 与 `surface_preview_sheet.jpg` (200, `image/jpeg`, 281,924 B)。
- **交付与环境流向**:
  - 全部代码与测试已落盘 PVE `/root/Projects/psy_garden` 并通过 Mutagen (`psy-garden`) 同步至本地 Mac；受保护文件 `tools/root_anchor_calibrator.py`、`src/styles.css`、`src/assets/plants/manifest.json` 零改动；未自动重启运行中的 18087/18088 服务、未执行 Git 提交，待公主重启预览实机验收后收口。

- **阶段版本推送记录**:
  - 2026-12-07 PVE `main` 提交并推送至 `github.com:catclever/psy_garden.git`：`e3510d5db87eda341cf526d852bf34f81d6077e2`（`feat(studio,surface): upgrade Botanist Studio V2, SurfaceProfile, QA gates, and Godot surface shader`，233 files changed，最大单文件 2.79 MB，已排除模型权重与临时缓存）。
  - 下一步待与用户对齐工作台「信息过载」减负与交互重构方案。

- **后续架构交棒说明**:
  - 经与公主对齐确认，本任务已完成后端模块化拆分（`tools/studio_services/`）、`SurfaceProfile` 通用化注册表（`tools/surface_material_pipeline.py`）、WebGL 无损 Oklab 引擎（`tools/studio_ui/surface_webgl.js`）及 V2 完整 API 底座并推送 `e3510d5`。
  - 工作台前端「信息过载」减负与可手动布局重构已作为独立应用交棒至 `agent_k` 项目（通过 Vite Proxy 直连本机 `18087` 真实数据，两边暂互不影响；待 `agent_k` 端打磨成熟后再补 `GET/POST /api/studio/workspace` 并打包覆盖回 `tools/studio_ui/`）。本任务正式收口为 `completed`。
