---
id: remove_chassis_ism_valve_048
title: 彻底剥离 Cartridge 中净负收益的 Chassis ISM 视角阀
status: completed
priority: medium
tags:
- cleanup
- ism
- v2.7
session: conversation://705a9043-63f8-4e5f-8c90-5cd9c2329172
---

# 彻底剥离 Cartridge 中净负收益的 Chassis ISM 视角阀

## 任务目标与背景
Cleanly remove optional chassis self-limiting ISM perspective valve (#056) from Cartridge runtime, backends, bundle_io, player, config.yaml, chassis/chassis_axes.*, and unit tests, while keeping v2.7 zero-summary BookActivator Slot 2 + #045 dynamic 1D active_delta ortho & Chat User-Span gate latch intact. Record graveyard warning documenting empirical net degradation in OOC-free book-soul dialogue.

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
1. **质量与功能验证**：
   - 草案语法与配置检查：`py_compile` 5 个 Python 文件 exit 0，`pipeline/config.yaml` 解析正常（仅保留 `default_gearbox_by_model` 与 `gearbox_presets_by_model`）。
   - 残留扫描：`rg -n -i "\bism\b|chassis_ism|chassis_axes|ism_valve|ism_hook|ism_enabled|gamma_ism|always_roleplay|gated_with_slots" pipeline Tests chassis` -> `ZERO_RESIDUAL_ISM`。
   - 合并后唯一一次全量 Metal GPU 单测：`uv run --no-sync python -m unittest discover -s Tests -p "test_*.py" -v` -> **`Ran 302 tests in 16.958s — OK`**（`0 failures, 0 errors, 0 skipped`；由 `316` 移除 `test_chassis_ism_valve_046.py` 的 14 条测试后精准为 `302` 条，含 `BookActivator` v2.7 与 `#045` 动态正交/Chat 锁存全绿）。
2. **交付与环境流向**：
   - 已删除 4 个废弃文件：`pipeline/runtime/chassis_ism.py`、`Tests/test_chassis_ism_valve_046.py`、`chassis/chassis_axes.safetensors`、`chassis/chassis_axes_config.json` 及全部 `.bak` / `_task_048` 草案与旧 `.pyc` 缓存。
   - 已更新 6 个源文件：`pipeline/config.yaml`、`pipeline/runtime/bundle_io.py`、`pipeline/runtime/player.py`、`pipeline/backends/mlx_backend.py`、`pipeline/backends/torch_backend.py`、`Tests/test_v2_7_integration_046.py`（未触碰预先存在修改的 `concept_atlas_v2.py` 与 `test_concept_atlas_v2_4.py`）。
   - 已同步知识库：新增 Graveyard `kb/graveyard/ism_hurts_book_soul_dialogue_without_ooc.md`，更新 `kb/book_activator_v2_7_and_chassis_ism_spec.md`。
   - 工作区暂未执行 `git commit / push`。

- **Git Commit**：`fb8463c`（`main`，未推送 `origin/main`；含 `#045`/`#046`/`#048` 共 18 个文件，已排除预先存在的未提交修改 `pipeline/runtime/concept_atlas_v2.py` 与 `Tests/test_concept_atlas_v2_4.py`）。
