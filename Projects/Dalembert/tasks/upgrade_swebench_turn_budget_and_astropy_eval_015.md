---
id: upgrade_swebench_turn_budget_and_astropy_eval_015
title: 提升 SWE-bench 默认轮数预算并修复 Astropy 评测命令兼容
status: completed
priority: high
tags:
- swe-bench
- astropy
- harness
- max-turns
session: ff1557f6-91c8-450a-a1cb-4e0e3f1d89bb
---

# 提升 SWE-bench 默认轮数预算并修复 Astropy 评测命令兼容

## 任务目标与背景
Upgrade Dalembert SWE-bench harness & Astropy evaluation compatibility:
1. `benchmarks/swe_bench/eval_specs.py`:
   - For `astropy/astropy`, emit `pytest -rA --tb=short -o addopts= -p no:cacheprovider -W ignore::DeprecationWarning <directives>` in `build_eval_command` so Astropy's `setup.cfg` (`addopts = -p no:warnings`) does not prevent suppressing `setuptools==68.0.0` `distutils.version.LooseVersion` `DeprecationWarning` collection errors.
2. `lib/dalembert/workflows/swe_bench_workflow.rb` & `spec/dalembert/workflows/swe_bench_workflow_spec.rb`:
   - Raise `DEFAULT_MAX_TURNS` from `45` to `120` while keeping `LOCATE_MAX_CAP = 6` and `REPRODUCE_MAX_CAP = 5` so additional reasoning budget rolls directly into Stage 3 (`:patch_and_verify`), avoiding premature truncation on late regression fixes.
3. `benchmarks/swe_bench/modal_canary.py`, `benchmarks/swe_bench/modal_batch.py` & `benchmarks/swe_bench/tests/test_eval_specs_and_batch.py`:
   - Update defaults: `--max-turns` `45 -> 120`, `--agent-timeout` `540 -> 720`, `--sandbox-timeout` `780 -> 900`.
   - Inject `SETUPTOOLS_USE_DISTUTILS=stdlib` into Solver Sandbox `env` when `repo == "astropy/astropy"` so Solver's plain `pytest` invocations also collect cleanly.
   - Update unit tests covering Astropy eval command, Solver env, and updated defaults.
Reference KB: `~/.gemini/Projects/Dalembert/kb/modal_swe_bench_canary_sop.md`.

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量验证（本地双语言单测，合并后单次执行）
- **Python SWE-bench 单测**：
  - 命令：`python3 -m unittest discover -s benchmarks/swe_bench/tests -v`
  - 结果：`Ran 34 tests in 0.050s` — **`OK`**（`0` failed，`0` skipped）。覆盖 `astropy/astropy` 评测命令 `-o addopts= -p no:cacheprovider -W ignore::DeprecationWarning`、Solver 沙箱 `SETUPTOOLS_USE_DISTUTILS=stdlib` 仅对 `astropy/astropy` 注入、以及 `max_turns=120` / `agent_timeout=720` / `sandbox_timeout=900` 新默认参数。
- **Ruby RSpec 全量单测**：
  - 命令：`bundle exec rspec`
  - 结果：**`106 examples, 0 failures`**（`0.06725s`）。覆盖 `SweBenchWorkflow::DEFAULT_MAX_TURNS == 120`、`LOCATE_MAX_CAP == 6` / `REPRODUCE_MAX_CAP == 5`、Stage 3 预算结转（113–118 轮）及 `hub_extension` 默认/显式覆写路径。

### 2. 交付与端到端实测追踪（Git + PVE Modal 零 LLM 验收）
- **Git 提交与同步**：Commit `c764083` 已推送至 `origin/main`（`91e441d..c764083`），PVE `/root/Projects/ruby_lab/Dalembert` 已同步至 `c764083`。
- **`astropy__astropy-8872` 官方 Gold 补丁端到端零 LLM 验收**：
  - 命令：`modal_canary.py --instance-id astropy__astropy-8872 --limit 1 --eval-only --patch-file /tmp/astropy_8872_gold.patch`（严格离线 `eval_block_network: true`）
  - 结果：退出码 **`0`**，`FAIL_TO_PASS: 1/1 PASSED`，`PASS_TO_PASS: 80/80 PASSED`，**`resolved: true`**（此前必在收集阶段 `0 passed / 2 errors` 崩溃）。
- **费用审计**：WorkBuddy LLM 点数消耗 `0`；Modal `Metered Cost: $1.64 -> $1.64`，**`Billed Cost: $0.00`**。
