---
id: stage_consolidation_live_decouple_and_ui_040
title: 舞台整合 Phase 2+3：Live 零 2D 解耦、player.js 模块拆分与唯一控制面 UI 重构
status: in_review
priority: high
tags:
- stage-consolidation
- refactor
- live-2.0
- ui
session: conversation://38cb688f-3a20-4694-90f0-fc79d0dd7280
---

# 舞台整合 Phase 2+3：Live 零 2D 解耦、player.js 模块拆分与唯一控制面 UI 重构

## 任务目标与背景
阶段 2+3 核心重构与 UI 整合（依赖 Phase 1 合并后启动）：
1. Live 2.0 零 2D 预加载解耦：新增 metadataOnly 元数据加载模式，使 Live 默认启动不拉取 2D 640p uv/aux/depth.webp、不预拉 head2dPack、不阻塞加载 Phase 1 cotton_meadow/silk_cinnabar 老画纸；切角色/机位/款式在 Live 下零 2D 图集请求；切入次级「离线灯筒」或「2D 精绘头」时才按需懒水合。
2. 扶正默认值与清死分支：默认 renderMode="live"、turntableHeadMode="3d_anime"，清除 player.js 中 #033 anime_hair_3d 与 #035 2d_overlay 死分支。
3. player.js（11,976 行）模块化拆分：按职责拆分为 wardrobe_state.js、damage_stamps.js、gl_utils.js、wardrobe_controller.js、damage_controller.js、head_expression_controller.js、reel_engine.js、live_stage_controller.js、ui_bindings.js 及薄壳 player.js（全量保留 named re-exports 与 window.ZoetropeStage 34 个公开 API）。
4. 唯一控制面 UI 大清扫（index.html + styles.css）：Live 模式下隐藏离线 #action-pills/#reel-select/.transport-bar；头部模式收口为「3D 精模头（去实验标签，默认）+ 2D 精绘头」双选；新增 XPBD 实时悬垂布料 UI 开关；以抽屉 01 动态版型卡片连续滑块为唯一衣橱穿脱控制面，清理重叠滑块与隐藏遗留控件。
参考 KB：kb/zoetrope_uv_reel_architecture_and_mvp.md、kb/zoetrope_unified_640p_workbench_and_face_roi_spec.md、kb/zoetrope_live_gbuffer_and_per_preset_cloth_morphs_spec.md、kb/zoetrope_organic_dual_lift_cloth_and_wardrobe_sliders_spec.md、kb/zoetrope_live_xpbd_universal_cloth_anticlip_and_zoned_morph_blend_spec.md、kb/zoetrope_hunyuan3d_fullhead_dynamic_expr_036.md。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
1. **质量与功能验证**：
   - `node --check` 11/11 新建与草稿 JS 模块全部通过；`verify_phase23.mjs` 验证 `player.js` 46 个 named exports、`ZoetropeStage` 34 个公开方法、Live 零 `.webp`/`head2d.json`/`cotton_meadow` 预加载、`<label for>` 100% 配对；
   - 修复拆包遗漏的 3 处导入（`ui_bindings.js` `computeTurntableFrameBlend`、`player.js` `ALL_WARDROBE_PRESETS`、`damage_controller.js` `LAYER2_DAMAGE_IDS`）及 `live_stage_controller.js` 迭代容错后，配合 `#041` 全量测试与实机浏览器验收通过。
2. **交付与环境流向**：本地 `/Users/kael/Projects/zoetrope/web/` 已落地 9 个新 ESM 模块及重构后的 `player.js`、`live_gbuffer.js`、`index.html`、`styles.css`（原文件备份于 `/tmp/zoetrope_bak_040/`）。
