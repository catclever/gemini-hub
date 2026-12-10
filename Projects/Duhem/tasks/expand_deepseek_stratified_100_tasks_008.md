---
id: expand_deepseek_stratified_100_tasks_008
title: 'Expand Stratified DeepSeek-V4.1-Flash Evaluation to 100 Tasks (Layer 3 + #022)'
status: active
priority: high
tags:
- swe-bench
- modal
- deepseek
- layer3
session: conversation://ff1557f6-91c8-450a-a1cb-4e0e3f1d89bb
---

# Expand Stratified DeepSeek-V4.1-Flash Evaluation to 100 Tasks (Layer 3 + #022)

## 任务目标与背景
Run 100-task stratified SWE-bench Verified evaluation (seed=42, deepseek-v4.1-flash, concurrency=3, max-budget-usd=10.0) against Dalembert 3b860f5 (Layer 3 + #022 deadline guard & heartbeats) and EnginEdge cdc1e65 (Eval policy polish), then run duhem-forensics analyze & cross-cohort comparison.

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 执行调整（2026-12-10）
- 前一轮 `--concurrency 3` 触发上游 `429`（`61/100`），且审计发现 `EnginEdge` 存在 `.env` 误杀 `os.environ`、`cd /testbed && git checkout --` 权重 `80 > 75` 死锁、`rm -f` 清理临时脚本被拒及独立 POSIX 工具拦截。
- 在 `EnginEdge · #038`（`b0b2a81`）落地编译后，停止旧批次续跑，新开干净批次 **`swe_verified_100tasks_ds_s42_v4`**（`--stratified --seed 42 --limit 100 --concurrency 2 --max-budget-usd 10.0`）全面重跑验证。
