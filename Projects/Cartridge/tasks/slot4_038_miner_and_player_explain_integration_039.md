---
id: slot4_038_miner_and_player_explain_integration_039
title: '接入 #038 卡带炼囊单句单事拆句修复与播放器 explain 遥测透出'
status: completed
priority: medium
tags:
- slot4
- concepts_v2
- player
- linter
session: conversation://e02c0866-cacc-4eaf-bc23-76882d35b565
---

# 接入 #038 卡带炼囊单句单事拆句修复与播放器 explain 遥测透出

## 任务目标与背景
承接 #038 在线运行时优化，完善卡带生产层与播放器层接入：
1. 在 `pipeline/miners/capsules/prompts.py`（World Base 挖掘、Persona Overlay 挖掘与双语 LINT_REPAIR_PASS 修复模板）明确加入单句单事短句约束（每句只陈述一个清楚的因果/动作，禁止分号拼接多个无关实体动作）；
2. 在 `pipeline/miners/capsules/world_miner.py` 与 `overlay_miner.py` 中把 `COMPOUND_MULTI_ENTITY_SENTENCE_ADVISORY` 接入 `_REPAIRABLE_ISSUE_CODES` / 自动定向修复路径（或提供清晰的拆句开关，同时保持存量胶囊加载非破坏性兼容）；
3. 在 `pipeline/runtime/player.py` `format_concept_explain_panel()` 中补全 `idf_boosted_ids` 与 `mmr_coverage_exempt_ids` 遥测透出；
4. 实测验证 `#038` 运行时在《小王子》Case 4（含 `persona="小王子"` 与 `persona=None`）上的真机对话改善，同步更新 `FORGING.md` 胶囊质检机制与 `Tests/` 回归单测。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量验证（实测证据）**：
  - `dev` 沙箱单测 25/25 通过；`merger` 无损合入后执行合并后复测 `uv run --no-sync python -m unittest Tests/test_concept_atlas_v2_4_cli.py Tests/test_concept_capsule_v2_4.py Tests/test_concept_atlas_v2_subword_idf_mmr_038.py -v`：**Ran 52 tests in 2.370s — OK（52/52 通过，0 跳过）**；
  - 真机 Case 4（`Qwen3-8B_小王子_v2_6_full_mode_a`, `stage=4`）实测：#038 运行时零重编即在加载期将索引词扩至 203 条，`persona=None` 稳定命中 `s4_forgotten_muzzle_strap`（Top-1，`mmr_coverage_exempt_ids=['s4_sheep_muzzle']`）并在 `style=0.0` 下准确还原原著星铃与玫瑰担忧因果，`persona='小王子'` 稳健命中 `ov_小王子_muzzle_strap_confidence_s4`（`1hop=[]`，0 客观真相漏泄）。
- **交付溯源**：
  - 代码与测试：`pipeline/miners/capsules/{prompts,stage_splitter,world_miner,overlay_miner}.py`、`pipeline/runtime/player.py`、`Tests/{test_concept_atlas_v2_4_cli,test_concept_atlas_v2_subword_idf_mmr_038}.py`；
  - 文档同步：`FORGING.md` 4.4 节已同步 `#038`/`#039` 规则；工作区所有 `#038 + #039` 改动已暂留待验收后一并 Git 提交。
