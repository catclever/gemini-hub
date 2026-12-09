---
id: recalibrate_stem_root_anchors_for_drooping_plants_034
title: 升级植物茎基优先锚点算法修复 49 株垂叶整株浮空并同步 DOM 与 Godot 引擎
status: completed
priority: high
tags:
- anchor-calibration
- garden-25d
- godot4
- pipeline
session: conversation://5d790e93-04e6-43ef-b03b-bd7f64dac343
---

# 升级植物茎基优先锚点算法修复 49 株垂叶整株浮空并同步 DOM 与 Godot 引擎

## 任务目标与背景
新增茎基优先 root_anchor 校准算法（优先识别 layer_red 木质主干基部与中央茎冠收敛点，消除下垂叶尖拉偏），回填全库 metadata.json 与 manifest.json，并在 src/garden.js 与 godot/Plant.gd + Garden.gd 中按归一化 root_anchor 对齐地面原点。参考规范: kb/godot4_25d_zen_garden_architecture.md, kb/v3_grounded_plant_asset_generation_spec.md

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

- **质量验收 (Quality Gate)**:
  - 核心算法与管线: `tools/root_anchor_calibrator.py` (`calibrate_root_anchor` B1 木质主干优先 + B2/B3 中央冠层基部回退) 合入 `tools/build_plant_asset.py`、`tools/generate_plant_manifest.py`、`src/garden.js` (`getRootAnchorUV` + `createPlantNodeElement` 精灵偏移)、`godot/Plant.gd` 与 `godot/Garden.gd` (`override_anchor_uv` 与 `root_uv_y` 风摇/阴影锚点对齐)。
  - 单元测试与 Godot 无头验收（合并后一次性运行）:
    - `tools/.venv/bin/python -m unittest -v Tests/test_stem_anchor_and_regen_ingest.py`: **8/8 passed** (1.475s)
    - `tools/.venv/bin/python -m unittest -v Tests/test_manifest_and_ingest.py`: **5/5 passed** (0.795s)
    - `tools/.venv/bin/python -m unittest -v Tests/test_asset_soft_disable_032.py`: **3/3 passed** (0.535s)
    - `tools/.venv/bin/python -m unittest -v Tests/test_godot_manifest_integration_033.py`: **4/4 passed** (1.258s)
    - `node Tests/test_garden_logic.js`: **7/7 passed** (`ALL GARDEN 2.5D LOGIC TESTS PASSED (7/7)`)
  - 全库重算与 Web 包验收: `tools/recalibrate_and_ingest_grounded.py --recalibrate-all` 实测刷新 **383** 个启用物种变体（跳过 79 个停用变体），`src/assets/plants/manifest.json` 保持 `total_species: 383`（例如 B 类 `plant_0351` 锚点校准为 `[0.5178, 0.872]`）。Godot 4.3 `--export-pack Web ../src/godot_web/index.pck` 正常导出，且 PVE `18087/api/assets`、`18088/`、`18088/light_demo.html`、`18088/godot_web/index.pck` 与 `18088/assets/plants/manifest.json` 均返回 HTTP `200`。
  - 视觉抽检: 已通过 Swift 渲染 `scratch/post_fix_b_01.png`、`scratch/post_fix_b_02.png` 全量 49 株 B 类修复效果及 `grounded_fix_verification_showcase.png` 确认绿环与接触阴影准确落回中央茎基。
- **交付轨迹 (Delivery Trace)**:
  - PVE 引擎 (`/root/Projects/psy_garden`) 分支 `ai-botanist-integration` 提交 SHA: `8a30292`（尚未推远端 `origin`）；已清理 `_task_stem_anchor_034` 草稿及 PVE `dev-stem_anchor_034` 会话并完成 Mutagen 对齐。
