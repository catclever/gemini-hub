---
id: swe_bench_headless_flags_and_eval_python_policy_034
title: Support SWE-bench workflow flags, cloud-tool isolation, and Eval-mode Python
  test runners
status: completed
priority: high
tags: []
session: 8bc0e420-6a50-41a3-95a4-21f573d20bb0
---

# Support SWE-bench workflow flags, cloud-tool isolation, and Eval-mode Python test runners

## 任务目标与背景
Extend enginedge run with --task-name, --workflow-mode, --cloud-tools/--no-cloud-tools, --disabled-tools, and --timeout; add quote-aware shell-free command tokenization, stdin closure, bounded timeout, and SWE-bench Python runner rules in policy.rs and tools.rs.

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 阶段进展（待 PVE 恢复后编译合入）
- **已完成本地源码实现**：
  - `src/policy.rs`：实现无 Shell 引号感知分词 `tokenize_subcommand` 与 `split_and_chains`，支持 Conda/venv/系统 Python 二进制路径归一化及 SWE-bench 测试入口（`./tests/runtests.py`、`bin/test`、`manage.py test`、`tox`、`python -m django test` 及 Eval 模式下权重 60 的 `python -c` / `python <script>`），补充完整单元测试。
  - `src/tools.rs`：`run_verification` 接入 `tokenize_subcommand`、关闭 `stdin`（防止交互式挂起），并新增 `run_subcommand_bounded` 超时强杀（默认 120s，支持 `timeout_secs` 参数）及单元测试。
  - `src/main.rs`：`enginedge run` 新增 `--task-name`、`--workflow-mode`（`swe_bench`/`bug_hunter` 自动提升至 `eval` 策略）、`--cloud-tools` / `--no-cloud-tools`、`--disabled-tools`、`--timeout`，在隔离模式下自动剔除默认 `system_prompt` 中的云端 OSINT 工具提示并格式化输出 `phase_change` 事件，补充 `swe_run_tests`。
- **当前阻塞**：`ssh Antigravity`（`172.16.51.19:22`）返回 `Host is down`，暂无法在 PVE 执行 `cargo test && cargo build --release` 与 Git 提交。保持状态为 `active`，待 PVE 网络恢复后一键同步验证闭环。

## 验证结论
- **质量验证（PVE `x86_64` 编译与全量单测）**：
  - `ssh Antigravity "cd /root/Projects/EnginEdge && cargo test && cargo build --release && ./target/release/enginedge run --help"`
  - 单元测试全量通过：`57 passed; 0 failed`（1.23s，零编译器警告），涵盖引号分词（`test_tokenize_subcommand_quotes_and_escapes`）、Eval Python/Django/SymPy/Conda 路径规则（`test_swe_bench_python_runners_and_conda_paths`）、`run_verification` 超时与引号测试（`test_run_verification_quoted_args_and_eval_python`）、`swe_bench` init 载荷与提示词隔离（`test_build_run_init_payload_*`）。
  - Release 优化编译成功（8.91s），`./target/release/enginedge run --help` 已正确暴露 `--task-name`、`--workflow-mode`、`--cloud-tools`、`--no-cloud-tools`、`--disabled-tools`、`--timeout`。
- **交付轨迹**：
  - PVE Commit：`6ab69cc`（仅暂存提交 `src/main.rs`、`src/policy.rs`、`src/tools.rs`，3 files changed, 919 insertions(+), 98 deletions(-)）
  - 远端推送：`git@github.com:catclever/EnginEdge.git` `272374b..6ab69cc main -> main`
  - PVE Release 产物：`/root/Projects/EnginEdge/target/release/enginedge`（供 `Dalembert` Modal SWE-bench Canary 容器直接挂载使用）
