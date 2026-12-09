---
id: default_eval_network_whitelist_for_requests_018
title: 将 psf/requests 设为 Modal 评测沙箱默认联网白名单并更新 SOP
status: completed
priority: medium
tags:
- swe-bench
- modal
- eval
- psf-requests
session: ff1557f6-91c8-450a-a1cb-4e0e3f1d89bb
---

# 将 psf/requests 设为 Modal 评测沙箱默认联网白名单并更新 SOP

## 任务目标与背景
Make `psf/requests` the default evaluation-sandbox network whitelist in Dalembert's Modal SWE-bench runner while keeping all other 11 repositories strictly offline (`block_network=True`):
1. `benchmarks/swe_bench/eval_specs.py`:
   - Define `DEFAULT_EVAL_NETWORK_REPOS: tuple[str, ...] = ("psf/requests",)` and `default_eval_block_network(repo: str) -> bool`.
2. `benchmarks/swe_bench/modal_canary.py`:
   - Change `evaluate_patch` and `execute_instance` parameter default to `eval_block_network: bool | None = None` (resolving via `eval_specs.default_eval_block_network(repo)` when `None`).
   - Add `--strict-offline-eval` CLI flag (forces `block_network=True` even for `psf/requests`; `--allow-eval-network` forces `block_network=False` for any repo).
3. `benchmarks/swe_bench/modal_batch.py`:
   - Add `strict_offline_eval: bool = False` (`--strict-offline-eval` CLI flag).
   - When `strict_offline_eval` is False, `allow_eval_network` is False, and `allow_network_repos is None`, default to `eval_specs.DEFAULT_EVAL_NETWORK_REPOS` (`("psf/requests",)`). Passing `--allow-network-repos ""` or `allow_network_repos=[]` clears the default whitelist cleanly.
4. `benchmarks/swe_bench/tests/test_eval_specs_and_batch.py`:
   - Update existing mock tests and add full coverage for default `psf/requests` whitelist, non-whitelisted repos defaulting offline, `--allow-network-repos ""`, and `--strict-offline-eval`.
5. Update KB SOP (`modal_swe_bench_canary_sop.md`), sync PVE, and run zero-LLM `--re-eval --re-eval-instances psf__requests-5414` on `swe_verified_24tasks_ds_s42`.

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量验证（本地单测 + KB SOP 同步）
- **合并后 Python 单元测试（单次执行）**：
  - 命令：`python3 -m unittest discover -s benchmarks/swe_bench/tests -v`
  - 结果：`Ran 37 tests in 0.088s` — **`OK`**（`0` failed，`0` skipped）。
  - 覆盖范围：`eval_specs.DEFAULT_EVAL_NETWORK_REPOS == ("psf/requests",)`、`eval_specs.default_eval_block_network`、`modal_canary` 默认分仓策略与 `--strict-offline-eval` / `--allow-eval-network`、`modal_batch` 默认白名单、`--allow-network-repos ""` 清空与 `--strict-offline-eval` 最高优先级覆写。
- **知识库 SOP 更新**：已通过 `knowledge-manager` MCP 更新 `~/.gemini/Projects/Dalembert/kb/modal_swe_bench_canary_sop.md` 并同步索引 `kb/knowledge.md`。

### 2. 交付与实测追踪（Git + PVE Modal 零 LLM 验收）
- **Git 提交与同步**：Commit `348c965` 已推送至 `origin/main`（`c764083..348c965`），PVE `/root/Projects/ruby_lab/Dalembert` 已同步至 `348c965`。
- **PVE 默认白名单零 LLM 端到端实测（不传任何网络参数）**：
  - 命令：`modal_batch.py --batch-name swe_verified_24tasks_ds_s42 --stratified --seed 42 --limit 24 --profile default --model deepseek-v4.1-flash --re-eval --re-eval-instances psf__requests-5414 --max-budget-usd 1.0`
  - 结果：自动为 `psf__requests-5414` 启用 `block_network=False` 并保留其余 23 题缓存，`131 passed`、`resolved=True`；24 题报告 `swe_verified_24tasks_ds_s42/REPORT.md` 正式刷新为 **`17 / 24`（`Pass@1 = 70.8%`）**（剔除 2013 `SWE-bench#701` 坏题 `psf__requests-1766` 后有效实测 **`17 / 23 = 73.9%`**）。
- **费用审计**：WorkBuddy LLM 点数消耗 `0`；Modal `Metered Cost: $2.56 -> $2.56`，**`Billed Cost: $0.00`**，`CircuitBreaker: OK`。
