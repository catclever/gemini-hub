---
id: swe_bench_batch_runner_and_multi_repo_eval_009
title: 开发 SWE-bench 12 仓库通用判分器与 Modal 断点续跑及账单熔断批处理引擎
status: completed
priority: high
tags:
- remote-agent
- swe-bench
- modal
- batch-runner
session: conversation://ff1557f6-91c8-450a-a1cb-4e0e3f1d89bb
---

# 开发 SWE-bench 12 仓库通用判分器与 Modal 断点续跑及账单熔断批处理引擎

## 任务目标与背景
Delegate via Cloud Remote Agent (remote_watchdog.sh on PVE, account kaelina1029@gmail.com) to implement: (1) benchmarks/swe_bench/eval_specs.py supporting all 12 SWE-bench_Verified Python repositories (Django runtests.py, SymPy bin/test, Sphinx tox/pytest, and pytest -rA for remaining 9 repos) with directive extraction from test_patch and exact FAIL_TO_PASS / PASS_TO_PASS log grading; (2) benchmarks/swe_bench/modal_batch.py supporting --limit N, --repo, --instances, --stratified, --concurrency (clamped 1..3), checkpoint --resume, aggregated predictions.jsonl + REPORT.md, --dry-run, and Modal billing summary circuit breaker (Billed Cost == $0.00 + --max-budget-usd cap), while updating modal_canary.py to reuse eval_specs.py; (3) stdlib unittest suite in benchmarks/swe_bench/tests/test_eval_specs_and_batch.py. Reference: ~/.gemini/Projects/Dalembert/kb/modal_swe_bench_canary_sop.md.

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论 (in_review — 本地合并与单测预验收完成)
- **质量验证（Quality Verification）**:
  - 执行 `python3 -m unittest discover -s benchmarks/swe_bench/tests -v`：**`Ran 21 tests in 0.020s — OK`**（覆盖全部 12 个 `SWE-bench_Verified` Python 仓库测试指令提取与输出判分、Django 多行 docstring 与 Python 3.11 方法名归一化、Pytest `[-]` 参数化节点解析、SymPy `bin/test` 判分、Modal 账单熔断器 `BillingCircuitBreaker`、12 仓库确定性分层采样 `--stratified`、断点续跑 `--resume` / `--retry-errors` 与 `predictions.jsonl` / `REPORT.md` 生成）。
  - 执行 `python3 -m py_compile` 校验全部 6 个 Python 模块语法 0 错误；确认移除顶层 `modal` / `pyarrow` 强依赖，纯 Python 3 标准库即可运行 `--help`、`--dry-run` 与 `unittest`。
- **交付与工作区状态（Delivery Trace）**:
  - 已由 `merger` 逐字节校验并落盘至 `benchmarks/swe_bench/{__init__.py,eval_specs.py,modal_canary.py,modal_batch.py}` 与 `benchmarks/swe_bench/tests/{__init__.py,test_eval_specs_and_batch.py}`，临时草稿已清理，待用户确认后提交/开跑 PVE Modal 批测。

## 最终交付闭环 (completed)
- **Commit SHA**: `39c7410` (`feat(swe-bench): add 12-repo eval specs and Modal batch runner with circuit breaker`)
- **推送目标**: `origin/main` (`catclever/Dalembert`, `4b19479..39c7410`)
- **工作区状态**: `git status -sb` -> `## main` (clean)
