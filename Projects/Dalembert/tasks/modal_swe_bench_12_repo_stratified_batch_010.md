---
id: modal_swe_bench_12_repo_stratified_batch_010
title: 执行 Modal 云端 SWE-bench 12 仓库分层抽样 12 题实测批次 (Hy4)
status: completed
priority: high
tags:
- swe-bench
- modal
- benchmark
- hy4
session: conversation://ff1557f6-91c8-450a-a1cb-4e0e3f1d89bb
---

# 执行 Modal 云端 SWE-bench 12 仓库分层抽样 12 题实测批次 (Hy4)

## 任务目标与背景
使用 Modal 云端算力执行 SWE-bench_Verified 12 仓库分层抽样（--stratified --seed 42 --limit 12，每仓库 1 题，并发 3）实测批次，模型 default/hy4，启用 Modal 账单熔断器（Billed Cost == $0.00 且增量预算上限 $5.00）与断点续跑，产出 predictions.jsonl、batch_summary.json 与 REPORT.md。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论 (首轮 12 仓库基线批测完成与根因审计)
- **执行与账单验证（Quality & Billing Verification）**:
  - 命令：`modal_batch.py --batch-name swe_verified_12repos_hy4_s42 --stratified --seed 42 --limit 12 --concurrency 3 --profile default --model hy4 --max-turns 45 --agent-timeout 540 --sandbox-timeout 600 --max-budget-usd 5.0`（全量运行于 Modal 云端 Sandbox，每容器 2 vCPU / 4096 MB）。
  - 耗时：`2267.37s`（约 37.8 分钟），`12/12` 实例跑完，`cloud_osint_violations: 0`。
  - Modal 账单核验：`Initial Metered: $0.12` -> `Latest Metered: $0.72`（12 题合计仅消耗 `$0.60` 免费额度，单题均值 `$0.05`），**`Latest Billed Cost: $0.00`**，`CircuitBreaker: OK`。
- **首轮基线结果与五大工程瓶颈定位（Empirical Post-Mortem）**:
  - 首轮基线 `Resolved: 0/12`，逐题日志审计揭示并非模型能力不足（其中 `django-11951`、`xarray-4629`、`requests-1766` 均已在容器内写出正确修复并通过针对性测试），而是被 5 个确定性工程/环境问题拦截：
    1. **上游 `hy4` 并发 429 无重试中断（占 5/12 题）**：`concurrency=3` 下 `pylint-6528`、`pytest-7490`、`scikit-learn-14053`、`sphinx-9258`、`sympy-12481` 遭遇 `API request failed with status 429` 直接退出，缺少指数退避重试。
    2. **Stage 3 过度自证导致超时丢补丁（占 3/12 题）**：`django-11951` 已修好并 `REPRO PASS`，在第 539s 临时回滚代码试图“再次证明原版 Red Light”时撞上 540s 超时导致 `git diff` 为空；`xarray-4629` 已写出单行正确补丁并通过 151 个测试，继续跑全仓测试撞上 600s Sandbox 强杀（仅留 60s 余量导致未能在销毁前执行 `git diff`）；`requests-1766` 修好后耗尽 540s 排查无关基线且评测容器未断网（`block_network=True`）导致 `test_requests.py` 连外网超时 280s。
    3. **`replace_symbol` 多类同名方法与缩进陷阱（占 2/12 题）**：`matplotlib-25332` 中 `replace_symbol` 误命中文件内首个同名 `__getstate__` 并破坏缩进；`seaborn-3187` 传入类名 `ContinuousBase` 覆盖了整类其它方法。
    4. **预构建镜像 `.git` 历史残留与工作区脏基线（占 2/12 题 + Sphinx 脏 diff）**：`epoch-research` 镜像内含后续分支/提交历史，既违反防穿越原则，又诱使模型耗费数百秒尝试被策略拦截的 `git show`/`git grep`；且 `sphinx-9258` 镜像自带未提交的 `tox.ini` 修改（1457 bytes）混入 `git diff`。
- **产物路径**:
  - Modal 批测报告：`Antigravity:/root/Projects/ruby_lab/Dalembert/benchmarks/swe_bench/runs/batches/swe_verified_12repos_hy4_s42/{REPORT.md,batch_summary.json,predictions.jsonl}`。
