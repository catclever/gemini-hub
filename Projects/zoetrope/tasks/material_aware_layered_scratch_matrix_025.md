---
id: material_aware_layered_scratch_matrix_025
title: Stage 4A：分材质层级划痕路由矩阵（布料撕裂 / 丝袜抽丝 / 皮革刮花 / 皮肤伤痕）
status: backlog
priority: medium
tags:
- battle-damage
- stamps
- shaders
- material-routing
session: null
---

## 任务目标与背景（Stage 4A）
在 `#023` 完成统一纯净「指哪打哪」（16-bit Reverse-Z 深度拾取 + 破口穿透 + 逐层独立破损隔离）的基础上，进一步细化不同材质服装与皮肤层被点击划伤时的**差异化视觉破坏表现**，让每一层材质都具备真实可信的战损质感。

### 核心范围：分材质层级划痕路由矩阵（Material-Aware Scratch Matrix）
在 `layered_reel.json` 图层元数据中为各槽位声明 `damage_material_class`，点击命中某图层时自动路由至对应印章集与 Shader 破坏着色分支（严守 `mipmap: false` 与 Pass 1 `<= 8` 纹理单元上限）：
1. **机织布料层**（`woven_fabric`: `top` / `bottom` / `outerwear`）：利刃划口、撕裂破洞、不规则焦墨外缘与线头毛边（`fray`）。
2. **针织/丝袜/蕾丝透肤层**（`knit_sheer`: `legwear` 过膝袜 / `underwear_top` / `underwear_bottom`）：**抽丝钩破 / 竖向脱丝梯纹（Laddered Run）** 与弹性拉伸半透露肤，而非生硬几何剪口。
3. **硬质皮革/鞋履层**（`leather_rigid`: `footwear` / 配饰）：表面**刮花擦伤、反光粗糙度变糙与暗痕**（不镂空穿洞）。
4. **裸露皮肤层**（`skin`: `body_base`，含二次点击破口穿透命中皮肤）：自动切换为**红痕抓伤、咬痕、吻痕、淤青与水渍高光**。

### 前置依赖与参考
- 前置依赖：`#023`、`#013`、`#020`
- 参考规范：`kb/zoetrope_stage4_actions_watercolor_and_three_layer_spec.md`、`kb/zoetrope_phase21_tailored_wardrobe_and_depth_interaction_spec.md`

### 交付验收清单
- [ ] 扩充 `assets/stamps/` 抽丝梯纹、蕾丝撕裂与皮革刮花 PNG 印章并注册于 `stamps_index.json`
- [ ] `web/shaders.js` + `web/player.js` 实现按命中图层材质类自动路由破坏形态与非镂空刮擦着色
- [ ] 实机 WebGL2 验收上衣撕裂、过膝袜竖向抽丝、鞋面刮花与穿透皮肤红痕四类表现互不串层
