---
id: polish_eval_policy_guidance_and_workspace_cd_037
title: Polish PolicyMode::Eval Workspace cd, Env Prefixes & Actionable Error Hints
status: completed
priority: medium
tags:
- policy
- eval
- rust
- pve
session: conversation://67638433-3adf-472d-a53f-8ead63fd7f3a
---

# Polish PolicyMode::Eval Workspace cd, Env Prefixes & Actionable Error Hints

## 任务目标与背景
**Goal**: Perform targeted, stateless improvements in `EnginEdge` (`src/policy.rs`) strictly scoped to `PolicyMode::Eval` (keeping `PolicyMode::Dev` 100% strict) to eliminate harmless P3 friction turns (`cd /testbed`, `PYTHONPATH=...`, unguided syntax rejections) observed across 48 SWE-bench Verified tasks.

**Can Run In Parallel With**: `Duhem` Layer 2 probes & `Dalembert` Layer 3 guardrails.

**Reference**: `IRON_RULES.md`, `kb/architecture.md`, `src/policy.rs`.

**Implementation Requirements**:
1. **Workspace-Scoped Absolute `cd` in `PolicyMode::Eval` (`src/policy.rs`)**:
   - Currently `dir.starts_with('/')` rejects `cd /testbed` and `cd /testbed/<subdir>`. In `PolicyMode::Eval`, permit `cd /testbed` and `cd /testbed/<relative_subdir>` (canonicalized / checked against `..` traversal and explicitly keeping `/tmp`, `/etc`, `/root`, `/workspace`, and outside-workspace paths rejected).
2. **Benign Test-Runner Env Prefixes in `PolicyMode::Eval`**:
   - Allow leading benign Python environment assignments before `python`/`python3`/`pytest` in `PolicyMode::Eval` (e.g., `PYTHONPATH=...`, `PYTHONUNBUFFERED=1`, `PYTHONDONTWRITEBYTECODE=1`), while strictly blocking dangerous loader/exec env vars (`LD_PRELOAD`, `LD_LIBRARY_PATH`, `DYLD_*`, `BASH_ENV`, `ENV`).
3. **Actionable Rejection Hints (Zero LLM-Loop Coupling)**:
   - Keep `git fsck`/`rev-list`/`tag`/archaeology blocks and shell metacharacter guards (`>`, `;`, `$`) intact, but enrich error messages with concise tool alternatives (e.g., `"Forbidden shell metacharacter '>' strictly blocked by policy. Hint: use write_file/edit_file or pass inline python -c instead of shell redirection."`, and similar hints for `mkdir`/`printf`/`cd` outside workspace).
4. **PVE Verification & Build**:
   - Add unit tests in `src/policy.rs` covering `PolicyMode::Eval` vs `PolicyMode::Dev` parity.
   - Verify `cargo test`, `cargo clippy --all-targets`, and `cargo build --release` on PVE (`/root/Projects/EnginEdge/target/release/enginedge`), then push to `catclever/EnginEdge`.

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 交付验收清单（已核销）
- [x] Workspace-Scoped Absolute `cd` in `PolicyMode::Eval` (`is_allowed_eval_cd_target`: 允许 `/testbed` 与 `/testbed/<relative_subdir>`，含组件标准化、`..` 拒绝与 `/testbed` 存在时的 symlink canonicalize 逃逸校验；严格拒绝 `/tmp`、`/etc`、`/root`、`/workspace`、`/testbed2` 等；`PolicyMode::Dev` 保持 100% 严格拒绝)
- [x] Benign Test-Runner Env Prefixes in `PolicyMode::Eval` (`validate_eval_env_assignment`: 仅允许白名单安全 Python/测试环境变量前置在 Python 测试运行器前并强制 `use_shell = true`；严格拦截 `LD_*`、`DYLD_*`、`BASH_ENV`、`ENV`、`PYTHONSTARTUP` 等危险变量及非安全 `PYTHONPATH`；`PolicyMode::Dev` 100% 严格拒绝)
- [x] Actionable Rejection Hints (`src/policy.rs`: 保持 `git fsck`/`rev-list`/`tag` 与 `>`、`;`、`$`、`<` 等全部安全红线，补充无状态精简工具替代 Hint，覆盖 `>`、`;`、`$`、`<`、`mkdir`、`printf`、`echo`、`cat`、`grep`、`env`、`export`、`cd` 越界及 `git` 禁令子命令)
- [x] 单元测试与 PVE 全量验证及发布构建（`src/policy.rs` 新增 3 组 Eval vs Dev 对等单元测试；`src/tools.rs` 新增 1 组 Eval 环境变量端到端执行测试）

## 验证结论
- **质量验收 (PVE `Antigravity:/root/Projects/EnginEdge`)**:
  - `cargo test` → **65 passed; 0 failed; 0 ignored** (1.17s)，涵盖新增 `test_eval_workspace_scoped_absolute_cd_and_dev_parity`、`test_eval_benign_python_env_prefixes_and_dev_parity`、`test_actionable_rejection_hints_and_intact_guards` 及 `tools::tests::test_run_verification_eval_shell_features` 端到端验证。
  - `cargo clippy --all-targets` → `src/policy.rs` 与 `src/tools.rs` **0 warning**（仅存 1 条原有 `src/ast.rs:459` 的 `manual_pattern_char_comparison` 告警）。
  - `cargo build --release` → 构建成功（6.86s），产出 `/root/Projects/EnginEdge/target/release/enginedge`（13M）。
- **交付轨迹**:
  - Commit SHA: `cdc1e659f7037b3934956fd1b9f5900e929bc5ab` (`cdc1e65`)
  - Push Target: `github.com:catclever/EnginEdge.git` (`6ab69cc..cdc1e65 main -> main`)
  - 同步范围：含本次 `src/policy.rs` / `src/tools.rs` 改动及工作区既有已完成任务（`027`/`028`/`035`/`036`）的关联源码改动，未夹带 `datasets/*.jsonl`、`probe.test.js` 等未跟踪临时文件。
