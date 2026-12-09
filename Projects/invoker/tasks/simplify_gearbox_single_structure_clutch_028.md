---
id: simplify_gearbox_single_structure_clutch_028
title: 归档清理多档位变速箱并收口为唯一纯结构透明去壳离合器
status: completed
priority: high
tags:
- orrery
- gearbox
- cleanup
- single-clutch
session: conversation://80e15f0d-0a59-4212-b0b2-7aa8bd1e1e0a
---

# 归档清理多档位变速箱并收口为唯一纯结构透明去壳离合器

## 任务目标与背景
归档多档位/自定义档位代码与产物并收口 `magician`（`goblins/forage/gearbox_corpus.py` + `orrery/gearbox.py` + 单测）为唯一的纯结构透明去壳离合器（`P_prose`，`format="gearbox_v2_clutch"`）及其唯一基于形式枢轴与裸模实义锚定的蒸馏管线（保留结构超参可调接口）。

约束与验收：
- 多档位代码/资产已先打 zip 归档至桌面 `/Users/kael/Desktop/magician_gearbox_multigear_archive_2026-12-01.zip` 并过检；
- 唯一标准权重包：`vault/sightings/gearbox/qwen3_8b_gearbox_v2.safetensors` + `_config.json`；
- 移除 `P_laconic / P_socratic / P_scene`、`CustomGearSpec`、`--stage 2`、`--stage add-gear`、`--gears`、`--custom-gear`、`--gear-spec`、`--distill-mode`、`score_gear_behavior` 及 legacy `"standard"` 蒸馏分支；
- `GearboxTrack` / `GearboxBundle` 强校验每轨仅含唯一 `"P_prose"` 离合器（拒绝多档包），`GearboxRuntime` 移除 `gear_name` 参数；
- 验证：`goblins.forage.gearbox_corpus --reuse-existing-external` + `.venv/bin/pytest -q` + `.venv/bin/python -W error::RuntimeWarning -m orrery.gearbox --dry-run-smoke` 全绿零警告。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **归档包校验**: `/Users/kael/Desktop/magician_gearbox_multigear_archive_2026-12-01.zip` (`18M`) 经 `unzip -tq` 验证通过（exit 0，包含 `ARCHIVE_README.md`、Commit `163833cac6aec6e04c8973869e4bc42b98d4e6d5` 前代码与全部 12 份历史产物及 `Cartridge` 多档位快照）。
- **单一规范产物校验**: `vault/sightings/gearbox/qwen3_8b_gearbox_v2.safetensors` (`4.1M`, 60 finite tensors, `"format": "gearbox_v2_clutch"`, `zh/en/ja/fr` × single `P_prose` `[16, 4096]` `float32`) + `qwen3_8b_gearbox_v2_config.json` (`4.4K`) 经 `safe_open` 检查通过；`vault/sightings/gearbox/` 内 12 个多档位/旧版文件已删除。
- **语料与代码单测验证**:
  - `.venv/bin/python -W error::RuntimeWarning -m goblins.forage.gearbox_corpus --out-dir vault/corpora/gearbox --langs zh en ja fr --reuse-existing-external` -> `{"dry_run_smoke": false, "out_dir": "vault/corpora/gearbox", "passed": true}`
  - `.venv/bin/pytest -q` -> `160 passed, 2 skipped in 21.45s`
  - `.venv/bin/python -W error::RuntimeWarning -m orrery.gearbox --dry-run-smoke` -> exit 0 (`"stage": "gearbox_v2_clutch"`, `"format": "gearbox_v2_clutch"`, `"clutch": "P_prose"`, 0 `RuntimeWarning`)
- **交付轨迹**: 工作区修改已验收待用户指示 commit；联动任务为 `Cartridge #021`。

- **Commit 交付**: `main` @ `77ff7b37dd50fb858e6c3155fa77aa39a9f13531` (`6 files changed, 1993 insertions(+), 3008 deletions(-)`, 本地已提交未推送).
