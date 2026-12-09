---
id: retry_swebench_3_error_instances_v3_harness_016
title: 用新版 EE + 120 轮预算重跑 3 道错题验证 12 仓 Pass@1 提升
status: completed
priority: high
tags:
- swe-bench
- modal
- deepseek
- retry-errors
session: ff1557f6-91c8-450a-a1cb-4e0e3f1d89bb
---

# 用新版 EE + 120 轮预算重跑 3 道错题验证 12 仓 Pass@1 提升

## 任务目标与背景
Re-run the 3 error/turn-capped instances (`astropy__astropy-8872`, `pylint-dev__pylint-6528`, `pytest-dev__pytest-7490`) in `swe_verified_12repos_ds_s42` on PVE Modal Cloud using upgraded Dalembert (`c764083`, `max_turns=120`, `agent_timeout=720`, `sandbox_timeout=900`, Astropy pytest/env fix) and updated `EnginEdge` eval-mode binary, verifying updated 12-repo Pass@1 and zero extra Modal bill (`Billed Cost: $0.00`).

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量验证（Modal 云端实测，严格离线 `block_network=True`）
- **执行环境**：Dalembert `c764083`（`max_turns=120`, `agent_timeout=720s`, `sandbox_timeout=900s`, Astropy pytest/env 修复）+ 新版 EnginEdge `/root/Projects/EnginEdge/target/release/enginedge`（`eval` 模式放宽管道/重定向/模块执行）。
- **执行命令**：
  `modal_batch.py --batch-name swe_verified_12repos_ds_s42 --stratified --seed 42 --limit 12 --profile default --model deepseek-v4.1-flash --resume --retry-errors --concurrency 2 --max-turns 120 --agent-timeout 720 --sandbox-timeout 900 --max-budget-usd 2.0`
- **3 道重跑错题实测结果**（其余 9 题 `resumed` 完整跳过）：
  - **`astropy__astropy-8872`**：`solver_rc=0`（`623.07s`），`F2P 1/1 PASSED`，`P2P 80/80 PASSED`，**`resolved=True`**（从收集报错/超轮失败转正）。
  - **`pytest-dev__pytest-7490`**：`solver_rc=0`（`470.07s`），`F2P 2/2 PASSED`，`P2P 78/78 PASSED`，`exit_code=0`，**`resolved=True`**（从差 1 项回归超轮失败转正）。
  - **`pylint-dev__pylint-6528`**：`solver_rc=1`（`739.22s`，触达 `720s` 超时），`F2P 4/4 PASSED`，`P2P 170/171 PASSED`（`1 failed`: `test_do_not_import_files_from_local_directory_with_pythonpath`），保持 `resolved=False`。

### 2. 交付指标与费用追踪
- **12 仓分层抽样总战绩（`swe_verified_12repos_ds_s42`）**：
  - 严格离线 **`Pass@1 = 75.0%`（`9 / 12` Resolved）**，`12/12` 全三阶段完跑，`0` Cloud OSINT 违规；
  - 剔除已知坏题 `psf__requests-1766`（`SWE-bench#701`，此前联网诊断已证实 `F2P 6/6 PASSED`）后，有效可解题通过率为 **`9 / 11`（`81.8%`）**。
- **Modal 账单**：`Metered Cost: $1.63 -> $1.85`（报告峰值快照 `$1.86`，增量 `+$0.23`，全额由 Starter `$30/mo` 免费额度覆盖），**`Billed Cost: $0.00`**，`CircuitBreaker: OK`。
