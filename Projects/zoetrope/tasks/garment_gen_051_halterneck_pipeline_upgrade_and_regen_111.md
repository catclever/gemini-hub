---
id: garment_gen_051_halterneck_pipeline_upgrade_and_regen_111
title: '升级 #051 图生衣管线原生支持挂脖并重绘优化两件图生挂脖装'
status: in_review
priority: high
tags:
- garment-gen-051
- halterneck
- custom-wardrobe
session: conversation://430e3bb8-9b80-45c5-829a-e7ff2a0045e4
---

# 升级 #051 图生衣管线原生支持挂脖并重绘优化两件图生挂脖装

## 任务目标与背景
升级 #051 图生衣工坊全链路原生支持挂脖模板（top_halter / underwear_halter_bralette），修复 color_slot=0 换色失效、cutout_alpha 误删细带、UV 引导图与提示词缺失、后处理细带保护与扩张、草稿栏换模板重绘及 3 处前端挂脖正则遗漏；并用升级后的管线从原 ref_input.png 重绘优化两件 Dec 29 绑错旧模板的自定义挂脖装（custom_underwear_top_7d711193 -> underwear_halter_bralette，custom_top_e8763d10 -> top_halter）。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论（待公主实机验收）
### 质量与功能验证
- `#051` + `#111` 后端/前端/着色器全套回归：`Tests/test_garment_gen_halter_upgrade_111.py` (**6/6 OK**)、`Tests/test_garment_gen_backend_051.py` (**5/5 OK**，含实时 HTTP 路由)、`Tests/test_garment_gen_web_051.py` (**4/4 OK**) — 合计 **15/15 通过**（冻结接口与 Pass 1 精确 8 采样器守恒）。
- 真实 Gemini VLM Stage A 自动识图验证：`custom_underwear_top_7d711193` 原生命中 `underwear_halter_bralette` (`color_slot=2`, `cutout_alpha=true`)；`custom_top_e8763d10` 原生命中 `top_halter` (`color_slot=2`)。
- 两件资产原地重绘 UV 覆蓋实测：`custom_underwear_top_7d711193` 前挂脖带 `100.0%`、后颈带+金扣 `100.0%` 不透明、中央水滴镂空保留 (`66.72%`)、`surf G∈{0,2}`；`custom_top_e8763d10` 前挂脖带 `100.0%`、后颈搭扣 `100.0%` 不透明、胸口交叉带三角镂空保留 (`77.89%`)、`surf G∈{0,2}`。
- Chrome WebGL2 3D 实景复检：`qa_111_renders_r3/sheet_111_custom_halters.png`（`console_errors = 0, failed_requests = 0`），两件挂脖装在正面/48°侧/背面均真实透出底层 3D 肌肤、低露背平滑、100% 下拉坍塌与丝带垂落无穿模。

### 交付与环境流向
- 已合入 8 份正式文件（保留 `.bak.111` 备份与 `scratch/backup_111_custom_halters/` 资产备份待验收后清理）：`pipeline/{garment_gen.py,asset_store.py}`、`web/{index.html,garment_gen_controller.js,shaders.js,wardrobe_controller.js,live_cloth_gravity_exp.js,live_gbuffer.js}`；新增 `Tests/test_garment_gen_halter_upgrade_111.py`；归档 `kb/zoetrope_garment_gen_051_halterneck_upgrade_111_spec.md` 与 `kb/graveyard/graveyard_pass1_shader_missing_sheet_alpha_cutout_pitfall.md`。
- 原地更新两件自定义衣橱资产：`assets/custom_assets/wardrobe/items/{custom_underwear_top_7d711193,custom_top_e8763d10}/` 及 `registry.json`。
