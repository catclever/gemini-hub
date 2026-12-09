---
id: modularize_runtime_and_miners_architecture_026
title: 拆分 base.py 与胶囊大文件，重构 runtime 与 miners 模块化目录并解除 play.py 倒置依赖
status: completed
priority: high
tags:
- refactor
- architecture
- v2.4
session: conversation://e02c0866-cacc-4eaf-bc23-76882d35b565
---

# 拆分 base.py 与胶囊大文件，重构 runtime 与 miners 模块化目录并解除 play.py 倒置依赖

## 任务目标与背景
执行代码整理 Phase 4：(1) 将 6,561 行 pipeline/backends/base.py 按职责模块化拆分为 pipeline/runtime/{slices,chat_window,gearbox,plasticity,bundle_io,backend_abc}.py，保持 pipeline.backends 公开符号 100% 向后兼容导出，统一 soul_assembler 与 bundle_io 的 manifest 序列化逻辑；(2) 从根目录 play.py 抽离可编程引擎至 pipeline/runtime/player.py（根 play.py 瘦身为轻量 REPL 外壳并保留兼容导出），解除 forge.py 与 evaluate.py 对根脚本的倒置依赖；(3) 将扁平离线制卡模块组织入 pipeline/miners/（含 style_miner, cognition_miner, soul_assembler, bridges/, 以及拆分为 schema/linter/prompts/world_miner/overlay_miner 的 capsules/ 子包，原 pipeline/* 路径保留轻量兼容重导出）；(4) 升级 pyproject.toml 至 v2.4.0 并同步更新 colab_qwen35_v2_factory.ipynb 及 test_evaluate_v2.py 断言。参考 KB: two_engine_chassis_and_four_slot_charter.md, slot4_concepts_v2_capsule_data_layer_spec.md。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量与功能验证**：合并 48 个模块化重构文件后执行全量单元测试 `uv run --no-sync python -m unittest discover -s Tests -v`（BypassSandbox 启用 Metal GPU）：**Ran 135 tests in 3.403s — OK (`0` errors, `0` failures, `0` skipped)**。
- **架构重构成果**：
  - 将 5,286 行 `pipeline/backends/base.py` 与 `play.py` 引擎拆分为 `pipeline/runtime/{slices,chat_window,gearbox,faceted_probe,plasticity,bundle_io,backend_abc,player}.py`，统一 `manifest.json` 序列化并解除 `forge.py` / `evaluate.py` 对根目录 `play.py` 的倒置依赖；
  - 将离线制卡体系归位至 `pipeline/miners/`（含 `style_miner.py`、`cognition_miner.py`、`soul_assembler.py`、专门预留槽 3 的 `attitude/` 模块、`bridges/` 及拆分为 `schema/linter/prompts/stage_splitter/world_miner/overlay_miner` 的 `capsules/` 子包），原有 `pipeline/*.py` 保留向后兼容薄门面；
  - 升级 `pyproject.toml` 至 `2.4.0`（含 `[project.scripts]` 命令行入口），同步更新 `notebooks/colab_qwen35_v2_factory.ipynb` 与 `Tests/test_evaluate_v2.py`。
