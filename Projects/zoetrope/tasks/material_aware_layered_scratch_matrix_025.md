---
id: material_aware_layered_scratch_matrix_025
title: Stage 4A：分材质层级划痕路由矩阵（布料撕裂 / 丝袜抽丝 / 皮革刮花 / 皮肤伤痕）
status: completed
priority: medium
tags:
- battle-damage
- stamps
- shaders
- material-routing
session: conversation://e51e510c-0206-40cc-8a02-f7012c4435ac
---

# Stage 4A：分材质层级划痕路由矩阵（布料撕裂 / 丝袜抽丝 / 皮革刮花 / 皮肤伤痕 · Live 2.0 对齐版）

## 任务目标与背景
基于 `#039–#041` 舞台整合后的 **Live 2.0 默认引擎（实时骨骼 G-Buffer 拾取与渲染）与 10 模块 ESM 架构**（同时向下兼容次级 `reel` 2D 离线灯筒模式），细化不同材质服装与皮肤层被「指哪打哪划痕」点击划伤时的**差异化视觉破坏表现与破口穿透规则**，让每一层材质都具备真实可信的战损质感。

## 架构对齐与核心设计（适配 Live 2.0 免重烘）

### 1. 免 2D 重烘材质分类声明（`damage_material_class`）
- **零 685MB 灯筒重烘铁律**：严禁为了补充材质字段重烘 2D 离线灯筒。在 `parts/part_spec.py` 与前端 `web/wardrobe_state.js` 中维护各槽位/部件/款式的默认 `damage_material_class` 映射表，同时支持 `layered_reel.json` 图层级或 `variants[]` 款式级同名字段覆写（并预留给后续「看图生成衣服」管线自动打标接入），使 **Live 2.0（默认）** 与 **2D 灯筒（次选）** 双模式即刻生效。

### 2. 四大材质路由矩阵与穿透拾取规则
1. **机织布料层（`woven_fabric`：`top` / `bottom` / `outerwear` 常规衬衫、水手服、百褶裙、长裤等）**：
   - 表现：利刃划口、撕裂破洞、不规则焦墨外缘与线头毛边（`fray`）。
   - 穿透：**允许二次点击破口穿透**至下层内衣或皮肤。
2. **针织/丝袜/蕾丝透肤层（`knit_sheer`：`legwear` 过膝袜 / `underwear_top` / `underwear_bottom` / 蕾丝吊带等）**：
   - 表现：**抽丝钩破 / 竖向脱丝梯纹（Laddered Run）** 与弹性拉伸半透露肤，而非生硬几何剪口。
   - 穿透：重度脱丝破洞核心区**允许二次点击穿透**至下层皮肤；轻度抽丝半透丝线区保留半透遮挡。
3. **硬质皮革/鞋履层（`leather_rigid`：`footwear` 皮鞋/长靴及硬质皮具配饰）**：
   - 表现：表面**刮花擦伤、高光/粗糙度变糙与擦痕暗部**（**不镂空穿洞**）。
   - **穿透拦截铁律**：在 `web/damage_stamps.js`（`isLayerDamagePixelTorn` / `pickTopmostHitFromCandidates`）及 Live（`_pickTopmostLiveHitAtStagePoint`）/ Reel 拾取链路中，非穿洞型皮革刮花**严禁触发二次点击破洞穿透**（杜绝刮花皮靴后第二下穿过皮靴抓伤脚背皮肤）。
4. **裸露皮肤层（`skin`：`body_base`，含直击裸露皮肤或经上层真破洞穿透命中）**：
   - 表现：自动切换为**红痕抓伤、咬痕、吻痕、淤青与水渍高光**（写入 `layer0_marks`）。

### 3. 模块边界与 WebGL2 红线约束
- **ESM 模块落点（严禁塞回薄壳 `web/player.js`）**：
  - `parts/part_spec.py` & `web/wardrobe_state.js`：材质类别映射与 `variants[]` 覆写解析；
  - `assets/stamps/` & `assets/stamps/stamps_index.json`：扩充竖向抽丝梯纹、蕾丝撕裂、皮革刮花透明 PNG 印章；
  - `web/damage_stamps.js` & `web/damage_controller.js`：命中材质自动路由印章集、Canvas 通道编码与非镂空层穿透拦截；
  - `web/shaders.js` + `web/live_stage_controller.js` + `web/reel_engine.js`：向 Pass 1 注入当前绘制图层的 `u_damageMaterialClass` 并实现四类破坏着色分支。
- **采样器与贴图铁律**：
  - 严守 Pass 1 **`<= 8` 纹理采样器硬上限**（严禁新增 `sampler2D` 槽位！在现有单张逐层 `u_layerDamage` RGBA 通道内编码镂空度、毛边/抽丝丝线/刮擦粗糙度与湿水暗痕）；
  - 逐层破损纹理必须保持 **`mipmap: false`** 与 `UNPACK_PREMULTIPLY_ALPHA_WEBGL = false`（Straight-Alpha），防止 mipmap 吞没细抽丝梯纹与划口。

## 前置依赖与参考规范
- **前置依赖**：`#013`、`#020`、`#023`、`#040`（均已完成；与 `#027`、`#047` 零资产冲突，可随时独立派发）
- **参考规范**：
  - `kb/zoetrope_stage_consolidation_and_modular_architecture.md`
  - `kb/zoetrope_live_gbuffer_and_per_preset_cloth_morphs_spec.md`
  - `kb/zoetrope_phase21_tailored_wardrobe_and_depth_interaction_spec.md`
  - `kb/zoetrope_stage4_actions_watercolor_and_three_layer_spec.md`
  - `kb/graveyard/zoetrope_stage4_animation_and_shader_pitfalls.md`

## 交付验收清单
- [ ] 扩充 `assets/stamps/` 丝袜竖向抽丝梯纹、蕾丝钩破与皮革刮花 PNG 印章并注册于 `stamps_index.json`
- [ ] 在 `parts/part_spec.py` 与 `web/wardrobe_state.js` 建立免重烘 `damage_material_class` 映射（支持款式级 `variants[]` 覆写）
- [ ] 在 `web/damage_stamps.js` / `web/damage_controller.js` / `web/shaders.js` / `web/live_stage_controller.js`（及 `reel_engine.js`）实现分材质破坏着色与 `leather_rigid` 二次穿透拦截（严守 Pass 1 `<= 8` samplers 与 `mipmap: false`）
- [ ] 补齐专项单测并在 Live 2.0 主舞台实机验收：上衣撕裂毛边、过膝袜竖向抽丝、鞋面刮花不穿洞、破口二次点击穿透皮肤红痕四类表现互不串层

## 架构边界与未来下游玩法地基预留（2026-12-30 确认）
> Zoetrope 保持「角色身体与材质的物理反应 + 视觉表现引擎」定位，工具/手法识别/痛感数值/反应编排留给下游玩法层；本任务在零玩法污染前提下顺手预留以下 3 项低成本接口地基：
1. **命中结果结构化**：Live 与 Reel 拾取返回的 hit 补齐 `materialClass`（解析后的 `damage_material_class`）与 `piercedFrom`（穿透链路数组/元信息，记录经由哪些破损层穿透命中当前层），便于未来直接暴露 `window.ZoetropeDamage.pickSurfaceAt()`。
2. **痕迹/破损数据结构向前兼容**：`damage_stamps.js` 的 tear / mark schema 向前兼容可选 `aspect_ratio`（支持拉伸长条划痕/未来鞭痕）、`severity`、`intensity` 与透明叠加自然加深（`layer0_marks` 多次同位叠加自然变深而非死盖），以及透传可选 `source_tool` 元数据（引擎不解析语义）。
3. **严格逻辑隔离**：禁止在 `damage_controller.js` 中硬编码任何工具规则、手法速度公式或「受击自动切表情」业务逻辑；保持 `web/player.js` 46 个 named exports 与 `window.ZoetropeStage` 34 个冻结方法不变。

## 验证结论
1. **自动化单测（沙盒全量回归 + 实机修 bug 复验）**：
   - 合并前全量回归（`test_material_scratch_matrix_025` + `test_three_layer_damage` + `test_stage_consolidation` + `test_parts_library` + `test_stacking_morph_decouple_and_depth_086` + `test_unified_stage_and_stamps` + `test_focus_stage_and_stroke_073`）：**46/46 PASS（5.736s，0 回归）**；验证 Pass 1 严格 `<= 8` 采样器、`mipmap: false`、`web/player.js` 46 exports / `window.ZoetropeStage` 34 冻结方法零破坏。
   - 实机视觉验收期间发现并修复 `stocking_run` 竖向 PNG 在竖划 `angle_rad = π/2` 时被误旋为横向的问题（改为沿针织竖向纹理 wale 微倾 `±10°` 贴合 + 竖向 `aspect_ratio` 拉伸），补齐单测断言后 `.venv/bin/python -m unittest -v Tests/test_material_scratch_matrix_025.py` **6/6 PASS（0.922s）**。
2. **Live 2.0 Chrome WebGL2 实机视觉验收（`http://127.0.0.1:18090/?qa=25v2`，118 FPS，0 console errors）**：
   - `woven_fabric`（`top_puff_sleeve` / `bottom_skirt_a_line`）：斜划破口带毛边，破口中心二次点击穿透至 `inner_top_camisole`；
   - `knit_sheer`（`legwear_overknee_socks`）：双腿竖划/斜划均路由至 `stocking_run`，竖向抽丝梯纹与横向断丝清晰贴腿；
   - `leather_rigid`（`footwear_mary_janes`）：同点二次点击均路由 `leather_scuff`（`non_piercing: true`），鞋面哑光刮花无穿洞且拦截穿透；
   - `skin`（`body_base` 裸露前臂）：同点连击自然透明叠深写入 `layer0_marks`，且全程保持 `表情: 平静`（严格零玩法/表情硬编码污染）。
3. **产物路径**：14 份源码已由 `merger` 备份（`*.bak.*`）合并至主工作区；新增 3 张 512×512 Straight-Alpha 通道印章（`assets/stamps/tears/{stocking_run,lace_tear,leather_scuff}.png`）与 `Tests/test_material_scratch_matrix_025.py`。
