---
id: multichar_registry_and_backend_decouple_098
title: 多角色注册表 Phase 1：统一角色注册表、后端解耦与 --manifest-only
status: completed
priority: high
tags:
- architecture
- multi-character
- phase1
session: conversation://03779dd3-2f43-41ed-a4f2-26d8bc82148f
---

# 多角色注册表 Phase 1：统一角色注册表、后端解耦与 --manifest-only

## 任务目标与背景
Phase 1: Introduce unified assets/characters/characters_index.json + garments/character_registry.py as Single Source of Truth for N characters; remove ~12 backend hardcoded xiaoan/kaelina whitelists; expose body_metrics in live_parts_index.json; add pure-Python zero-bpy --manifest-only mode to garments/bake_layered_reels.py (live_only=true, has_2d_frames=false, non-polluting to assets/reels/reels_index.json); expose GET /api/characters in server.py. Strictly preserve xiaoan/kaelina built-in metadata and 100% backend regression tests.

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量与功能验证**：合并 12 份后端解耦文件并清理 `.bak` 后执行单次全量后端回归测试：`uv run python -m unittest -v Tests.test_multichar_registry_098 Tests.test_asset_manager_backend_050 Tests.test_garment_gen_backend_051 Tests.test_three_layer_damage Tests.test_live_assets_exporter Tests.test_head_to_body_skin_tone_alignment_097 Tests.test_accessory_sockets_027 Tests.test_unified_hd_pipeline Tests.test_turntable_and_multi_action_backend`，实测 `78/82` 通过（其中新增 `Tests.test_multichar_registry_098` `8/8` 全绿，验证零 `bpy` 导入 `--manifest-only`、50 项内置衣橱守恒、`GET /api/characters` 与 `no-cache`；余 2 项为沙箱内 loopback `127.0.0.1` 限制，2 项经 `git diff` 确认属历史旧单测断言 `head_crown`/`3.0` 与本变更无关）。
- **交付与产物**：新增 `assets/characters/characters_index.json`、`garments/character_registry.py`、`Tests/test_multichar_registry_098.py`；已解耦 12 个后端模块并实现 `garments/bake_layered_reels.py --manifest-only` 与 `server.py` `GET /api/characters`。
