---
id: multichar_head_graft_param_and_add_cli_100
title: 多角色注册表 Phase 3：3D 头模嫁接通用化与一键追加角色 CLI 编排器
status: completed
priority: high
tags:
- architecture
- multi-character
- phase3
- pipeline
session: conversation://03779dd3-2f43-41ed-a4f2-26d8bc82148f
---

# 多角色注册表 Phase 3：3D 头模嫁接通用化与一键追加角色 CLI 编排器

## 任务目标与背景
Phase 3 (depends on Phase 1): Externalize all is_kaelina branches in garments/graft_hunyuan_head_3d.py into JSON HunyuanHeadGraftProfile with generic auto_vs_skin hair classifier & non_skin_dark_centroid iris detector (preserving exact xiaoan/kaelina profiles); build resumable one-click orchestrator CLI scripts/add_character.py (register -> mannequin -> optional colab Hunyuan3D-2mv / --head-glb / --procedural-head -> live_assets -> graft_head -> sockets -> skin_and_sheets -> procedural expressions -> manifest-only -> verify) with CYCLES_METAL_DISABLE_BINARY_ARCHIVES=1 and --retune-head / --dry-run support.

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量与功能验证**：合并 `garments/graft_hunyuan_head_3d.py` 与 `garments/build_anime_head_3d.py` 后执行单次合并后验证：`uv run python -m unittest Tests/test_multichar_pipeline_100.py Tests/test_anime_head_3d.py -v`，实测 **19/19 全绿**（`test_multichar_pipeline_100.py` 10/10 OK，`test_anime_head_3d.py` 9/9 OK；覆盖 `xiaoan`/`kaelina` 嫁接参数零漂移、`auto_vs_skin` 多发色分离、`non_skin_dark_centroid` 多瞳色定位、`add_character.py --dry-run` 3 种头部模式与 `--retune-head`、`CYCLES_METAL_DISABLE_BINARY_ARCHIVES=1` 自动注入与 builtin 删除防线）。
- **交付与产物**：新增 `scripts/add_character.py`、`assets/characters/character_spec_template.json`、`Tests/test_multichar_pipeline_100.py`；完成 `garments/graft_hunyuan_head_3d.py` 与 `garments/build_anime_head_3d.py` 通用化重构。
