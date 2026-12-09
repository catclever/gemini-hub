---
id: modal_swe_bench_12_repos_hy4_v3_comparison_019
title: 用 v3 脚手架重跑 hy4 12 仓对比基准（seed=42）
status: completed
priority: high
tags:
- swe-bench
- modal
- hy4
- v3-comparison
session: ff1557f6-91c8-450a-a1cb-4e0e3f1d89bb
---

# 用 v3 脚手架重跑 hy4 12 仓对比基准（seed=42）

## 任务目标与背景
Run fair apples-to-apples 12-repo stratified SWE-bench Verified comparison (`--stratified --seed 42 --limit 12`) using model `hy4` (`--profile default --model hy4`) on PVE Modal Cloud with the upgraded v3 Dalembert (`348c965`: 120 turns, 720s agent timeout, 900s sandbox timeout, Astropy compat, test_patch isolation, default psf/requests network whitelist) + upgraded EnginEdge binary, outputting to `swe_verified_12repos_hy4_s42_v3` while enforcing `Billed Cost: $0.00`.

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

- **质量验证（实证结果）**: `swe_verified_12repos_hy4_s42_v3`（`--stratified --seed 42 --limit 12`, `profile=default`, `model=hy4`, `max_turns=120`, `agent_timeout=720`, `sandbox_timeout=900`, `concurrency=2`）12/12 全部完成，**Pass@1 = `5 / 12` (`41.7%`)**（较 v1/v2 `0/12` 显著提升，但落后同条件 `deepseek-v4.1-flash` 的 **`9 / 12` (`75.0%`)**）。
- **核心归因**: `hy4` 凡产出补丁均 100% 通过（`5/5`）；全部 `7/7` 失败均为 `720s` 超时、`0B` 补丁、`0` 次编辑。日志审计发现 `hy4` 在 **`8/12` 题（含全部 `7/7` 超时题 + `pallets__flask-5014`）** 均尝试了 Git 考古命令（`git log --all` / `git branch -a` / `git fsck` / `git rev-list` / `git reflog`），均被 `normalize_solver_git_baseline` 与 EE Eval 策略拦截；同期 `deepseek-v4.1-flash` 为 **`0/12`**。效率对比（全 12 题）：`hy4` 单题总耗时 `7545.63s`（均 `628.8s`，批次墙钟 `3971.60s`）为 `ds`（`3984.88s`，均 `332.1s`）的 `1.89x`；工具调用 `624` vs `433`（`1.44x`）；有效编辑 `7` vs `32`；日志体积 `1,804,259` vs `940,347` 字符（`1.92x`）；`Cloud OSINT Violations: 0`。
- **交付与账单追踪**: 报告路径 `/root/Projects/ruby_lab/Dalembert/benchmarks/swe_bench/runs/batches/swe_verified_12repos_hy4_s42_v3/REPORT.md`；Circuit Breaker `OK`；Modal 本批次 Metered Delta `$0.82`（`$2.56 -> $3.38`，CLI 最新汇总 `Metered Cost: $3.39`、`Credits: -$3.39`、**`Billed Cost: $0.00`**）。
