---
id: modal_swe_bench_12_repo_deepseek_complete_013
title: 补跑 SWE-bench 12 仓库 seed=42 其余 9 题完成 DeepSeek-V4.1-Flash 全仓对比评测
status: completed
priority: high
tags:
- swe-bench
- deepseek-v4.1-flash
- modal
- 12-repos
session: conversation://ff1557f6-91c8-450a-a1cb-4e0e3f1d89bb
---

# 补跑 SWE-bench 12 仓库 seed=42 其余 9 题完成 DeepSeek-V4.1-Flash 全仓对比评测

## 任务目标与背景
复用方案 A 已通过的 3 题（django-11951, matplotlib-25332, xarray-4629）缓存 checkpoint（--resume 自动跳过），以 default/deepseek-v4.1-flash（--concurrency 2）在 Modal 云端补跑 seed=42 其余 9 个 Python 仓库，汇总完整 12 仓库对比成绩、补丁与账单。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论 (completed — 12 仓库全量评测与深度核验完成)
- **执行与账单验证（Quality & Billing Verification）**:
  - 批次：`swe_verified_12repos_ds_s42`（`default / deepseek-v4.1-flash`，`seed=42`，`--concurrency 2`，复用 Plan A 3 题缓存并补跑其余 9 题），`12/12` 全部走完完整三阶段（`locate -> reproduce -> patch_and_verify`），`12/12` 生成非空补丁并进入 Clean Eval，`cloud_osint_violations: 0`，补跑 9 题耗时 `1377.39s`。
  - Modal 账单：`Metered Cost: $1.37 -> $1.64`（补跑 9 题仅耗 **`$0.27`** 免费额度，约 `$0.03/题`；12 题累计仅 `$0.39`），**`Billed Cost: $0.00`**，`CircuitBreaker: OK`。
- **成绩与逐题真相审计**:
  - **正式判分 Pass@1：`6 / 12` (`50.0%`)**：`django-11951`、`matplotlib-25332`、`pydata-xarray-4629`、`pallets-flask-5014`（121.6s）、`scikit-learn-14053`（141.1s）、`sphinx-9258`（`46 passed`, tox 2.75s）。
  - **6 题未过根因拆解**：
    1. `sympy__sympy-12481`：**`permutations.py` 生产修复已写对**，但模型顺手改了 `test_permutations.py`，导致 `eval_sb` 串行打 `test.patch` 时 `Hunk #2` 冲突未跑进测试（`eval_sb` 在打官方 `test.patch` 前应 `git checkout HEAD -- <test_files>` 还原测试文件）。
    2. `psf__requests-1766`：**`requests/auth.py` 为 1 行 100% 精确 Gold Patch**（`qop="auth"`），但旧版 `test_requests.py` 请求 `httpbin.org` 在 `block_network=True` 离线评测容器中 46 项报 DNS 解析失败。
    3. `pylint-dev__pylint-6528` (`F2P 4/4` 全过) & `pytest-dev__pytest-7490` (`F2P 2/2` 全过)：目标修复全过，各仅剩 1 个无关 `P2P` 回归（外加 Parquet 中含空格的截断 nodeid 需要 `eval_specs.py` 补充无右括号前缀匹配）。
    4. `mwaskom__seaborn-3187` (`P2P 248/248` 全过，仅 `F2P` 2 项未匹配期望格式）与 `astropy__astropy-8872`（超时遗留 `DBG` print）。
- **产物路径（PVE）**: `/root/Projects/ruby_lab/Dalembert/benchmarks/swe_bench/runs/batches/swe_verified_12repos_ds_s42/{REPORT.md,batch_summary.json,predictions.jsonl}`。
