---
id: multilingual_english_cartridge_pipeline_014
title: 制卡流水线英文/多语化去硬编码（分章清洗、风格去偏与 Qwen-Scope 英文切片）
status: completed
priority: medium
tags:
- scheme-a
- english
- pipeline
- i18n
- sae
session: conversation://e02c0866-cacc-4eaf-bc23-76882d35b565
---

# 制卡流水线英文/多语化去硬编码（对接统一四真槽锻造管线）

## 任务目标
解除 `Cartridge` 上层统一制卡流水线中残留的中文硬编码限制，直接建立在新一代四真槽制卡总管线（`unified_v2_3_card_forge_pipeline_020` + `#018/#011` 概念棱镜 + `#017` Gearbox v2）之上，不再对即将退役的旧 `v2.0` `keyword_miner.py` / 静态 `logic_miner.py` 打补丁，彻底打通英文公版文学原著端到端制卡路径。

## 依赖条件
- 依托已完成的多语瞬态底座 **`#017` `Gearbox v2`**（原生支持 `en` 轨与 4 挡位）；
- 依托 **`#020`（统一四真槽制卡总管线）** 与 **`#018 / #011`（棱镜切面概念图谱）** 的框架接口。

## 核心实施要点
1. **文本清洗与分章多语化（`pipeline/libs/text_cleaner.py`）**：
   - 解除 `第[一二三四五六七八九十百]+章` 与 `小王子` 硬编码清洗，支持英文 `Chapter 1` / `CHAPTER I` / `Book I` / `Part I` 与无章标题按段落平滑分块，以及 `Mr.` / `Mrs.` / `Dr.` / `St.` 缩写断句保护。
2. **统一四槽采矿与提取器多语化（`style_miner` / `cognition` / `concept_atlas_assembler`）**：
   - 解除 `style_miner` 硬编码 `language="Simplified Chinese"`，支持 `--language auto|en|zh` 并通过 `load_pipeline_config` / `LLMClient` 脱敏调用；
   - 确认 Slot 2 `Cognition`（日常思维透镜提取）、Slot 3 `Attitude` 缝隙与 Slot 4 `Concepts`（`anchor_aliases` 英文大小写/单复数形态归一、英文 `Type-EF`/`Type-EE` 切面微胶囊与盲测题生成）均完美保真英文输入输出。
3. **英文 SAE 资产路由策略（Wave 1 免重炼丹炉）**：
   - 中文自炼 `PP-MSAE L24` 仅用于中文文学风格；英文公版卡在 `Qwen/Qwen3-8B` 上路由官方多语/英文 `Qwen-Scope W64K`（严格 `apply_b_dec_to_input = False`），验证文风与认知切片锐度。
4. **单元测试**：补齐英文分章/缩写断句、`--language English` 风格与认知采矿及英文 Token 级专名过滤单测。

## 知识库参考
- `kb/two_engine_chassis_and_four_slot_charter.md`
- `kb/scheme_a_v2_1_living_cartridge_spec.md`
- `kb/v2_dual_backend_architecture.md`

## 验证结论
- **质量与功能验证**：本卡要求的全部英文/多语化脱硬编码能力已由 `#020` / `#022` / `#025` / `#026` 实质完成，并在最新全量单测 `uv run --no-sync python -m unittest discover -s Tests -v` 中全绿通过（**Ran 135 tests in 3.403s — OK**）：
  - 公共切块与语种/词边界：`pipeline/libs/text_utils.py`（`chunk_book_text`、`detect_book_language`、`match_entity_aliases`）及 `pipeline/miners/capsules/stage_splitter.py`（支持 `Chapter N` / `Volume` / `Part`，已覆盖 `test_split_book_into_stages_markers_and_fallback`），旧 `text_cleaner.py` 已清理；
  - 四槽采矿多语化：`style_miner.py`、`cognition_miner.py` 与 `capsules/prompts.py` 已全面支持 `--language auto|zh|en` 与英文全套提示词（已覆盖 `test_calibrated_token_estimator_english_mining_and_cli_env_key`）；
  - 英文 SAE 默认路由：`pipeline/config.yaml` (`style_en` + `cognition` -> `Qwen/SAE-Res-Qwen3-8B-Base-W64K-L0_50`) 与 `pipeline/forge.py` 已打通，并经 `test_zh_and_en_forge_defaults_override_and_missing_config_error` 验证通过。
