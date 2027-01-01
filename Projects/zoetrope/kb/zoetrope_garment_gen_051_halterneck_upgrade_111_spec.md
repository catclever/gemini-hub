---
title: 'Zoetrope #051 图生衣管线挂脖全链路升级与 Pass 1 镂空修复规范 (#111)'
description: '#111 Full #051 Image-to-Garment halterneck pipeline upgrade (Stage A-D,
  UV submask guide, strap rescue, non-zero color_slot, draft template picker, Pass
  1 shaders.js sheetBase.a cutout discard fix) + live Gemini regeneration of custom_underwear_top_7d711193
  & custom_top_e8763d10, 15/15 green tests + Chrome WebGL2 QA.'
date: '2027-01-01'
domain: wardrobe_stacking_ui_physics
---

# Zoetrope `#051` 图生衣管线挂脖全链路升级与 Pass 1 镂空修复规范 (#111)

> **适用模块**：`pipeline/garment_gen.py`、`pipeline/asset_store.py`、`web/index.html`、`web/garment_gen_controller.js`、`web/shaders.js`、`web/wardrobe_controller.js`、`web/live_cloth_gravity_exp.js`、`web/live_gbuffer.js`、`Tests/test_garment_gen_halter_upgrade_111.py`。
> **硬性不变量**：保持 `player.js` 46 命名导出、`ZoetropeStage` 34 / `ZoetropeWardrobe` 8 / `ZoetropeAccessories` 11 冻结接口、`asset_registry.js` 零 import、Pass 1 精确 `8` 采样器、`UNPACK_PREMULTIPLY_ALPHA_WEBGL = false`、100% `<label for>` 与零正 `tabindex`。

## 1. `#051` 管线四阶段原生挂脖升级
1. **Stage A（VLM 识图消歧与色槽修复，`pipeline/garment_gen.py`）**：
   - `_build_analysis_prompt` 增补挂脖分类规则（绕颈/交叉挂脖/露背系带强制分类为 `top_halter` 或 `underwear_halter_bralette`，严禁退回 `top_fitted` / `underwear_bralette`）；
   - 修正 `cutout_alpha` 提示词：明确裸背与细挂脖带已由 3D 网格建模，仅在衣身内部真镂空（水滴洞、蕾丝网洞、胸口交叉带间露肤三角）时开启，且细带与后颈搭扣须保持 100% 不透明；
   - 增补 `color_slot` (`1..4`) 语义与 `SLOT_DEFAULT_COLOR_SLOT` 兜底（严禁返回 `0` 锁定肤色槽导致换色失效）；补齐离线 `LocalStylizedPreviewProvider` 挂脖/文胸/吊带/抹胸关键词启发式。
2. **Stage B（挂脖分色 UV 引导图与画纸契约）**：
   - 新增 `HALTER_PART_IDS`、`HALTER_MIN_GUTTER_PX = 36` 与 `extract_halter_uv_submasks(uv_mask)`（精准切分 `front_strap_mask` / `front_bodice_mask` / `back_nape_mask` / `back_bodice_mask`）；
   - `_render_uv_guide_png` 对挂脖模板用琥珀金色标出细带与后颈搭扣、改用 `1px` 细轮廓线避免吞噬 18–22px 细带，并在岛外打印 `FRONT STRAPS`、`NAPE TIE/CLASP`、`OPEN BACK (EMPTY)`、`LOW BACK BAND` 标注；`_build_sheet_prompt` 注入专属 `HALTERNECK UV LAYOUT CONTRACT`。
3. **Stage C（后处理细带防消失 + 资产库 + 运行时补漏）**：
   - `postprocess_generated_sheet(..., part_id=None)` 在挂脖模式下保护 `front_strap_mask | back_nape_mask` 不被 `cutout_alpha` 误删，对空白/误抠细带像素用前带中位色（或上衣身边缘色）强制补实 `alpha=255`，同时完整保留衣身内部镂空，并执行 `>= 36px` 边缘扩张；新增 `regenerate_existing_wardrobe_item_sheet(...)` 支持保留原 `id` 原地重绘升级；
   - `AssetStore.create_wardrobe_item` / `update_wardrobe_item` 禁 `color_slot=0`，且改 `part_id` 时同步刷新 `xiaoan_*` 叠穿元数据并重烘 `sheet_surf.webp`（保证 `G!=0, glow_max==0`）；
   - 补齐 3 处前端挂脖遗漏：`wardrobe_controller.js` (`underwear_halter_bralette -> underwear_top`)、`live_cloth_gravity_exp.js` (`_UPPER_GARMENT_RE`)、`live_gbuffer.js` (`_SOFT_JIGGLE_FITTED_PARTS` 加 `top_halter`)。
4. **Stage D（草稿栏模板切换与主舞台 Pass 1 Straight-Alpha 镂空修复）**：
   - `web/index.html` + `web/garment_gen_controller.js` 在草稿预览栏新增 `#garment-gen-draft-part` 3D 模板下拉框，支持切换模板后直接「🔄 微调重绘」；
   - **关键修复 `web/shaders.js`**：在 `evaluateZoetropeForeground` 中正式接入 `sheetBase.a`（`u_isBodyBase > 0.5` 豁免；`sheetAlpha < 0.04` 置 `res.torn = true` 丢弃片元，半透明蕾丝通过 `res.alpha *= sheetAlpha` 透出底层 3D 素体真实肌肤与 SSS，零新增采样器/Uniform）。

## 2. 两件自定义挂脖装原地重绘与实景验收
- **`custom_underwear_top_7d711193`（紫蕾丝黄边挂脖文胸 → `underwear_halter_bralette`）**：
  - 新版 Gemini VLM 自动识别 `part_id="underwear_halter_bralette"`, `color_slot=2`, `cutout_alpha=true`；
  - 重绘后前挂脖带 `100.0%`、后颈带+金扣 `100.0%` 不透明，中央水滴镂空透出真实 3D 肌肤，去除旧版伪竖肩带与多画的黄布裙摆，`sheet_surf.webp` `G∈{0,2}, A_max=0`。
- **`custom_top_e8763d10`（浅粉交叉挂脖一字肩短衣 → `top_halter`）**：
  - 新版 Gemini VLM 自动识别 `part_id="top_halter"`, `color_slot=2`；
  - 开启 `cutout_alpha=true` 重绘后前挂脖带 `100.0%`、后颈搭扣 `100.0%` 不透明，胸口交叉带之间三角镂空真实透出 3D 肌肤与翻折甜心领，低露背平滑自然，`100%` 下拉坍塌完整丝带垂落裙前。

## 3. 验收基线
- 自动化单测：`Tests/test_garment_gen_halter_upgrade_111.py` (6/6) + `Tests/test_garment_gen_backend_051.py` (5/5 含实时 HTTP 路由) + `Tests/test_garment_gen_web_051.py` (4/4) → **15/15 全部通过**；
- Chrome WebGL2 3D 实景复检：`qa_111_renders_r3/sheet_111_custom_halters.png`，`console_errors = 0`、`failed_requests = 0`。
