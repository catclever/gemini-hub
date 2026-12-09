---
id: modal_swe_bench_24_tasks_deepseek_s42_017
title: 执行 DeepSeek-V4.1-Flash SWE-bench 24 题分层抽样实测（seed=42）
status: completed
priority: high
tags:
- swe-bench
- modal
- deepseek
- 24-tasks
session: ff1557f6-91c8-450a-a1cb-4e0e3f1d89bb
---

# 执行 DeepSeek-V4.1-Flash SWE-bench 24 题分层抽样实测（seed=42）

## 任务目标与背景
Run 24-task stratified SWE-bench Verified evaluation (`--stratified --seed 42 --limit 24`) with `deepseek-v4.1-flash` on PVE Modal Cloud using upgraded v3 Dalembert (`c764083`, `max_turns=120`, `agent_timeout=720s`, `sandbox_timeout=900s`) + updated `EnginEdge` binary. Copy verified 12-task cache from `swe_verified_12repos_ds_s42` into a dedicated `swe_verified_24repos_ds_s42` directory so only the 12 new tasks execute (preserving the 12-task archive and saving ~50% WorkBuddy points), keeping Modal `Billed Cost: $0.00`.

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量验证（Modal 云端 24 题分层抽样实测，严格离线 `block_network=True`）
- **批次配置**：`swe_verified_24tasks_ds_s42`（`--stratified --seed 42 --limit 24`，`profile=default`, `model=deepseek-v4.1-flash`, `concurrency=2`, `max_turns=120`, `agent_timeout=720s`, `sandbox_timeout=900s`），前 12 题直接复用 `swe_verified_12repos_ds_s42` 缓存，仅实跑 12 道新题。
- **24 题总战绩**：
  - **Completed**：`24 / 24`（`100%` 全三阶段完跑，`0` Cloud OSINT 违规）
  - **严格离线 Resolved**：**`16 / 24`（`Pass@1 = 66.7%`）**（前 12 题 `9/12 = 75.0%`，新增 12 题 `7/12 = 58.3%`）
  - **剔除 2 道 `psf/requests` 离线网络栈受限题**（`psf__requests-1766` 联网诊断 `F2P 6/6`、`psf__requests-5414` 严格离线 `F2P 1/1` 且仅 4 项 `TestTimeout` 因 `block_network=True` 无法模拟黑洞超时失败）后，有效离线可解题通过率为 **`16 / 22`（`72.7%`）**。
- **新增 12 题明细**：
  - ✅ **通过（7 题）**：`astropy__astropy-13579`、`django__django-11099`、`matplotlib__matplotlib-24637`、`pydata__xarray-7233`、`scikit-learn__scikit-learn-25232`、`sphinx-doc__sphinx-10466`、`sympy__sympy-24661`
  - ❌ **未通过（5 题）**：
    - `psf__requests-5414`（`rc=0`, `F2P 1/1`, `P2P 126/130`, 4 项 `TestTimeout` 离线网络受限）
    - `astropy__astropy-13236`（`rc=0`, `F2P 0/2` `FutureWarning` 差异, `P2P 644/644`）
    - `pylint-dev__pylint-4970`（`rc=0`, `F2P 0/1` 仍输出汇总行, `P2P 17/17`）
    - `mwaskom__seaborn-3069`（`rc=1`, `791.8s` 超时, `F2P 1/2`, `P2P 94/94`）
    - `pytest-dev__pytest-6197`（`rc=1`, `791.8s` 超时, `F2P 0/2 missing`, `P2P 0/145 missing`）

### 2. 交付与费用追踪
- **报告产物**：`/root/Projects/ruby_lab/Dalembert/benchmarks/swe_bench/runs/batches/swe_verified_24tasks_ds_s42/REPORT.md`、`batch_summary.json`、`predictions.jsonl` 均已完整落盘。
- **Modal 账单**：本轮新增 12 题总计量增量 **`+$0.73`**（`Metered Cost: $1.84 -> $2.57`，全额在 Starter `$30/mo` 免费额度内），**`Billed Cost: $0.00`**，`CircuitBreaker: OK`。
