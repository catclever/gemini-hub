---
title: Botanist Studio V2 模块化架构与 SurfaceProfile 通用化规范
description: 定义 Botanist Studio V2 前后端模块化架构（薄入口+studio_services+studio_ui）、左侧可折叠 2D
  抽屉与 36F 统一工厂、SurfaceProfile 通用材质注册表及前端 WebGL 无损解码（避开 Premultiplied Alpha 清零陷阱）规范。
date: '2026-12-06'
---

# Botanist Studio V2 模块化架构与 SurfaceProfile 通用化规范

- **生效日期**: 2026-12-06
- **适用范围**: `tools/botanist_studio.py`, `tools/studio_services/`, `tools/studio_ui/`, `tools/surface_material_pipeline.py`, `tools/plant_video36_pipeline.py`, `tools/video36_qa_gate.py`

---

## 1. 声明式 `SurfaceProfile` 注册表 (`tools/surface_material_pipeline.py`)

为在不破坏植物主线的前提下无缝扩展庭院器物（石灯笼/水景/陶瓷/家具）与人物服饰，`tools/surface_material_pipeline.py` 采用声明式 `SurfaceProfile` 抽象：

- **注册表接口**: `SURFACE_PROFILES`, `register_surface_profile(profile)`, `get_surface_profile(name="botanical")`, `list_surface_profiles()`。
- **内建三大 Profile**:
  - `botanical`（默认）：100% 封装既有植物上下文（`manifest.json`）、4 色 Gemini F0 提示词与解析、CIE Lab 启发式分割、`compute_soul_glow_a` 与 `WOOD_BARK` / `TENDER_STEM` 禁光夹钳。
  - `prop`：庭院器物（`STONE=96`, `MOSS=97`, `PAPER_LANTERN=98`, `CERAMIC=99`, `WOOD_BARK=1`, `METAL_GOLD_SILVER=52`），无 `manifest.json` 时自动回退读取物种目录 `metadata.json`（`display_name`/`brief`/`asset_type`），`zero_glow_material_ids={STONE, WOOD_BARK, LEATHER}`。
  - `character`：人物与服饰（`HUMAN_SKIN=16`, `HAIR_STRAND=17`, `EYE_IRIS=18`, `EYE_SCLERA=19`, `FABRIC_COTTON=48`, `FABRIC_SILK=49`, `FABRIC_SHEER=50`, `LEATHER=51`, `METAL_GOLD_SILVER=52`, `JADE_GEM=53`），`zero_glow_material_ids={HUMAN_SKIN, EYE_SCLERA, LEATHER}`。
- **缓存与元数据契约**:
  - `f0_semantic_meta.json` 写入并校验 `"profile"` 字段；读取旧缓存若缺失该字段则按 `"botanical"` 兼容命中。
  - `process_plant_surface_map(..., profile="botanical")`（别名 `process_asset_surface_map`）写入 `metadata.json["surface_profile"]`；CLI 支持 `--profile` 与 `--list-profiles`。
- **权威 LUT 与预设单点数据源**:
  - `MATERIAL_LUT_SPEC` / `build_material_lut_array()` 与 `godot/Plant.gd` L208–L256 逐项一致；`SURFACE_MOOD_PRESETS` 与 `godot/Garden.gd` L1999–L2028 一致，统一通过 Studio API 下发前端 WebGL。
- **非植物前缀放宽**: `plant_video36_pipeline.py::rebuild_video36_index()`、`video36_qa_gate.py::audit_all_video36_assets()` 与 Studio 均扫描任意 `*_video36` 目录（自动跳过含 `_opt` 的实验目录），不再硬编码 `plant_*_video36`。

---

## 2. Botanist Studio V2 前后端模块化架构

### 2.1 后端分层与测试 Monkeypatch 动态绑定契约
- **`tools/botanist_studio.py`（125 行薄入口）**: 保留全部既有模块级全局常量（`PORT`, `PROJECT_ROOT`, `CANDIDATES_DIR`, `TRASH_DIR`, `PLANTS_DIR`, `MANIFEST_JSON_PATH`, `VIDEO36_RUNS_DIR`, `TURNTABLE_LAB_DIR`, `VIDEO36_INDEX_PATH`, `CONFIRMED_CANDIDATES_FILE`, `CONFIRMED_PLANTS_FILE`, `VIDEO36_QUEUE_FILE`, `VIDEO36_JOBS`, `VIDEO36_JOBS_LOCK`, `VIDEO36_FILE_ALLOWLIST`, `VIDEO36_MP4_SLOTS`, `MAX_VIDEO36_MP4_BYTES`, `subprocess`, `ai_botanist`）以及 `RequestHandler`、`ThreadingStudioServer`、`HTML_CONTENT`。
- **`tools/studio_services/runtime.py`**: 基于 `ContextVar` + `bind_studio_module()` / `use_studio_module()` 动态解析当前模块属性，保证所有历史单测（含 `importlib` 自定义模块名加载）对全局路径与 `subprocess.Popen` 的 monkeypatch 100% 生效。
- **业务模块**:
  - `assets_2d.py`: 2D 备选审核、回收、软停用、真彩重切及 `/api/process` 入库（支持 `queue_video36` 与 `auto_prep_video36`）。
  - `video36_queue.py`: 持久化 36F 待生产队列 `tools/video36_queue.json`（`queued_only / prep_ready / video_ready / atlas_ready` + 批量 Prep）。
  - `video36.py`: 统一 36F 注册表（聚合 `*_video36`、`video36_runs/*`、队列与 `manifest.json` 元数据，彻底摆脱 `src/assets/plants/` 强耦合，支持非植物纯 36F 资产；补充 `has_surface_map / surface_* / asset_domain / in_queue / surface_counts / unbuilt_2d_count`）；`VIDEO36_FILE_ALLOWLIST` 放行 `atlas_36_surf.webp`、`surface_preview_sheet.jpg`、`f0_semantic_map.png`。
  - `surface_map.py`: `GET /api/video36/surface/profiles`（Profile 列表 + 256×2 LUT + 预设）与 `POST /api/video36/surface/run`（单株/批量异步切层，共用 `VIDEO36_JOBS_LOCK` 防冲突返回 409）。
  - `http_server.py`: 路由分发、`GET /studio_ui/<file>` 及 `render_studio_html()` 拼装 `GET /` 响应（确保所有历史测试对 `GET /` HTML 字面量断言全量命中）。

### 2.2 前端模块化与关键 WebGL 无损解码铁律 (`tools/studio_ui/`)
- 拆分为 `index.html`, `studio.css`, `surface_webgl.js`, `app.js`。
- **生产漏斗交互**: 左侧可折叠 2D 原图审核抽屉（待审数 `> 0` 自动展开、`=== 0` 自动折叠全宽展示 36F 主工厂，顶栏常驻开关与角标）→ 2D 入库直推 36F 队列 → 36F 立体资产工厂（按 `plant_id` 去重，展示发布/QA/Surface 三徽章，支持批量切层与批量发布）→ 440px Retina 工作台。
- **WebGL 无损 Surface Map 解码铁律（防 Premultiplied Alpha 陷阱）**:
  - `atlas_36_surf.webp` 以 `exact=True` 保存，但 `A` 通道存储 `Soul_Glow`，树干及非发光叶片处 `A == 0`。
  - **严禁**通过 Canvas 2D `drawImage() + getImageData()` 读取 `atlas_36_surf.webp`（浏览器预乘 Alpha 会清零所有 `A == 0` 像素的 `R/G/B` 材质与槽位 ID）。
  - 必须通过 `fetch -> blob -> createImageBitmap(blob, { premultiplyAlpha: 'none', colorSpaceConversion: 'none' })` 配合 WebGL `gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false)`、`gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE)` 与 `gl.NEAREST` 上传，并在 Fragment Shader 中以当前 6×6 格内钳制的 2×2 4-tap 查表复现 `godot/plant_foliage.gdshader` Oklab 染色与呼吸微光。
