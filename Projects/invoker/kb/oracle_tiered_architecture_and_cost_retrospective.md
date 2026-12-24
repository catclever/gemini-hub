---
title: 通用分层裁判引擎架构契约与 12 月 Gemini 账单复盘 (#052)
description: 'Task #052 12月 gemini-4-hydrogen 账单复盘（12,115 条缓存 / 78.6% 双盲 / 默认 HIGH
  思考放大器）与通用分级裁判引擎架构契约（OracleClient、可扩展 L0/L1/L2 Profile 含内网 172.16.51.7:48181 deepseek-v4.1-flash
  与 gemini-3.5-flash-lite、thinkingLevel/thinkingBudget 自动适配、Append-Only JSONL 分命名空间缓存、无硬熔断双阶段
  Token/费用透明汇报）。'
date: '2026-12-23'
domain: oracle-eval
---

# 通用分层裁判引擎架构契约与 12 月 Gemini 账单复盘（`#052`）

> **模块**：`arcana/oracle.py`（`OracleClient`、`OracleProfile`、`OracleCache`、`OracleRunTelemetry`、`AttitudeStanceJudge`、`BlindPairwiseJudge`）+ `orrery/attitude_judge.py`  
> **统一缓存根目录**：`vault/sightings/oracle_cache/`（Append-Only JSONL 按 `namespace` 分片；历史 3 份旧 JSON 缓存共 12,115 条已只读无损去重导入至 `vault/sightings/oracle_cache/attitude_stance.jsonl`，保留 12,085 条唯一记录，原文件未修改）

## 1. 2026-12-03 ~ 12-10 `gemini-4-hydrogen` 账单审计复盘

1. **实测规模对账**：
   - `vault/sightings/oracle_cache/attitude_judge_cache.json`（12-03 ~ 12-07 12:14）：`2,667` 条（620 T1 + 2,047 PW），对应 4,660 次报告逻辑调用，缓存复用节省 1,993 次（42.8%）。
   - `vault/sightings/value_tree_invariance/oracle_judge_cache.json`（12-07 ~ 12-10 14:37）：`9,184` 条（1,852 T1 + 7,332 PW）。
   - `vault/sightings/value_tree_invariance_v2/oracle_judge_cache.json`（12-09 21:48）：`264` 条（120 T1 + 144 PW，其中 30 条与上表精确重复）。
   - **合计**：`12,115` 条真实成功 API 请求（去重后 `12,085`），其中两两盲评占 **78.6%（9,523 / 12,115）**，输出 JSON 均值仅 **~195 字符**。
2. **三大成本放大器**：
   - **全配置 × 多对手 × 硬编码双盲**：`#044 ~ #050` 期间 4 个脚本硬编码 `double_blind_swap=True`，所有候选（甚至 `rep4=0.053~0.073` 的退化复读配置）均对 3~4 个历史对手全量跑双向换位，仅 `#044 ~ #050` 就产生 **6,000 次**逻辑 PW 调用（若仅 Top-2 对照 baseline + 前代冠军可降 89% 至 ~672 次）。
   - **`gemini-4-hydrogen` 默认 `thinking_level = HIGH` 且 `maxOutputTokens` 继承 `16384`**：官方规范显示 Gemini 3/4 使用 `thinkingConfig.thinkingLevel` 控制思考（`gemini-4-hydrogen` 默认 `HIGH`，输出含思考按 **`$7.50/1M`** 计费，输入 `$1.50/1M`；`gemini-3.5-flash-lite` 默认 `MINIMAL`，仅 **`$0.30 / $2.50` per 1M**）。仅压小 `maxOutputTokens` 会在思考中途硬截断且照常计费，必须以 `thinkingLevel` 作为主控开关。
   - **缓存分散、O(N²) 整文件重写与费用黑盒**：`usageMetadata`（含 `thoughtsTokenCount`）完全丢弃，无运行前/后消耗汇报。

## 2. 通用分层裁判架构（面向所有未来任务）

所有未来新任务（`#038`、`#039`、`#051`、文风盲评、任意自定义 JSON 裁判等）一律复用 `arcana.oracle.OracleClient` 与可扩展 Profile 注册表，不再手写裸 HTTP 请求或硬编码双盲：

| 档位 | 内置 Profile | 默认端点 / 模型 | 思考与输出上限 | 单价 (Standard / 1M) | 适用阶段 |
| :--- | :--- | :--- | :--- | :---: | :--- |
| **L0** | `offline` | 本地确定性启发式 / 物理指标 (`rep4`, `WMT21`, `story_tech_fpr`) | 无 | `$0` | CI 冒烟、退化候选预筛拦截 |
| **L1 (LAN)** | `lan_deepseek` | `http://172.16.51.7:48181/v1` / `deepseek-v4.1-flash`（免 Key；支持 `model="auto"` 自动探测 `/v1/models`；环境变量 `INVOKER_LAN_DEEPSEEK_BASE_URL` / `INVOKER_LAN_DEEPSEEK_MODEL` 可覆写） | 兼容剥离 `<think>...</think>` 与 `reasoning_tokens`；`max_output_tokens=1024` | `$0` | 首选免费探索、大批量扫频、Track 1 单评 |
| **L1 (Cloud)** | `fast` / `fast_openai` | `gemini-3.5-flash-lite` / `gpt-4o-mini` | `thinkingLevel=MINIMAL`，`max_output_tokens=1024` | `$0.30 / $2.50` (Gemini) | 内网离线时的低成本云端探索与 Track 1 单评 |
| **L1 (Local)** | `local_mlx` | 本地 Apple Silicon MLX 模型 | `max_output_tokens=1024` | `$0` | 纯离线本地推理裁判 |
| **L2 (Final)** | `frontier` | `gemini-4-hydrogen` | 显式默认 `thinkingLevel=LOW`，`max_output_tokens=2048`（**绝不继承 Cartridge 的 `16384`**） | `$1.50 / $7.50`（Batch/Flex 半价） | **仅用于 Top-2~3 决赛圈与结项终审**；按需显式开 `--double-blind-swap` |

- **可扩展性**：支持 `register_oracle_profile(...)` 与外部 YAML Profile 表（`load_oracle_profiles(path)` / `INVOKER_ORACLE_PROFILES_YAML`）自由接入更多便宜内网或云端模型，无需改源码。
- **Fail-Fast 防偷切**：内网端点不可达时直接报错并给出显式切换提示，**严禁静默回退到高价云端模型**（仅在调用方显式传 `fallback_tier=...` 时才回退）。

## 3. 通用缓存与透明汇报契约

1. **Append-Only JSONL 分命名空间缓存 (`OracleCache`)**：
   - 默认路径：`vault/sightings/oracle_cache/<namespace>.jsonl`（如 `attitude_stance.jsonl`、`literary_style.jsonl`、`psy_garden.jsonl`），O(1) 追加写盘，并发安全，单条落盘包含 `{key, legacy_v1_key, schema, namespace, prompt_version, task_type, model, decoding_sig, created_at, payload, usage}`（零密钥）。
   - **v2 缓存键隔离**：`SHA256(["oracle_cache_v2", namespace, prompt_version, task_type, model, decoding_sig, system_prompt, user_prompt])`，确保不同模型与不同思考深度（`MINIMAL`/`LOW`/`HIGH`）不串脏缓存；回看历史报告时可显式开 `--reuse-legacy-cache` / `reuse_legacy_cache=True` 回退命中导入的旧 v1 键。
2. **无硬熔断、双阶段强制透明汇报**：
   - **不做硬拦截熔断**（避免误杀合理大批量实验），但所有运行统一输出：
     - **Pre-Flight（及 `--dry-run-plan`）**：打印 `tier / provider / model / thinking / max_out / requests (cached vs uncached) / 估算 Token 与费用区间`；
     - **Post-Flight（及 report JSON `oracle_usage_summary`）**：打印并落盘实耗 `live_calls / cache_hits / retries / failed_calls / prompt_tokens / candidates_tokens / thoughts_tokens (含思考占比 %) / estimated_usd`（未知云端模型标 `pricing=unknown` 绝不捏造单价）。

## 4. 新任务标准接入模板

```python
from arcana.oracle import OracleClient, format_preflight_report, format_postflight_report

client = OracleClient.from_tier("lan_deepseek", namespace="psy_garden")  # 或 "fast" / "frontier"
plan = client.plan_batch(requests)
print(format_preflight_report(plan))
results = client.judge_batch(requests, max_workers=4)
print(format_postflight_report(client.telemetry))
```
