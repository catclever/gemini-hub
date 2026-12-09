---
id: fix_swebench_eval_patch_isolation_and_reeval_014
title: 修复 SWE-bench 评测 Test Patch 冲突、截断节点匹配并支持零 LLM 重评
status: completed
priority: high
tags:
- swe-bench
- modal
- eval
- zero-llm
session: ff1557f6-91c8-450a-a1cb-4e0e3f1d89bb
---

# 修复 SWE-bench 评测 Test Patch 冲突、截断节点匹配并支持零 LLM 重评

## 任务目标与背景
Fix two SWE-bench evaluation/grader issues and add zero-LLM Modal re-evaluation mode, then re-grade swe_verified_12repos_ds_s42 on PVE at $0 LLM cost:

1. `benchmarks/swe_bench/eval_specs.py`:
   - Add `extract_patch_target_paths(patch_text) -> tuple[list[str], list[str]]` to extract existing/modified paths (`reset_paths`) and newly created paths (`new_paths`) from git diff headers.
   - Update `_lookup_pytest_status` to conservatively match SWE-bench Parquet space-truncated parametrized node IDs (where `norm_expected` contains an unclosed `[`) via normalized prefix matching, and `/testbed/...` container-expanded param paths (e.g., `test_stdin[/mymodule.py]`).
2. `benchmarks/swe_bench/modal_canary.py`:
   - Extract reusable `evaluate_patch(...)` helper used by `execute_instance`, `--eval-only`, and batch `--re-eval`.
   - Inside `eval_script`, after applying `/tmp/model.patch` and before applying `/tmp/test.patch`, restore/remove all paths touched by `test_patch` (`git checkout HEAD -- <reset_paths>` / `rm -f -- <new_paths>`) while preserving `normalize_solver_git_baseline` (`no git checkout -f`).
   - Keep `eval_block_network=True` as default offline mode; expose opt-in `--allow-eval-network` / `--allow-network-repos` for diagnostic runs on external-service repos like `psf/requests` (`httpbin.org`).
3. `benchmarks/swe_bench/modal_batch.py`:
   - Add `--re-eval` (`re_eval: bool = False`) and `--allow-eval-network` / `--allow-network-repos` to `run_batch` and CLI.
   - In `--re-eval` mode, skip Solver Sandbox completely (`0` WorkBuddy LLM calls), load saved `instances/<iid>/model.patch` and `summary.json`, call `evaluate_patch`, preserve existing solver telemetry (`audit`, `solver_elapsed_sec`, `solver_rc`, `image`), enforce `BillingCircuitBreaker`, update `summary.json` & `eval_output.log`, and regenerate `predictions.jsonl`, `batch_summary.json`, and `REPORT.md`.
4. `benchmarks/swe_bench/tests/test_eval_specs_and_batch.py`:
   - Add unit tests for `extract_patch_target_paths`, test-patch file isolation in `eval_script`, truncated/container-expanded pytest node ID grading, opt-in network eval flag, and `run_batch(..., re_eval=True)`.

Reference KB: `~/.gemini/Projects/Dalembert/kb/modal_swe_bench_canary_sop.md`.

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量验证（本地单测 + 代码合规）
- **合并后 Python 单元测试（单次执行）**：
  - 命令：`python3 -m unittest discover -s benchmarks/swe_bench/tests -v`
  - 结果：`Ran 32 tests in 0.044s` — **`OK`**（`0` failed，`0` skipped）。
  - 覆盖范围：`eval_specs.extract_patch_target_paths`（修改/删除/新增/重命名与去重）、Parquet 截断 `[` 节点前缀与 `/testbed` 绝对路径参数匹配（含真实失败不误判护栏）、`modal_canary.build_eval_script` / `evaluate_patch` / `--eval-only` / `--allow-eval-network`、`modal_batch.run_batch(..., re_eval=True, ...)` 与 `--re-eval` / `--re-eval-instances` / `--allow-network-repos`。

### 2. 交付与实测追踪（Git + PVE Modal 零 LLM 重评）
- **Git 提交与同步**：Commit `91e441d` 已推送至 `origin/main`（`e30f719..91e441d`），PVE `/root/Projects/ruby_lab/Dalembert` 已通过 `git reset --mixed origin/main` 同步至 `91e441d`。
- **零 LLM PVE Modal `--re-eval` 实测（`swe_verified_12repos_ds_s42`，严格 `block_network=True`）**：
  - 命令：`modal_batch.py --batch-name swe_verified_12repos_ds_s42 --stratified --seed 42 --limit 12 --profile default --model deepseek-v4.1-flash --re-eval --re-eval-instances sympy__sympy-12481,pylint-dev__pylint-6528,pytest-dev__pytest-7490 --concurrency 2 --max-budget-usd 1.0`
  - **`sympy__sympy-12481`**：修复 `test_patch` 隔离前冲突导致未运行即失败（`F2P 0/1, P2P 0/7`）；修复后 `F2P 1/1 PASSED`, `P2P 7/7 PASSED`, `exit_code=0`, **`resolved=True`**（`6.0s`）。
  - **`pylint-dev__pylint-6528`**：`P2P missing` 由 `14` 降至 **`0`**（`170/171 PASSED`, `1 FAILED`, `F2P 4/4 PASSED`），因真实失败 `test_do_not_import_files_from_local_directory_with_pythonpath` 保持 `resolved=False`。
  - **`pytest-dev__pytest-7490`**：`P2P missing` 由 `5` 降至 **`0`**（`77/78 PASSED`, `1 FAILED`, `F2P 2/2 PASSED`），因真实失败 `test_errors_in_xfail_skip_expressions` 保持 `resolved=False`。
  - **批次总指标刷新**：**`12/12` Completed，`7/12` Resolved（`Pass@1 = 58.3%`）**，其余 9 题完整保留。
- **`psf__requests-1766` 网络对比诊断（仅诊断不改官方离线榜）**：
  - 命令：`modal_canary.py --instance-id psf__requests-1766 --limit 1 --eval-only --patch-file .../psf__requests-1766/model.patch --allow-eval-network`
  - 结果：`FAIL_TO_PASS 6/6 PASSED`（含 `test_DIGESTAUTH_QUOTES_QOP_VALUE`），证明 `requests/auth.py` 补丁正确；`PASS_TO_PASS` 因 2013 `httpbin.org` 外部 HTTPS/编码漂移仍有 2 项失败（`test_mixed_case_scheme_acceptable`, `test_unicode_multipart_post`），故官方离线榜诚实维持 `NO`（对应 `SWE-bench#701`）。
- **费用审计**：WorkBuddy LLM 点数消耗 `0`；Modal `Metered Cost: $1.64`（前后账单均在 Starter `$30/mo` 额度内，**`Billed Cost: $0.00`**）。
