---
title: Zoetrope 全上装按领口/版型差异化下拉坍塌与肩带物理规范 (#109)
description: '#109 Archetype/neckline-differentiated pull-down & strap XPBD spec:
  2-stage state_front_collapse morphs for top_halter/underwear_halter_bralette/underwear_bralette,
  GARMENT_PULLDOWN_PROFILES (11 templates, stage-drag-only release settle vs exact
  slider), sailor blouse collar lock vs puff sleeve off-shoulder, cardigan wide-open
  chain fix, #070 sleeveless exemption fix, #086 upper innerHalfOffDamp wiring, 25/25
  green tests + Chrome WebGL2 dual-char QA.'
date: '2026-12-31'
domain: wardrobe_stacking_ui_physics
---

# Zoetrope 全上装按领口/版型差异化下拉坍塌与肩带物理规范 (#109)

> **适用模块**：`garments/state_engine.py`、`garments/export_live_assets.py`、`web/live_cloth_xpbd.js`、`web/live_cloth_restraint.js`、`web/live_gbuffer.js`、`web/wardrobe_state.js`、`web/garment_thumb_renderer.js`、`web/live_stage_controller.js`、`web/ui_bindings.js`、`Tests/test_archetype_pulldown_physics_109.py`。
> **核心原则**：零新增前端 UI 控件；严格保持 `web/live_cloth_xpbd.js` 纯 ES DAG (`["./math3d.js"]`)、`web/asset_registry.js` 零 import、`player.js` 46 / `ZoetropeStage` 34 / `ZoetropeWardrobe` 8 / `ZoetropeAccessories` 11 冻结接口与 Pass 1 8 采样器 / `staticVao` 15 属性上限。

## 1. 离线二段前翻坍塌形变（3 模板，双角色 6 个 GLB）
在保留原有 `state_half_off`（Stage-1 上缘微剥/滑肩）及比特一致 `uv_sha256` 的前提下，新增 Stage-2 **`state_front_collapse`**（同步接入 `HALFOFF_AO_MORPH_CANDIDATES` 烘焙 `COLOR_0.b` 折痕 AO）：
- **`top_halter`**：`stops = [0.32, 1.0]`（左/右单肩 `[0.30, 0.55, 1.0]`），前襟完整翻折坍塌至腰上/下胸围 `y_norm ∈ [0.647, 0.652]`；
- **`underwear_halter_bralette`**：`stops = [0.28, 1.0]`，三角罩杯坍塌至下胸带 `y_norm ∈ [0.677, 0.679]`；
- **`underwear_bralette`**：`stops = [0.50, 1.0]`，肩带先于 `0%–50%` 滑出三角肌，罩杯再于 `50%–100%` 失张坠至下胸带 `y_norm ∈ [0.680, 0.682]`。

## 2. 按领口/版型差异化下拉与肩带物理表（`GARMENT_PULLDOWN_PROFILES`）
定义于 `web/live_cloth_xpbd.js`（`#051` 自定义变体自动继承基础 `partId`），并遵循**仅舞台直接拖拽触发松手失重自滑/回弹，右栏滑条保持 100% 精确调校**：
- **挂脖装（易掉·失重坍塌）**：`top_halter`（`dragSpanPx=122`, `>32%` 重力自滑至 `1.0`, `<14%` 回扣 `0`）、`underwear_halter_bralette`（`108`, `>26%` 自滑至 `1.0`, `<12%` 回扣）；
- **无肩带抹胸（过胸峰失守）**：`inner_top_tube_top`（`156`, `<30%` 弹性回弹, `>46%` 滑落至 `1.0`）；
- **双肩带无袖（4 款独立差异化）**：`underwear_bralette`（弹性回扣 `<42%` + `>58%` 罩杯下坠至 `0.90`, `bend=3.6e-2` 软化 U 环）、`inner_top_camisole`（丝滑易脱 `>35%` 溜至 `0.84`）、`top_fitted`（宽带牢靠无自滑，`0.52` 轻吸附）、`dress_camisole_mini`（裙重慢坠 `>48%` 至 `0.86`）；
- **前开襟/领扣外套**：`outerwear_cardigan`（`0.55` 敞襟卡点 + 三段链）、`outerwear_cloak`（`>45%` 滑至 `0.78`）；
- **套头闭合有袖（按领口区分）**：
  - `top_sailor_blouse`（窄闭环 V 领 + 领片）：拓扑锁止于 `["state_collar_loose"]`（`maxHalfOff=0.22`, `dragSpanPx=260`），舞台下拉松手弹性回弹归零并单次 Toast 提示；
  - `top_puff_sleeve`（宽方领一字肩）：保留完整下拉与 `#070` 三段手臂硬停束缚。

## 3. 3 大联动 Bug 修复与实模护栏
1. **开衫 `resolveHalfOffChain` 自动合拢修复**：`outerwear_cardigan` `"center"` 链切换为 `["state_collar_unbuttoned", "state_front_open", "state_wide_open_arm_crook"]`（`stops=[0.24, 0.55, 1.0]`），滑向肘弯全程保持前襟大敞。
2. **`#070` 无袖误锁手肘修复**：`isSleeveless` / `isClosedSleevedUpperGarment`（`live_cloth_restraint.js`、`live_gbuffer.js`）补齐 `"halter"` 与 `"top_fitted"` 豁免。
3. **`#086` `innerHalfOffDamp` 接线**：`live_stage_controller.js:setLiveMorphWeight` 对上装层（`underwear_top` / `inner_top` / `top`）生效 `0.45` 阻尼上限，避免闭合外衣罩住时内层坍塌反穿（保留下装 `#086 test_02` 基线）。
4. **挂脖 `state_front_collapse` 丝带前缘净空与 `0.2` 过渡稳定**：`top_halter` `0.2` 贴肤间隙 `+0.25 mm`（`minCos=0.854`）；预计算折叠前缘 `frontRimVerts` 使 `80%–100%` 自由末端丝带自然垂显于折叠衣缘与裙装前方（双角色 `0/23` 重叠）。

## 4. 验收基线
- 实模单测：`Tests/test_archetype_pulldown_physics_109.py` (6/6)、`#106` (5/5)、`#080` (8/8) 合计 **19/19 OK (12.580s)**；`#086` (6/6 OK)；
- 注：`Tests/test_upper_arm_restraint_and_bodice_slide_070.py:test_01:255` 存在与 `#109` 无关的 `#081` 预存夹具失配（`fakeReel` 未置 `app._wornInitialized = false`）；
- Chrome WebGL2 双角色两轮拼图审查（`sheet_109_halter_collapse.png`、`sheet_109_archetypes.png`）：`console_errors = 0`、`failed_requests = 0`。
