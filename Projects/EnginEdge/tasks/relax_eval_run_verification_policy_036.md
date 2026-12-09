---
id: relax_eval_run_verification_policy_036
title: 放宽 Eval 模式 run_verification 策略与受控 Shell 执行
status: completed
priority: high
tags:
- policy
- eval
- tools
- rust
- pve
session: conversation://b57f2268-9107-4d61-a650-16829cc0faf1
---

# 放宽 Eval 模式 run_verification 策略与受控 Shell 执行

## 任务目标与背景
放宽 EnginEdge 在 --mode eval（隔离评测容器）下的 run_verification 命令策略与执行能力，同时保持 PolicyMode::Dev（默认开发模式，权重上限 40）100% 原有严格策略：
- src/policy.rs：新增模式感知入口 evaluate_command_with_policy；Eval 模式放行合法模块名 python -m <module>、python --version/-V、只读 git（show/grep/rev-parse/ls-files）与 git stash（权重 65）、引号内换行 \n、工作区内相对路径 cd、只读过滤管道（head/tail/grep/rg/wc/sort/uniq/cut/sed -n/cat）及受控重定向（2>&1、2>/dev/null、> /tmp/...）。
- src/tools.rs：Eval 模式下仅当命令含放行的未加引号管道/重定向/cd 时走 bash -c 执行，并增加 Unix 进程组超时清理（process_group(0) + kill(-pgid, 9)）；Dev 模式与简单命令保持无 Shell execvp。
- 补充 Dev/Eval 单测并在 PVE (/root/Projects/EnginEdge) 完成 cargo test 与 cargo build --release 交付。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量验证（Quality Track）
- **PVE 单元测试全量通过**：在 `Antigravity:/root/Projects/EnginEdge` 执行 `cargo test`，**62 passed; 0 failed**（1.65s，零编译器警告），覆盖 `policy::tests::test_permanent_blocks`（`Dev`/`Eval` 隔离矩阵）、`policy::tests::test_eval_mode_relaxed_policy`、`tools::tests::test_run_verification_whitelist` 及 `tools::tests::test_run_verification_eval_shell_features`（`python3 --version`、多行 `python3 -c`、`2>&1 | tail -n 2`、`cd src && ...`、`/tmp` 重定向及管道进程组超时终止）。
- **PVE Release 构建与版本校验**：执行 `cargo build --release` 成功（15.64s）；`./target/release/enginedge --version` 输出 `enginedge 0.1.0`（exit 0）。

### 2. 交付追踪（Delivery Track）
- **源码改动**：[src/policy.rs](/Users/kael/Projects/EnginEdge/src/policy.rs)、[src/tools.rs](/Users/kael/Projects/EnginEdge/src/tools.rs)（未执行 Git commit/push，按要求保留工作区修改并同步构建）。
- **PVE 同步与 Release 二进制**：通过 `mutagen sync flush EnginEdge` 同步至 `Antigravity:/root/Projects/EnginEdge`，产物 `/root/Projects/EnginEdge/target/release/enginedge` SHA-256 为 `351bdd7042b55cb88a6aaa63fd2ca80bbb3335e4cce2a2dfa1e6e3708b009f0d`。
