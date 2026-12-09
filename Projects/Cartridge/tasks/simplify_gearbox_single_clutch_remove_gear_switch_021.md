---
id: simplify_gearbox_single_clutch_remove_gear_switch_021
title: 移除 Gearbox 多档位选择开关，收口为唯一去壳离合器引擎
status: completed
priority: high
tags:
- gearbox-v2
- cleanup
- single-clutch
session: conversation://80e15f0d-0a59-4212-b0b2-7aa8bd1e1e0a
---

# 移除 Gearbox 多档位选择开关，收口为唯一去壳离合器引擎

## 任务目标与背景
清理 `Cartridge` 中的多档位 `Gearbox` 选档开关（移除 `--gear`、`set_gearbox_gear`、`/gearbox gear`、`gearbox_gear`、`STANDARD_GEARBOX_GEARS` 与多档分支），收口为仅支持每语种唯一 `"P_prose"` 去壳离合器（`format="gearbox_v2_clutch"`），并同步更新 `Qwen3-8B_george_weasley_v2_3_poc` 权重包与 `manifest.json`。保持 Turn-Local Pre-Assistant 槽位、64 步掩码退火与第 4 槽微胶囊协同通路完整兼容。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **改动范围**: `pipeline/backends/base.py`、`pipeline/backends/__init__.py`、`pipeline/backends/mlx_backend.py`、`pipeline/backends/torch_backend.py`、`play.py`、`Tests/test_gearbox_v2.py`、`Tests/test_faceted_concept_capsule_v2_3.py`、`cartridges/Qwen3-8B_george_weasley_v2_3_poc/`（更新 `manifest.json` 及 `gearbox/qwen3_8b_gearbox_v2.safetensors`）。
- **静态扫描**: `rg` 扫描 `pipeline/`、`Tests/`、`play.py`、`compare.py`，仅 `Tests/test_gearbox_v2.py` 内否定校验保留 `"P_laconic"` / `"--gear"` / `set_gearbox_gear` 测试，其余运行与 CLI 层已清零。
- **单元测试**: `uv run --no-sync python -m unittest Tests/test_gearbox_v2.py Tests/test_faceted_concept_capsule_v2_3.py Tests/test_player_v2.py -v` -> `Ran 23 tests in 2.097s - OK`（0 failures / 0 errors / 0 skipped）。
- **真包加载校验**: `load_cartridge_bundle('cartridges/Qwen3-8B_george_weasley_v2_3_poc')` 验证 `format_id == 'gearbox_v2_clutch'`、`langs == ['en', 'fr', 'ja', 'zh']`、`available_gears() == ['P_prose']`，全部 4 条轨道 `[16, 4096]` `p_soft` 张量有限性通过。
- **交付轨迹**: 本地工作区已就绪待用户确认后 commit；关联归档见 `/Users/kael/Desktop/magician_gearbox_multigear_archive_2026-12-01.zip`。

- **Commit 交付**: `main` @ `84d275d6dda1c389fb4b614a72f3ad3296366a46` (`7 files changed, 8054 insertions(+), 532 deletions(-)`, 精准提交 Gearbox 与双后端/Play/Tests 7 个文件，本地已提交未推送，工作区其余 WIP 文件未受影响).

- **Push 交付**: 已推送至远端 `origin` (`https://github.com/catclever/Cartridge.git`) `main`: `306fe19..84d275d`.
