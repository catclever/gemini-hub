---
id: cleanup_legacy_and_extract_shared_libs_025
title: 清理废弃历史代码（v2.0 legacy / Alidade）、独立机身资产目录并抽离公共工具底座
status: completed
priority: high
tags:
- refactor
- cleanup
- v2.4
session: conversation://e02c0866-cacc-4eaf-bc23-76882d35b565
---

# 清理废弃历史代码（v2.0 legacy / Alidade）、独立机身资产目录并抽离公共工具底座

## 任务目标与背景
执行代码整理 Phase 1~3：(1) 清理根级与包内孤儿死代码（debug_llm.py, tmp_assembly*.log, idea.md, requirements.txt, pipeline/tools/data_converter.py, pipeline/libs/text_cleaner.py, pipeline/libs/prompts.py）及已淘汰的 v2.0 pipeline/legacy/ 离线脚本与对应旧单测（test_assembler_v2.py, test_logic_kl_v2.py）；(2) 将机身离合器权重独立至顶层 chassis/qwen3_8b_gearbox_v2.safetensors 并更新 config.yaml 引用；(3) 解耦 GearboxDialSlice / ProbeEarlyStop，彻底移除已被 Gearbox v2 取代的 v2.2 Alidade 离合器分支及 test_alidade_clutch_v2_2.py（保留既有 v2.1/v2.2/v2.3 卡带运行时加载兼容与第 4 槽冻结承载通道）；(4) 抽离公共模块 pipeline/libs/text_utils.py、pipeline/libs/hf_resolver.py 及 llm_client.py JSON/协程公共助手，消除跨 Miner 重复代码与反向寄生导入。参考 KB: gearbox_v2_single_clutch_contract.md, two_engine_chassis_and_four_slot_charter.md, slot4_concepts_poc_findings_and_invoker_handoff.md。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量与功能验证**：合并落盘后执行全量单元测试 `uv run --no-sync python -m unittest discover -s Tests -v`（BypassSandbox 启用 Metal GPU）：**Ran 132 tests in 3.648s — OK (`0` errors, `0` failures, `0` skipped)**，覆盖新增 `Tests/test_shared_libs_v2_5.py`、双后端 MLX/Torch 对齐、`Gearbox v2` 单离合器实装加载与 `ConceptCapsulePack` v2.4 全链路。
- **代码清理与结构成果**：
  - 独立 `chassis/qwen3_8b_gearbox_v2.safetensors`（及 `_config.json`）并更新 `pipeline/config.yaml` 默认指向；
  - 彻底移除已淘汰的 v2.2 `Alidade` 离合器（解耦 `GearboxDialSlice` / `ProbeEarlyStop`）、v2.0 `pipeline/legacy/`、孤儿脚本与失效旧单测（`test_assembler_v2.py`、`test_logic_kl_v2.py`、`test_alidade_clutch_v2_2.py`）；
  - 抽离 `pipeline/libs/text_utils.py`、`pipeline/libs/hf_resolver.py` 与 `llm_client.py` 共享 JSON/协程助手，消除跨 Miner 重复与横向寄生依赖。
