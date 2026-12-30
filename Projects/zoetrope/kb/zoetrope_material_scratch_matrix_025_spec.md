---
title: Zoetrope 分材质层级划痕路由矩阵与下游交互战损边界规范 (#025)
description: '#025 Material-aware 4-class scratch routing matrix (woven_fabric/knit_sheer/leather_rigid/skin),
  zero-rebake Python/JS parity, 3 Straight-Alpha channel PNG stamps, <=8 sampler Pass
  1 shader branches, leather_rigid non-piercing guard, vertical stocking_run wale
  alignment, and downstream interactive gameplay boundary & extensible schema hooks.'
date: '2026-12-30'
domain: battle-damage
---

# Zoetrope 分材质层级划痕路由矩阵与下游交互战损边界规范 (#025)

- **关联任务**：`material_aware_layered_scratch_matrix_025`（已完成验收）
- **核心模块**：`parts/part_spec.py`、`contracts/generate_stamps.py`、`contracts/visual_state.py`、`contracts/visual_state_v1.schema.json`、`assets/stamps/stamps_index.json`、`assets/stamps/tears/{stocking_run,lace_tear,leather_scuff}.png`、`web/wardrobe_state.js`、`web/damage_stamps.js`、`web/damage_controller.js`、`web/gl_utils.js`、`web/shaders.js`、`web/live_stage_controller.js`、`web/reel_engine.js`、`Tests/test_material_scratch_matrix_025.py`

## 1. Zoetrope 引擎 vs 下游玩法层架构边界（2026-12-30 定稿）
- **Zoetrope（物理反应 + 视觉表现引擎）**：负责角色身体与材质的底层光学/着色渲染、穿透仲裁、数据驱动的印章/轨迹绘制、空间命中查询与原子级驱动口（无工具菜单、无手法速度识别、无痛感/羞耻数值、无受击自动切表情硬编码）。
- **下游玩法层（如调教室）**：负责工具目录与音效、手势/挥动速度分类器、`Tool × Gesture × Material → Effect` 因果规则表、角色数值与状态机、以及调度 Zoetrope 原子 API 的反馈编排器。
- **扩展分工**：
  - **新增印章图案**（鞭痕/巴掌印/蜡油滴痕/新裂口）：纯数据驱动（PNG + `stamps_index.json` 注册或下游透传资产），无需改引擎；
  - **新增全新光学行为的物理材质大类**（如未来 `latex_glossy` 漆皮乳胶、`metal_rigid` 金属硬甲）：在 Zoetrope 补齐对应 `u_damageMaterialClass` 枚举与 Pass 1 Shader 分支；
  - **新增工具/手法到损伤组合的映射**：100% 归下游。

## 2. 免 2D 重烘材质分类（`damage_material_class`）
- Python（`parts/part_spec.py` `resolve_damage_material_class`）与 JS（`web/wardrobe_state.js` `resolveDamageMaterialClass`）100% 对齐，零 685MB 离线灯筒重烘。
- 四大规范物理材质大类及 Shader 枚举（`u_damageMaterialClass`）：
  - `0 = woven_fabric`（常规上衣/下装/外套/手套/领饰）
  - `1 = knit_sheer`（过膝袜/丝袜/内衣/蕾丝款）
  - `2 = leather_rigid`（皮鞋/长靴/硬质皮革饰品；兼容 `metal_trim` 别名）
  - `3 = skin`（`body_base` / `layer0_skin`）
- 覆写优先级：`override > wornItem/item_meta (#051 ready) > variant (variants[]) > layer > body_base -> skin > exact part_id > keyword > layer_id default > woven_fabric`。
- `LAYER2_DAMAGE_IDS` 覆盖 `footwear`、`gloves_wrist`、`neckwear`，每层独立 `mipmap: false` Straight-Alpha 破损纹理。

## 3. Pass 1 `<= 8` 采样器通道编码与四类着色分支
- **严格红线**：Pass 1 严守 `<= 8` 纹理采样器（零新增 `sampler2D`），复用 `TEXTURE7`（`u_marksTex`）RGBA 通道且 `mipmap: false`、`UNPACK_PREMULTIPLY_ALPHA_WEBGL = false`：
  - `R`：破洞核心（`> 0.50`）/ 丝袜半透拉伸抽丝区（`0.08..0.48`）/ 皮革表面浅沟（严格 `<= 0.44`，`leather_scuff.png` `max_r = 110 <= 128`）
  - `G`：局部湿水区（所有撕裂/刮花 PNG 严格 `G === 0`）
  - `B`：布料毛边 / 丝袜横向抽丝梯纹与断丝 / 蕾丝网眼勾丝 / 皮革哑光刮擦条纹
  - `A`：`max(R, B)`（Straight-Alpha）
- **穿透仲裁铁律**：
  - `woven_fabric`：`dmg.r > 0.50` 镂空穿洞 + 焦墨外缘与毛边，允许二次点击穿透；
  - `knit_sheer`：核心区（`dmg.r > 0.50`）允许穿透；轻度抽丝（`severity < 0.45` 或 `R <= 120`）保留半透遮挡不穿透；
  - `leather_rigid`：**绝不镂空穿洞**，在 `isLayerDamagePixelTorn`、`pickTopmostHitFromCandidates`、Live/Reel 拾取与 Shader 中四重锁死 `non_piercing`，阻断二次穿透；
  - `skin`：直击或穿透命中写入 `layer0_marks`，有机痕迹采用透明叠加（`<= 0.80` + `source-atop` 加深釉层）自然叠深，医用敷料（`bandage`/`gauze`）保持不透明。
- **竖向针织纹理对齐（`stocking_run`）**：`stocking_run.png` 原生沿竖向（Y）绘制，在 `renderDamageStampsToCanvas` 中严禁直接套用水平约定的 `ctx.rotate(angleRad)`（竖划 `angleRad = π/2` 会把竖向抽丝误旋为横向）；必须锁沿竖向纹理微倾（`waleLean = clamp(cos(angleRad) * 0.16, -0.18, 0.18)`），且 `aspect_ratio` 沿 Y 轴缩放 `(1.0, aspectRatio)`。

## 4. 下游地基预留（冻结 API 零破坏）
- `web/player.js` 保持 **46 个 named exports** 与 `window.ZoetropeStage` **34 个冻结方法**零改动。
- Live/Reel 表面命中结果统一附带 `materialClass` 与 `piercedFrom`（由外向内的穿透层链路数组 `[{ layerId, instanceId, materialClass, u, v }]`）。
- 伤痕/破损 Schema 向后兼容可选 `aspect_ratio`（`[0.25, 4.0]`）、`severity`（`[0, 1]`）、`intensity` 及透传字段 `source_tool`（引擎不解析语义）。
