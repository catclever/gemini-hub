---
title: Zoetrope 舞台统一资产管理平台规范 (#050)
description: '#050 Unified Stage Asset Manager spec: immutable built-ins + custom_assets
  overlay, pipeline/asset_store.py & server.py REST APIs (wardrobe/lookbooks/4-source
  actions import), 3-tab Asset Library UI with #051 slot, and Live 2.0 zero-refresh
  hot-reload.'
date: '2026-12-22'
---

# Zoetrope 舞台统一资产管理平台规范 (#050)

- **生效日期**：2026-12-22
- **核心模块**：`pipeline/asset_store.py`、`server.py`、`web/asset_registry.js`、`web/asset_manager_controller.js`、`web/wardrobe_controller.js`、`web/live_stage_controller.js`、`web/live_gbuffer.js`、`web/reel_engine.js`、`web/ui_bindings.js`、`web/player.js`、`web/index.html`、`web/styles.css`

---

## 1. 核心架构不变量
1. **内置只读 + 用户可变叠加层（Immutable Built-ins + Overlay）**：
   - 严禁修改、覆盖或删除任何内置资产（`assets/layered_reels/*`、`assets/live_parts/*`、`assets/actions/*`）；所有新增、编辑、导入均落盘至 `assets/custom_assets/{wardrobe,lookbooks,actions}/`，对内置 ID 发起 `PATCH`/`DELETE` 一律返回 `403 Forbidden`。
2. **原子持久化与安全护栏**：
   - `AssetStore` 内部采用 `threading.RLock()` + 同目录 `.tmp.<pid>.<tid>` + `os.replace()` 原子写盘；严格 ID 正则校验（`^[a-zA-Z0-9][a-zA-Z0-9_-]{0,63}$`）、`resolve().is_relative_to(...)` 路径穿越拦截、PNG/WebP/JPEG/glTF 魔数校验与 `25 MiB` 上传体积上限（HTTP `413`）。
   - `/assets/custom_assets/*` 静态响应严格返回 `Cache-Control: no-cache, no-store, must-revalidate`。
3. **前端模块与测试红线**：
   - `web/player.js` 严格保持 **46 个 named exports**，`window.ZoetropeStage` 严格保持 **34 个冻结公开方法**，Pass 1 严格 `<= 8 samplers`、`UNPACK_PREMULTIPLY_ALPHA_WEBGL = false`，Live 2.0 启动零 2D `.webp` 预加载；
   - `web/index.html` 全量 `<input>` / `<select>`（含隐藏文件输入）100% 配对 `<label for="...">`，零正 `tabindex`。

---

## 2. 本地 REST API 契约（`server.py` + `pipeline/asset_store.py`）
- **服装衣橱 (`/api/assets/wardrobe`)**：
  - `GET /api/assets/wardrobe?character=all&slot=all&include_hidden=false&include_drafts=false`：聚合内置 50 项（`readonly: true`）+ 自定义单品；统一采用 `sheets_by_pack: { "hd_illustrated": { "albedo": "...", "surf": "..." } }` 对齐 `web/gl_utils.js:normalizePackSpecs`。
  - `POST /api/assets/wardrobe`（支持 `multipart/form-data` 与 JSON Base64）：`albedo` 规范化为 `1024×1024` Straight-Alpha 无损 WebP；缺省 `surf` 时自动调用 `pipeline/surface_map.py:generate_surface_map(..., auto_classify=False, default_material_id=...)` 并显式清零 A 通道（`max_soul_glow == 0`）生成 `512×512` 无损 `sheet_surf.webp`；支持 `is_draft: true` 供 `#051` 先试穿再转正。
  - `PATCH /api/assets/wardrobe/<id>`（支持 `commit: true` 草稿转正、改名、标签、版型、材质类、收藏、显隐）/ `DELETE /api/assets/wardrobe/<id>`。
- **整套穿搭 (`/api/assets/lookbooks`)**：
  - `GET` / `POST`（含 WebP 缩略图保存至 `lookbooks/thumbs/<id>.webp`）/ `PATCH` / `DELETE`。
- **动作与姿态 (`/api/assets/actions`)**：
  - `GET /api/assets/actions?category=all&include_hidden=false`：聚合内置 7 套 + 自定义动作。
  - `POST /api/assets/actions/import`（支持 `multipart/form-data` 与 JSON `payload`）：统一清洗导入 4 类来源——(1) 标准 `zoetrope_mixamo_52` 动作 JSON、(2) Live 2.0 `zoetrope_live_pose_v1`（按 `q_base * q_delta` 合并基础动作与姿态增量，支持 `add_breathing=true` 合成 48 帧 24 FPS 无缝微呼吸循环或静态定格）、(3) `.bvh`/`.vrma`/`.glb`（经 `actions/importers.py` + 可选 `apply_anti_penetration_to_clip`）、(4) `SMPL-X`/`GVHMR`/`MediaPipe 3D` 单目 JSON（供 `#048`/`#049` 复用）；全部经 `validate_action_clip` 校验落盘。
  - `PATCH /api/assets/actions/<id>`（同步更新 `action.json` 内 `label`/`category`/`loop` 与收藏状态）/ `DELETE /api/assets/actions/<id>`。

---

## 3. 前端「📦 资产库」工作台与 Live 2.0 实时热加载
- **三处直达入口**：顶栏 `#open-asset-library-topbar-btn`、Drawer 01 衣橱头 `#open-asset-library-wardrobe-btn`、Live 动作条 `#open-asset-library-actions-btn` & `#live-pose-save-asset-btn`；独立侧滑抽屉 `#asset-library-overlay` 含三标签页（服装衣橱含 `#051` 预留插槽 `#asset-studio-gen-slot` `data-slot-extension="garment-gen-051"`、整套穿搭、动作与姿态）。
- **衣橱热加载（`web/asset_registry.js` + `web/wardrobe_controller.js`）**：单款式层自动晋升为 `variants[0]` 后合并自定义单品，带 `?v=` 缓存破坏与旧 GPU 纹理释放（`gl.deleteTexture`），删除时自动回退默认款；角色切换（`web/reel_engine.js`）自动重应用 Overlay。
- **整套穿搭 8 步防覆盖恢复顺序**：`setCharacter` → `setTurntableHeadMode` → `setLayerVariant` → `setLayerState` → `setLiveHemLiftDirection`/`setLiveUndressDirection` & `setLiveMorphWeight` → `setOutfitColorway` → `setExpression` → 可选 `setLiveAction`。
- **动作热加载（`web/live_gbuffer.js` + `web/live_stage_controller.js`）**：`LiveRigController.setMergedActionsCatalog` 支持 `file_url` 热载与版本缓存失效；`#live-action-pills` 采用动态渲染 + 事件委托（7 套内置 + 收藏自定义 + 当前激活自定义动作）。
