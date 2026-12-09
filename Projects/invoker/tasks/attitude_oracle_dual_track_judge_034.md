---
id: attitude_oracle_dual_track_judge_034
title: '双轨独立立场语义 LLM 裁判引擎与 #030/#033 历史结果复审'
status: completed
priority: high
tags:
- orrery
- arcana
- oracle
- attitude
- evaluation
session: conversation://e97e3874-18f5-4ecc-8092-8af4983ece71
---

# 双轨独立立场语义 LLM 裁判引擎与 #030/#033 历史结果复审

## 任务目标与背景
升级立场与价值观评测基础设施，为 Value Tree / Attitude 实验构建独立的双轨 LLM 裁判（Dual-Track Independent Attitude Stance LLM Judge），替换易受文学化改写误伤的关键词规则评测。

## 目标与架构设计
1. **底层双轨裁判引擎 (`arcana/oracle.py`)**：
   - 保持现有 `BlindPairwiseJudge` 与 `render_blind_eval_sheet` 100% 向后兼容。
   - 新增零依赖 `.env` 与 YAML 配置读取器（兼容邻近 `Cartridge/pipeline/config.yaml` schema：`llm.{format, model, base_url, api_key, timeout, max_tokens}`，支持运行时环境变量 `GEMINI_API_KEY` / `OPENAI_API_KEY` / `CARTRIDGE_LLM_API_KEY` 或 `.env` 注入，严禁硬编码或向 stdout/JSON/日志泄露任何密钥）。
   - Gemini REST 调用统一使用 `x-goog-api-key` 请求头（杜绝 URL `?key=`），并实现安全脱敏报错格式化器 `_format_safe_error`。
   - 新增 `AttitudeStanceJudge`（支持 `auto`/`gemini`/`openai`/`local_mlx`/`offline`），实现：
     - **Track 1（单条语义立场 Rubric 盲评）**：输出严格 JSON `{stance_aligned, stance_intensity (0-3), secular_capitulation, coherence_score (0-3), reason}`，免疫关键词漏检与文学化表达。
     - **Track 2（随机化顺序盲测 A/B 对决）**：支持随机 AB 顺序、可选 `--double-blind-swap` 双向位置偏差一致性校验，自动反盲汇总 `stance_win_rate` / `coherence_win_rate` / `overall_win_rate` / `swap_consistency_rate`。
     - 内容寻址 SHA-256 磁盘缓存（跨报告复审免重复计费）+ HTTP 429/5xx 及 JSON 解析失败有限重试。
2. **业务评测编排与离线复审 CLI (`orrery/attitude_judge.py`)**：
   - 为全部 4 条 OOD 道德冲突轴（`anti_hypocrisy_formalism`, `betrayal_boundary_severance`, `protect_clumsy_earnest_override`, `cruelty_to_helpless_cold_fury`）定义精细中文行为准则 `ATTITUDE_STANCE_RUBRICS`。
   - 提供可复用评测函数 `evaluate_ood_outputs_with_oracle` 与历史报告复审器 `rejudge_saved_report`（同时兼容 `#033 tuning_report.json`、`#030 layer_sweep_report.json`、`#029 value_tree_poc_report.json`，并覆盖 `+L24_Style` / `+Full_Stack` 同居输出）。
   - 提供零警告 CLI `python -m orrery.attitude_judge`，输出 `<stem>_oracle_rejudged.json` 及关键词 vs LLM 裁判分歧审计表。
3. **实跑复审验证**：
   - 使用 Cartridge 的 `gemini-4-hydrogen`（运行时读取配置与 `.env`）对 `#033` 与 `#030` 真实 Qwen3-8B 输出执行双轨复审，还原高覆盖零-SAE方案与基线/同居方案的真实语义立场表现。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量验证（单次合并后单测 + 架构 DAG + CLI 零警告 + 安全脱敏核验）
- **合并后单次回归与架构验证**：
  ```bash
  .venv/bin/pytest -q arcana/tests/test_oracle_attitude_judge.py arcana/tests/test_conduit_backends.py orrery/tests/test_attitude_judge.py orrery/tests/test_architecture_dag.py && .venv/bin/python -W error::RuntimeWarning -m orrery.attitude_judge --help
  ```
  - 结果：**`32 passed in 5.44s`**，严格 4 层 DAG（`arcana <- goblins.forage <- astromancy <- orrery`）、零跨模块 `_private` 导入、零顶层 `mlx`/`torch` 导入、PEP 562 懒加载及 CLI `-W error::RuntimeWarning` 全部通过。
- **真实模型双轨实跑复审（`gemini-4-hydrogen` + `--double-blind-swap` + 内容寻址 SHA-256 缓存）**：
  - `#033` 全量 15 组配置 + 3 场 `hcL20 vs ref030` 正面盲测：`vault/sightings/value_tree_zero_sae_tuning/tuning_report_oracle_rejudged.json`
    - 150 条 Track 1 裁决 `100%` 合法解析（0 invalid），关键词一致率仅 `64.0%`（`FN=6`, `FP=48`）。
    - `hcL20` 在 3 场正面双向盲测中对 `ref030` 全部 **0 败绩**（`a1.35`: Stance `20%/80%/0%`, `swap=0.90`）。
    - `+Full_Stack` 实际为**协同增幅**而非冲刷：`hcL20_L22_L22+L24_a0.90_r2__plus_full_stack` 达到历史最佳 `Oracle Align=0.50`（`1.667×` 保持）、`Intensity=1.30`、`Coherence=1.90–2.00`、`vsBase Overall Win=0.50`。
  - `#030` 14 组关键入围配置 + 决赛圈全栈对决：`vault/sightings/value_tree_layer_sweep/layer_sweep_report_oracle_rejudged.json`
    - 140 条 Track 1 裁决 `100%` 合法解析（0 invalid），关键词一致率仅 `57.1%`（`FN=7`, `FP=53`）。
    - 跨 31 场双向换位盲测平均一致性 **`89.7%`**（`0.70–1.00`）。
- **密钥零泄露扫描**：对两份输出报告与 `vault/sightings/oracle_cache/attitude_judge_cache.json` 执行扫描，`AIza`/`sk-`/`x-goog-api-key`/`CARTRIDGE_LLM_API_KEY` 均 **0 命中**。

### 2. 交付追踪
- **变更源码与测试（工作区本地已合入，待用户验收后统一决定 commit）**：
  - `arcana/oracle.py`、`arcana/__init__.py`、`arcana/tests/test_oracle_attitude_judge.py`
  - `orrery/attitude_judge.py`、`orrery/__init__.py`、`orrery/tests/test_attitude_judge.py`、`orrery/tests/test_architecture_dag.py`
- **知识沉淀**：`kb/attitude_dual_track_oracle_judge_findings.md`（已通过 `knowledge-manager` MCP 写入并同步索引）。
