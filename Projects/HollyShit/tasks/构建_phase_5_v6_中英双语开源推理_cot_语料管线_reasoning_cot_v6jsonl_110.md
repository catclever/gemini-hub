---
id: 构建_phase_5_v6_中英双语开源推理_cot_语料管线_reasoning_cot_v6jsonl_110
title: 构建 Phase 5 v6 中英双语开源推理 CoT 语料管线 (reasoning_cot_v6.jsonl)
status: completed
priority: medium
tags: []
session: conversation://65b02f14-c057-4f1a-b740-e0ebab41e207
---

# 构建 Phase 5 v6 中英双语开源推理 CoT 语料管线 (reasoning_cot_v6.jsonl)

## 任务目标与背景
构建 Phase 5 v6 真实中英双语开源推理 CoT 语料管线 (`scripts/build_phase5_v6_reasoning_corpus.py`) 及单元测试 (`tests/test_build_phase5_v6_reasoning_corpus.py`)：
- 支持流式拉取多源免鉴权 HuggingFace（含自动降级与容错统计）中英双语 CoT 推理数据集（数学、逻辑、多跳阅读、代码排错），目标 ~250k-350k 条高质量样本，严格控制中英比例（默认 `--zh_ratio 0.60`）；
- 统一清洗为 Phase 5 v6 标准 JSONL Schema：`prompt_text`, `prompt_beats`, `prompt_roles` (`0=[FACT]`, `1=[QUERY]`), `need_think: true`, `think_beats` (`2..10` 拍，每拍 `<=12` tokens), `ans_sents` (`1..4` 句), `lang`, `domain`, `source`；
- 严格去重、过滤乱码/空思考/过长噪声、并支持传入 Val-1000 排除列表防泄漏；支持断点/增量写入与 `--smoke_test` 离线单测。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量验证（复用 `dev` 单次单测实证）
- **静态语法与零倒挂依赖检查**：`.venv/bin/python -m py_compile scripts/build_phase5_v6_reasoning_corpus.py` 通过（AST 单测确认零 `evals.` 导入）。
- **离线单元测试**：`.venv/bin/python -m unittest -v tests/test_build_phase5_v6_reasoning_corpus.py` → **`Ran 9 tests in 0.275s — OK`**（`9/9 PASS`，覆盖 `<think>` / `reasoning_content` / `####` / `\boxed{}` 三类通用提取器、Phase 5 v6 Schema、`<=12` tokens 微拍边界、去重、Val-1000 排除、`zh_ratio` 配比控流、单源上限、异常源降级容错与 CLI `--local_inputs` 端到端产出）。

### 2. 交付跟踪
- 新增文件：
  - `scripts/build_phase5_v6_reasoning_corpus.py`（12 源免鉴权中英 CoT 流式目录 + 通用提取器 + 质量过滤与统计）
  - `tests/test_build_phase5_v6_reasoning_corpus.py`
- 待 `#111` 合并验证完成后一并提交推送并启动云端构建 `reasoning_cot_v6.jsonl`。
