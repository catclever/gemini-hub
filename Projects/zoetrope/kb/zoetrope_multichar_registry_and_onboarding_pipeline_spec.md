---
title: Zoetrope 多角色注册表与 Live 2.0 一键追加角色管线规范（#098–#101）
description: Unified N-character registry (assets/characters/characters_index.json
  + garments/character_registry.py + web/character_registry.js), zero-bpy --manifest-only
  live metadata, frontend capability gating & N-char original sizing, parameterized
  Hunyuan3D head grafting, and resumable scripts/add_character.py onboarding CLI (#098-#101).
date: '2026-12-30'
---

# Zoetrope 多角色注册表与 Live 2.0 一键追加角色管线规范（#098–#101）

- **生效日期**：2026-12-30
- **关联任务**：`#098`（统一角色注册表 + 后端解耦 + `--manifest-only`）、`#099`（前端多角色数据驱动 + 能力门控 + N 角色原码拟合）、`#100`（3D 头模嫁接通用化 + `scripts/add_character.py`）、`#101`（端到端与浏览器验收 + 知识沉淀）
- **核心模块**：`assets/characters/{characters_index.json,character_spec_template.json}`、`garments/character_registry.py`、`garments/{character_profiles.py,export_live_assets.py,cloth_sim.py,hd_sheets.py,skin_tone_align.py,bake_layered_reels.py,graft_hunyuan_head_3d.py,build_anime_head_3d.py}`、`parts/accessory_sockets.py`、`pipeline/{asset_store.py,garment_gen.py}`、`contracts/{visual_state.py,visual_state_v1.schema.json}`、`server.py`、`scripts/add_character.py`、`web/character_registry.js` 及 17 个前端模块

---

## 1. 单一真相源（Single Source of Truth）

- **注册表文件**：`assets/characters/characters_index.json`（`schema_version: "1.0"`, `default_character: "xiaoan"`），记录所有角色的：
  - 基础身份：`id`（正则 `^[a-z][a-z0-9_]{1,31}$`）、`short_label`、`label`、`builtin`（内置 `xiaoan`/`kaelina` 不可被普通 API/CLI 覆盖或删除）；
  - 素体与体测：`mannequin_preset`、`default_head_body_ratio`、`height_m`、`body_metrics`（`height_m, bust_cm, underbust_cm, bust_diff_cm, waist_cm, hip_cm`）；
  - 能力矩阵：`capabilities`（`offline_640p`, `head_2d`, `dual_hair_3d`, `has_fox_ears`, `has_tail`, `expression_sprites`）；
  - 视觉与管线参数：`skin_fallback_rgb`、`expression_profile`、`hd_palette`、`wardrobe_template`（新角色默认 `"standard_modern"`，零手写 Python 图层定义）、`head_graft`、`primary_reel_id`。
- **后端访问层**：`garments/character_registry.py`（纯 Python、零 `bpy` 导入，线程安全缓存 + `reload_registry()` + 原子写盘 `.tmp` + `os.replace`），并内置 `derive_default_expression_profile`、`derive_hd_palette_from_spec`、`build_character_profile_from_registry` 三大合成器。
- **HTTP 出口**：`server.py` 提供只读 `GET /api/characters`（`Cache-Control: no-cache, no-store, must-revalidate`，写方法返回 `405`），同时 `/assets/characters/*` 携带 `no-cache` 头。

---

## 2. Live 2.0 专属角色契约（免 2D 精绘头 / 免 640p 离线灯筒 / 免手绘表情）

- **零 `bpy` / 零 Cycles 元数据出口**：`garments/bake_layered_reels.py --manifest-only --character <char> --register-index` 直接在纯 Python 进程中生成 `assets/layered_reels/<char>_full_body_idle_breathe/layered_reel.json`（`schema_version: "3.1"`, `cell_width: 640`, `live_only: true`, `has_2d_frames: false`, `head_2d_pack: null`, `head_anchors_2d: null`），透传 `live_only`/`has_2d_frames` 至 `layered_reels_index.json`，且**严禁将 `live_only: true` 条目写入 `assets/reels/reels_index.json`**。
- **前端能力门控（`web/character_registry.js` + `web/head_expression_controller.js` + `web/live_stage_controller.js`）**：
  - 启动时同步引导内置 `xiaoan`/`kaelina`，异步拉取 `/api/characters`（自动回退 `/assets/characters/characters_index.json`），并通过 `syncCharacterDomControls(document)` 动态追加新角色的顶栏切换按钮、衣橱角色筛选与抽屉下拉框（保留 `index.html` 静态双角色标签与 100% `<label for="...">` 无障碍契约）。
  - `getCharacterCapabilities(charId)` 自动推导 `supportsOfflineReel` 与 `supports2dHead`：切换至 `live_only` 角色时自动回落至 `renderMode = "live"` 与 `turntableHeadMode = "3d_anime"`，并禁用离线灯筒与 2D 精绘头按钮（附中文 tooltip）；内置 `xiaoan`/`kaelina` 两项能力保持全开。
- **DAG 叶子红线**：`web/asset_registry.js` 必须保持**零 `import` 的 DAG 叶子模块**（`#061` 硬不变量）；由 `web/character_registry.js` 单向导入 `syncAssetRegistryCharacters` 推送角色列表，严禁在 `asset_registry.js` 中反向导入 `character_registry.js`。
- **N 角色原码拟合泛化（`web/wardrobe_stack_engine.js`）**：`computeCrossCharOriginalSizing` 改由 `getCharacterMetricsMap()`（`height_m` / `bust_diff_cm` / `hip_cm`）连续计算 Oversize/Undersize，严格保留 `#094`/`#095` 臀峰下方缩放锚点（`0.50`/`0.52`/`0.68`）、底裤单调防穿模净空与 `xiaoan <-> kaelina` 100% 精确数值回归。

---

## 3. 3D 头模嫁接通用化与一键追加 CLI（`scripts/add_character.py`）

- **全参数化 3D 头嫁接（`garments/graft_hunyuan_head_3d.py`）**：
  - 所有角色相关常量收敛为 7 段可深合并 JSON 配置 `HunyuanHeadGraftProfile`（`alignment`, `sculpt`, `segmentation`, `face_base_erase`, `hair_cleanup`, `normals_and_ao`, `dynamic_face_expr`），内置 `"generic_anime"`、`"xiaoan"`、`"kaelina"` 基底预设，支持 `--graft-config <json>` 或自动读取 `characters_index.json` 的 `head_graft`。
  - 通用发色分离 `classify_hair_vs_skin_rgb(..., mode="auto_vs_skin")` 支持黑/棕/金/粉/红/银/紫/蓝发与冷暖肤色分离；通用瞳孔检测 `detect_iris_centroids(..., mode="non_skin_dark_centroid")` 支持任意瞳色；同时完整保留 `"xiaoan_silver"`/`"kaelina_purple"` 与 `"emerald"`/`"amethyst"` 原有精确模式与 `#087` 颈圈 0.000mm 焊接保护。
- **一键断点续跑编排器（`scripts/add_character.py`）**：
  - 配置模板：`assets/characters/character_spec_template.json`。
  - 10 步全链路：`register → mannequin → head_colab → live_assets → graft_head → sockets → skin_and_sheets → expressions → manifest → verify`；
  - 3 种头部输入模式：`--head-glb <path>`（现成 3D 头）、`--front-image --side-image --back-image`（直连复用 `colab/generate_exotic_3d_hunyuan.py --model-backend hunyuan3d_2mv`）、`--procedural-head`（调用 `build_anime_head_3d.py` 通用程序化兜底）；
  - 快速迭代参数：`--retune-head`（仅重跑 `register → graft_head → sockets → skin_and_sheets → verify`）、`--from-step`、`--only-step`、`--dry-run`、`--unregister <id>`（拒绝删除 `builtin: true`）；所有 Blender 子进程自动注入 `CYCLES_METAL_DISABLE_BINARY_ARCHIVES=1`。
