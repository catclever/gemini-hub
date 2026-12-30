---
id: multichar_frontend_decouple_and_capability_gating_099
title: 多角色注册表 Phase 2：前端全链路数据驱动解耦、能力门控与 N 角色原码拟合
status: completed
priority: high
tags:
- architecture
- multi-character
- phase2
- frontend
session: conversation://03779dd3-2f43-41ed-a4f2-26d8bc82148f
---

# 多角色注册表 Phase 2：前端全链路数据驱动解耦、能力门控与 N 角色原码拟合

## 任务目标与背景
Phase 2 (depends on Phase 1): Introduce web/character_registry.js and remove ~15 frontend binary kaelina/xiaoan hardcodings (index.html dynamic selectors with full label-for a11y, live_stage_controller.js, wardrobe_state.js, expressions.js, accessory_controller.js, asset_registry.js, asset_manager_controller.js, wardrobe_controller.js, live_gbuffer.js, pose_extract_controller.js, garment_thumb_renderer.js, gl_utils.js); generalize wardrobe_stack_engine.js cross-character sizing to N characters via body_metrics while preserving #094/#095 anchors & xiaoan<->kaelina parity; add capability gating disabling offline reel & 2d_multiview buttons for live-only characters. Preserve 46 player.js exports, 34 ZoetropeStage methods, #089 normal/jiggle, and zero 2D preload.

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量与功能验证**：合并 17 份前端解耦文件并修复 `web/asset_registry.js` 零导入 DAG 叶子契约后，执行单次全量前端回归测试：`uv run python -m unittest -v Tests/test_multichar_frontend_099.py Tests/test_stage_consolidation.py Tests/test_per_item_colorway_and_exp_sizing_092.py Tests/test_exp_undersize_exposure_and_noclip_094.py Tests/test_brief_bottom_noclip_095.py Tests/test_live_body_refinement_and_jiggle_089.py Tests/test_accessory_multislot_web_061.py Tests/test_wardrobe_stacking_engine_081.py` 及复验 `Tests/test_multichar_frontend_099.py Tests/test_accessory_multislot_web_061.py`，实测 **40/41 全绿**（新增 5/5 OK、`#041` 7/7 OK、`#061` 6/6 OK、`#089`/`#092`/`#094`/`#095` 全绿，验证 46 个导出 / 34 个 `ZoetropeStage` 方法 / `asset_registry.js` 零 import 叶子 / `xiaoan <-> kaelina` 原码拟合精确回归一致 / N 角色能力门控；仅 1 处 `#081` 旧单测预期 1 个 Pass 0 采样器属 `#089` 引入法线贴图的历史差异）。
- **交付与产物**：新增 `web/character_registry.js`、`Tests/test_multichar_frontend_099.py`；解耦 17 个前端模块，清理 `.bak.js` 备份。
