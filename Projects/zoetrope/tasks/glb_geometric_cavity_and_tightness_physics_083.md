---
id: glb_geometric_cavity_and_tightness_physics_083
title: Phase 3：基于 .glb 几何特征的内容空间、四级紧绷物理与智能归位引擎
status: completed
priority: high
tags:
- wardrobe
- glb-geometry
- physics
- tightness
session: conversation://ffdf8c26-ef7a-4429-8cf3-ff69658ac786
---

# Phase 3：基于 .glb 几何特征的内容空间、四级紧绷物理与智能归位引擎

## 任务目标与背景
以真实 `.glb` 3D 网格几何特征作为「内容空间」第一性原理真源，构建四级紧绷物理联动与智能归位（Smart Auto-Nest）引擎，替代手写硬编码容量并彻底消除合法叠穿穿模：

### 核心需求
1. **`.glb` 几何特征包络提取（`geo_envelope` · 零重烘、零手填容量）**：
   - 纯 Python 同步器（沿用 `#066`/`#067` `sync_*_in_live_parts_index` 模式，零 `bpy`、不动 `.glb` 字节）读取双角色 `body_base.glb` 与全部服装 `.glb`，按解剖分区（`bust/waist/hips/thigh/calf/upper_arm/forearm`）提取真实距素体毫米净空（`p15/p50/p90`、`y_min/y_max` 及 `state_compressed` 压扁后轮廓），写入 `assets/live_parts/live_parts_index.json`（严格保留既有 `anime_head_3d` / `anime_head_scale` / `fit_profile` / `elastic_bands` / `sockets_3d` / `accessory_rig`）。
   - 前端提供轻量运行期兜底计算器（复用 `#067` 截面器，`WeakMap` 缓存，`~1–2ms`），确保未来 AI/Colab/外部上传的新 `.glb` 无需手填容量自动生效。
   - 反向向 `xiaoan-tamagotchi` 投影兼容的 `capacity / thickness / pressure` 标量。
2. **真实毫米过盈量 Δ_mm 四级物理求解与 Smart Auto-Nest**：
   - 材质仅保留 `fabric_thickness_mm` 与 `stretch_mm` 两项物理量（由 `#066` `GarmentFitProfile` 与材质派生）。
   - 在重叠解剖分区计算真实几何过盈量 `Δ_mm = R_inner_stack - R_outer_cavity`：
     - **Lv 0（合身）**：`Δ_mm <= 0`，保持自然壳层，零额外偏置。
     - **Lv 1（微紧）**：`0 < Δ_mm <= 0.5 * stretch_mm`，内层安全微收（距皮肤 `>= 2.0mm`）+ 外层按实测 `Δ_mm` 贴合撑开 + `#067` 束口张力 `1.20×~1.35×`，UI 亮「微紧」徽章。
     - **Lv 2（紧绷）**：`0.5 * stretch_mm < Δ_mm <= stretch_mm`，自动尝试触发内层 `state_compressed` 压伏后重算；仍紧绷时按 `Δ_mm` 贴合外撑 + 标定 Reverse-Z 深度裕度（`<= 12–18mm`，远小于手臂厚度）+ `#067` 强勒肉（`1.45×~1.75×`，严守 `<= 3.5mm` 安全上限）+ `#065` 弹力束缚收紧，UI 亮「紧绷」徽章与分区毫米提示。
     - **Lv 3（装不下）**：`Δ_mm > stretch_mm`（如紧身T硬套泡泡袖上臂区），禁止外穿：`+叠` 自动走 **Smart Auto-Nest** 插入合法内层（如安全裤自动穿到裙内、紧身上衣自动穿到泡泡袖内），若内外均装不下则拦截并提示具体分区原因与一键替换；`↑/↓` 调层触发 Lv 3 时置灰拦截并提示原因。
   - **不添加「忽略容量限制」调试开关**（保持 UI 纯净）。
3. **红线守恒与真实 `.glb` 零穿模实证**：
   - 严守 Pass 0 `15/16` 属性 / `1` 采样器、Pass 1 `<= 8` 采样器、`UNPACK_PREMULTIPLY_ALPHA_WEBGL = false`、零启动预加载、零每帧 GC、`player.js` 46 exports / `ZoetropeStage` 34 方法 / `ZoetropeAccessories` 11 方法。

### 参考知识库文档
- `~/.gemini/Projects/zoetrope/kb/zoetrope_garment_fit_profile_and_tapered_capsule_066_spec.md`
- `~/.gemini/Projects/zoetrope/kb/zoetrope_volumetric_skin_compression_067_spec.md`
- `~/.gemini/Projects/zoetrope/kb/zoetrope_cloth_pose_bidirectional_restraint_065_spec.md`
- `~/.gemini/Projects/zoetrope/kb/graveyard/garment_heuristic_patch_stacking_and_blind_test_pitfalls.md`
- `~/.gemini/Projects/zoetrope/kb/graveyard/zoetrope_stage4_animation_and_shader_pitfalls.md`

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量验证（Quality Verification）
- **实机 `.glb` 几何穿模实测（`xiaoan_full` & `kaelina_curvy`）**：
  - `inner_top_camisole` 在 `inner_top_tube_top` 内：原始穿模 `406 (15.3%) / 532 (19.9%)` -> **`0 (0.00%)`**（Lv 1 微紧，`underwear_bralette` `0.0mm` 不穿皮肤）；
  - `inner_top_tube_top` 在 `inner_top_camisole` 内：原始穿模 `3722 (74.0%) / 4164 (79.4%)` -> **`0 (0.00%)`**；
  - `bottom_shorts` + `bottom_skirt_a_line`：Smart Auto-Nest 自动将安全裤穿入 A 字裙内层，原始穿模 `175 (15.3%) / 271 (20.2%)` -> **`0 (0.00%)`** 且 `bottom_shorts` `0` 穿皮肤；
  - `top_fitted` + `top_puff_sleeve`：Smart Auto-Nest 将紧身上衣穿入泡泡袖内层，强制上移至泡泡袖外层触发 **Lv 3 拦截**（`↑` 置灰 + 精确分区毫米原因提示）；
  - `bottom_shorts` + `bottom_trousers`：双向 **Lv 3 拦截**，提示区附一键 `[替换为该件]`；
  - `#067` `solveActiveSkinIndentBands`：`tightnessTensionScale=1.65` 显著增强勒肉深度（`> 1.4x`），极端压力仍严守 `<= 3.5mm` 压凹 / `<= 1.4mm` 鼓肉硬护栏；`#065` `deriveGarmentRestraintPairs` 在 Lv 2 紧绷态自动收紧 `elasticityRatio`。
- **合并后 6 套件全量回归**：
  - `uv run python -m unittest Tests/test_glb_cavity_and_tightness_083.py Tests/test_wardrobe_stacking_engine_081.py Tests/test_unified_closet_two_view_082.py Tests/test_volumetric_skin_compression_067.py Tests/test_stage_consolidation.py Tests/test_accessory_multislot_web_061.py -v`（同步更新 `test_wardrobe_stacking_engine_081.py` 中 1 行 Pass 0 双向限幅断言至 `#083` 的 `[-0.0025, +0.0085]`）：**35/35 OK**（`#083` 4/4、`#081` 6/6、`#082` 5/5、`#067` 全绿、`#041` 7/7、`#061` 6/6）。
  - 红线全守：无「忽略容量限制」开关、Pass 0 `15/16` 属性 / `1` 采样器、Pass 1 `<= 8` 采样器、`UNPACK_PREMULTIPLY_ALPHA_WEBGL = false`、冻结 API `46 / 34 / 11 / 8`。

### 2. 交付追踪（Delivery Trace）
- 新增文件：`parts/geo_envelope.py`、`Tests/test_glb_cavity_and_tightness_083.py`。
- 合并落盘：`assets/live_parts/live_parts_index.json`、`garments/export_live_assets.py`、`web/wardrobe_stack_engine.js`、`web/live_gbuffer.js`、`web/live_cloth_xpbd.js`、`web/live_cloth_restraint.js`、`web/live_stage_controller.js`、`web/wardrobe_controller.js`、`web/asset_manager_controller.js`、`web/styles.css`、`Tests/test_wardrobe_stacking_engine_081.py`（原件备份于 `/tmp/zoetrope_bak_083/`，草稿已清）。
- 状态：`in_review`（待公主强刷实机验证效果后统一结项）。
