---
id: unified_v2_3_card_forge_pipeline_020
title: 重构端到端统一四真槽制卡总管线（v2.3：Style + Cognition + Attitude + Concepts）
status: completed
priority: high
tags:
- scheme-a
- v2.3
- pipeline
- card-forge
- soul-assembler
session: conversation://f9b84d0b-707f-4afb-8c8e-c591f0856a77
---

# 重构端到端统一四真槽制卡总管线（`v2.3`：`Style + Cognition + Attitude + Concepts`）

## 任务目标与背景
盘点现有 `pipeline/` 制卡模块后暴露四处架构断层（亟待随 `kb/two_engine_chassis_and_four_slot_charter.md` 同步重构）：
1. **`pipeline/keyword_miner.py`、`pipeline/logic_miner.py`、`pipeline/logic_trainer.py` 与 `pipeline/assembler.py` 残留旧 `v2.0` 包袱**：仍在产 `keyword_patch.safetensors`（静态关键词向量）和 `logic_prompt.safetensors`（与 `Gearbox v2` 抢占句首/与常驻 `Cognition` 冲突）；
2. **`pipeline/style_miner.py` 凭证加载未对齐安全规范**：仍用裸 `yaml.safe_load`（未走 `load_pipeline_config` / `.env` `CARTRIDGE_LLM_API_KEY`）且硬编码简体中文；
3. **缺少第 2 槽 `Cognition`（平时日常认知倾向）独立原著采矿器**：目前 `soul_assembler.py` 仅提供裸张量切片函数 `mine_bidirectional_slot_slice`（无端到端 CLI 与 LLM 提取器），且先前静态 `logic_slices` 会与 `Cognition` 在 `L18` 特征撞车；
4. **旧第 3 槽伪 `Concept`（余温 `sensitivity_G`）错位在卡带中**：需从新卡带锻造链路剥离，让情绪余温回归 `#019` / `invoker #015` 机身 `Afterglow` 引擎。

本任务构建 **端到端、模块化、一键化 `book.txt -> 4 真槽书魂卡带` 统一锻造管线（`pipeline/soul_assembler.py` CLI 或 `pipeline/forge.py`）**。

## 实施要点
1. **统一配置凭证与退役过时 `v2.0` 产卡分支**：
   - 修复 `pipeline/style_miner.py`（接入 `load_pipeline_config` + `LLMClient`，支持 `.env` 与 Gemini `x-goog-api-key` 请求头，移除硬编码语言）；
   - 退役/标记废弃 `pipeline/keyword_miner.py` 及 `assembler.py` 中 `keyword_patch.safetensors`、`logic_prompt.safetensors`（保留对旧 `v2.1/v2.2` 卡带**读取运行兼容**，但不再作为新卡制造分支）；
   - 新卡带默认不再内置静态 `logic` 与伪 `Concept`（余温）槽，使槽位彻底正交干净。
2. **Slot 1 `Style`（语言风格）自动化采矿封装**：
   - 封装 `mine_style_from_book(book_text, llm_client, backend, sae_l18, sae_l24, ...)`：原著句法高辨识句选 → 同义白话对冲负例 → `find_entity_contaminated_features` 封杀主角/书名专名污染 → `mine_pp_msae_style_slice` 严守 `PP-MSAE B_delta [4096:8192]`（中文）或 `Qwen-Scope`（英文），严格 `apply_b_dec_to_input = False`。
3. **新建 Slot 2 `Cognition`（日常认知倾向透镜）独立原著采矿器**：
   - 编写专用原著提示词提取器：专门从原著抓取**无道德说教、无冲突日常状态下的观察方式、比喻思维与归因视角**，并构造去专名同义平庸日常对冲负例（严格正交守卫：**不抓取“遇事怎么选边站/爱憎立场”留给 Slot 3 `Attitude`、不抓取专有器物名留给 Slot 4 `Concepts`**）；
   - 经专名黑名单过滤后在 `Qwen-Scope W64K L15+L18` 上抽取纯 `B_content` 双向认知切片。
4. **预留 Slot 3 `Attitude` 插件缝隙 + 对接 Slot 4 `Concepts` 棱镜图谱 + 一键 CLI 与门禁**：
   - 定义 `BaseAttitudeAssembler` 抽象接口（允许当前 `--slots style,cognition,concepts` 先炼纯净可用三槽新卡，待 `invoker #025` 定型导出后直接插入原著条件态度突触炼制）；
   - 对接 `#018` / `#011` `pipeline/concept_atlas_assembler.py` 自动产出 `concepts/concept_atlas.safetensors`；
   - 提供统一 CLI（支持 `--book`、`--output-dir`、`--slots`、`--base-card`、`--backend mlx|torch`、`--precision 8bit|bf16`）并在出厂前自动运行 `evaluate.py` 门禁（专名 0 泄漏、`WMT21 ppl_ratio <= 1.25`、`rep4 <= 0.02`）。

## 知识库参考
- `kb/two_engine_chassis_and_four_slot_charter.md`
- `kb/scheme_a_v2_1_living_cartridge_spec.md`
- `kb/v2_dual_backend_architecture.md`
- `kb/book_to_bridges_core_concept_findings.md`

> Active session: `conversation://041f667e-00d2-4a61-8eca-1e1872fd4f40`

## 定案设计决策（2026-12-01）
- `manifest.json` 版本号：所有由 `#020` 统一管线产出的新卡带统一发射 `"version": "2.3"`（保持向后兼容 `v2.0/v2.1/v2.2` 卡带读取与旧测试默认 `"2.0"`）。
- 槽 2 `Cognition` 采矿器：采用 **三步原著直采对冲法（Direct Book-Grounded Contrastive Mining, `pipeline/cognition_miner.py`）**，跳过抽象透镜卡 cosplay 场景库，直接从原著分块提纯去专名日常视角 `pos` 与同语体世俗成年视角 `neg`，并经确定性过滤与 `find_entity_contaminated_features` + `mine_bidirectional_slot_slice(role="cognition", include_sensitivity_G=False)` 切片（严守 `apply_b_dec_to_input=False`、零 `softplus_floor`、不碰 `PP-MSAE B_delta`）。
- 旧 `v2.0` 脚本保留策略：暂不删除或归档 `keyword_miner.py`、`logic_miner.py`、`logic_trainer.py`、`assembler.py`、`libs/llm_service.py`，待新管线实卡产出验证后再归档。
- 统一总管线：`pipeline/forge.py` + `BaseAttitudeAssembler`（槽 3 `invoker #025` 插件缝隙）+ `evaluate.py` CLI PPL 门禁（`--ppl_texts_file` / `--max_ppl_ratio`）。

## 验证结论（Dual-Track Verification）

### 1. 质量与功能验证（宿主机 Metal GPU + PyTorch 双后端单次联合回归）
- **合并后单次全量回归命令**（因 `dev` 沙盒无 Metal GPU，按 `[POST_MERGE_TEST_REQUIRED]` 在宿主机执行）：
  `uv run --no-sync python -m unittest Tests/test_forge_v2_3.py Tests/test_soul_cartridge_v2_1.py Tests/test_evaluate_v2.py Tests/test_core_v2.py Tests/test_faceted_concept_capsule_v2_3.py -v`
- **实测结果**：**`Ran 38 tests in 2.068s — OK`**（`0` skipped，`0` failures，`0` errors；全部 MLX Metal GPU 与 PyTorch 对齐测试均在真实 Metal 下通过）。
  - 覆盖范围：`StyleMiner`（`load_pipeline_config` + `_chunk_book_text` + 分区 `PP-MSAE B_delta` 与全分区 `Qwen-Scope` 双路径切片）、`cognition_miner.py`（三步原著直采对冲提取 + 专名/长度过滤 + `B_content` 切片 + `has_sensitivity_G=False` + 零 `softplus_floor` + `B_delta` 未触碰）、`forge.py` 端到端 v2.3 锻造（`version="2.3"`、零静态 `logic`、零伪 `concept`、`BaseAttitudeAssembler` 插件缝隙与缺失报错、`concepts` 包捆绑、`4bit` 拒绝、`export_composed_cartridge` 保留 `"2.3"`、出厂门禁）以及 `evaluate.py` CLI `--ppl_texts_file` / `--max_ppl_ratio` 门禁集成。

### 2. 交付与工作区状态
- **新增文件**：`pipeline/cognition_miner.py`、`pipeline/forge.py`、`Tests/test_forge_v2_3.py`
- **更新文件**：`pipeline/style_miner.py`、`pipeline/soul_assembler.py`、`pipeline/backends/base.py`、`pipeline/evaluate.py`
- **保留不变**：旧 `v2.0` 脚本（`pipeline/keyword_miner.py`、`pipeline/logic_miner.py`、`pipeline/logic_trainer.py`、`pipeline/assembler.py`、`pipeline/libs/llm_service.py`）均未移动或删除；`#021` `gearbox_v2_clutch` 工作区改动完整保留；`_task_020` 与 `.bak` 临时文件已清空。
- **子代理状态**：`merger` 已回收；`dev`（`5bde267f`）保留挂起待公主真机验收。

### 3. 真机默认母炉炼卡与 `Qwen/Qwen3-8B`（8-bit MLX）实测补录
- **默认母炉映射测试**：`uv run --no-sync python -m unittest Tests/test_forge_v2_3.py Tests.test_core_v2.TestCredentialHygieneAndConfigLoader -v` → **`Ran 13 tests in 1.998s — OK`**。
- **零手动 SAE 参数真机一键炼卡**（`cartridges/Qwen3-8B_小王子_v2_3_forge/`）：
  - 命令：`uv run --no-sync python pipeline/forge.py --book pipeline/input/小王子/小王子.txt --name Qwen3-8B_小王子_v2_3_forge --output_dir cartridges/Qwen3-8B_小王子_v2_3_forge --slots style,cognition --backend mlx --precision 8bit --ppl_texts_file pipeline/input/modern_transfer_30.txt`
  - 提取产出：扫描全书 `8` 块，产出 `Style` 对比句对 `44` 对、`Cognition` 对比句对 `34` 对（去专名过滤拦截 `1` 条泄漏，保留 `34` 对），汇总专名黑名单 `47` 词（`Style` L18 封杀 `1` 个、L24 封杀 `4` 个污染特征）。
  - 产物契约：[manifest.json](file:///Users/kael/workbench/Cartridge/cartridges/Qwen3-8B_小王子_v2_3_forge/manifest.json) `version="2.3"`、`style`（`PP-MSAE B_delta` L18 `thought` + L24 `style`，`apply_b_dec_to_input=false`）、`cognition`（`Qwen-Scope W64K` L15 + L18 `+16/-12`，`has_sensitivity_G=false`，`apply_b_dec_to_input=false`）、无静态 `logic` 槽、`concept.mode="disabled"`。
  - **出厂门禁实测**（[assembly_report.json](file:///Users/kael/workbench/Cartridge/cartridges/Qwen3-8B_小王子_v2_3_forge/assembly_report.json)）：`topic_leakage = 0.0%`（0/4）、`repetition_4gram = 0.0`（0.0%）、`perplexity_gate`（`modern_transfer_30.txt`, `617` tokens）：`clean_ppl = 38.9827`, `steered_ppl = 39.1608`, **`ppl_ratio = 1.0046 <= 1.25`**（`passed = true`）。
- **同炉盲测对照（`compare.py`, `temp=0.0`）**：日常观察题（深夜路灯下小树苗）Baseline 输出分点八股，新卡自动转为拟人直觉与细腻白描且零专名泄漏；正交技术题（Go `goroutine` 泄漏定位）完整保留标准工程分点与 `pprof` 代码块。

### 4. 机身 Gearbox 默认自动挂载补齐与 6 题复测（`play.py` / `compare.py` / `config.yaml`）
- **改动文件**：`pipeline/config.yaml`（新增 `chassis.default_gearbox_by_model.qwen3-8b`）、`play.py`（新增 `_resolve_chassis_default_gearbox_path` 与 `_infer_loaded_model_hidden_size` 维度护栏，支持通用机身默认自动挂载 Gearbox 并在更换卡带时持久保留）、`compare.py`（新增 `--gearbox / --no_gearbox / --gearbox_lang / --gearbox_fade_start / --config` 并接入自动挂载与状态横幅）、`Tests/test_forge_v2_3.py`（新增 `TestChassisGearboxDefaultsV23`）。
- **合并后宿主机 Metal GPU 全量回归**：
  `uv run --no-sync python -m unittest Tests/test_forge_v2_3.py Tests/test_player_v2.py Tests/test_gearbox_v2.py Tests/test_soul_cartridge_v2_1.py -v` → **`Ran 31 tests in 2.298s — OK`**（`0` skipped，`0` failures，`0` errors）。
- **6 题无 `--gearbox` 参数自动挂载实测**：
  - `Chassis Gearbox: ACTIVE (qwen3_8b_gearbox_v2 | langs=['en', 'fr', 'ja', 'zh'], lang=auto, fade_start=64)` 自动激活；
  - 5 道人文/生活题 `100%`（5/5）脱掉 `### 1.` 分点大纲壳，第 6 题 Python `asyncio` 技术对比完整保留工程结构与代码块；
  - 同炉对照暴露出 `v2_3_forge`（`44` Style 对 + `33` Cognition 对）脱壳流畅度提升明显，但相比 `v2_1_soul` 在部分议论/人物题上思维角偏移力度偏温和（待评估调高采集量或增益水位）。

### 5. `forge.py` 默认增益对齐 `v2.1` 甜点参数与重炼实测
- **参数更新**：`forge.py` 默认对齐为 `style_alpha=2.2`, `style_max_ratio=0.20`, `cognition_alpha_pos=2.8`, `cognition_alpha_neg=1.3`, `cognition_max_ratio=0.18`, `max_delta_ratio_by_layer={15: 0.22, 18: 0.25, 24: 0.22}`（可通过 `--style_alpha` 等 CLI 覆盖），保留 `soul_assembler.py` 原默认向后兼容；`Tests/test_forge_v2_3.py + test_soul_cartridge_v2_1.py` 17/17 通过。
- **重炼出厂门禁**（[assembly_report.json](file:///Users/kael/workbench/Cartridge/cartridges/Qwen3-8B_小王子_v2_3_forge/assembly_report.json)）：
  - `topic_leakage = 0.0%`、`repetition_4gram = 0.0115 <= 0.02`、`perplexity_gate`：`clean_ppl = 38.9827 → steered_ppl = 39.5396`，**`ppl_ratio = 1.0143 <= 1.25`**（`passed = true`）。
- **6 题复测效果**：生活观察与意象题（地铁/闹钟/短视频/暴雨）比喻质感与浓度大幅追上 `v2.1` 且摆脱了 `v2.1` 高频“温柔的…”复读抒情味；仅第 2 题“年薪五十万”属于价值立场判断，按 `v2.3` 分层留待槽 3 `Attitude`（`invoker #025`）接管；第 6 题技术对比保持工程结构。

### 6. 旧 `v2.0` 产卡脚本归档与收口验收
- **归档至 `pipeline/legacy/`**：已将 `pipeline/keyword_miner.py`、`pipeline/logic_miner.py`、`pipeline/logic_trainer.py`、`pipeline/assembler.py`、`pipeline/libs/llm_service.py` 移入 `pipeline/legacy/`（附 `__init__.py`、`README.md`，并修正 `pipeline/legacy/assembler.py` `_REPO_ROOT` 与 `Tests/test_assembler_v2.py`、`Tests/test_logic_kl_v2.py` 导入路径）。
- **旧套件回归验证**（宿主机 Metal GPU）：`uv run --no-sync python -m unittest Tests/test_assembler_v2.py Tests/test_logic_kl_v2.py -v` → **`Ran 11 tests in 2.186s — OK`**。
- **验收闭环**：`#020` 标记为 `completed`，挂起 `dev` 子代理已静默回收。
