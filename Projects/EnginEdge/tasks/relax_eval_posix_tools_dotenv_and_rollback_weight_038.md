---
id: relax_eval_posix_tools_dotenv_and_rollback_weight_038
title: Fix Eval .env False Positive, git checkout Weight 80, Temp rm Cleanup & Standalone
  POSIX Tools
status: completed
priority: high
tags:
- policy
- eval
- rust
- pve
session: conversation://67638433-3adf-472d-a53f-8ead63fd7f3a
---

# Fix Eval .env False Positive, git checkout Weight 80, Temp rm Cleanup & Standalone POSIX Tools

## 任务目标与背景
**Goal**: Eliminate 4 verified `PolicyMode::Eval` friction & deadlock bugs uncovered across Duhem's `swe_verified_100tasks_ds_s42_l3` (47 completed tasks -> 30 hit policy rejections; 15/22 unresolved tasks hit policy rejections) and `v1_stress_12` cohorts, **strictly scoped to `PolicyMode::Eval`** while keeping **`PolicyMode::Dev` 100% strict and unchanged**.

**Empirical Motivation (Duhem 47-Task Audit)**:
- `os.environ[...]` blocked by `.env` substring bug (`5` hits in `100_l3`, `6` in `48_baseline`) because `lower_cmd.contains(".env")` matches `s.env` inside `os.environ`!
- `cd /testbed && git checkout -- <file>` deadlocked (`8` hits in `100_l3`, `8` in `v1_stress_12`) because `git checkout -- <file>` has weight `70` and chaining with `cd /testbed` adds `chain_penalty = 10` -> `80 > DEFAULT_EVAL_WEIGHT (75)`! This breaks revert recovery and causes loops/stalls (`astropy__astropy-8872`).
- `rm -f <tmp_dbg.py>` blocked (`10` hits in `100_l3`, `8` in `v1_stress_12`) right after `Dalembert` Stage 3 / `CONVERGE_AND_SUBMIT` explicitly asks the agent to clean up temporary debug scripts, creating a double-bind with the `weight=80` `git checkout` block.
- Standalone harmless POSIX tools (`grep`: 10 hits / 7 failed tasks, `sed`: 5 hits, `printf`/`echo`/`cat`/`ls`/`mkdir`: 12 hits) are currently only permitted on the right side of `|`, causing `Weight 100 Denied` when invoked directly; and `;` chaining (`17` hits / 6 failed tasks, e.g. `... | tail -3; python -c ...` or `pytest ...; git stash pop`) is unconditionally rejected.

**Implementation Requirements (`src/policy.rs`, plus `src/tools.rs` `use_shell` parity check)**:
1. **Fix `.env` Sensitive-Pattern False Positive (`src/policy.rs` ~line 133)**:
   - Replace naive `lower_cmd.contains(".env")` with path/filename-boundary matching (e.g., match `.env`, `.env.*`, `/.env`, `/.env.*`, quoted or whitespace/separator-delimited) so `os.environ`, `sys.env`, `dotenv` Python module imports (wait: check package names vs actual `.env` secret files!) do NOT false-trigger, while `.env`, `.env.local`, `cat .env`, `/testbed/.env` remain 100% blocked in both `Dev` and `Eval`.
2. **Fix `git checkout --` / `git restore` + `cd` Weight `80 > 75` Deadlock (`PolicyMode::Eval`)**:
   - In `PolicyMode::Eval`, prevent `cd /testbed && git checkout -- <file>` and `cd /testbed && git restore <file>` from exceeding `DEFAULT_EVAL_WEIGHT (75)` (either lower Eval single-file `git checkout -- <file>` / `git restore` weight from `70` to `65`, OR waive `chain_penalty` when `cd <workspace>` is the only added segment, so `<= 75`). Add explicit regression test for `cd /testbed && git checkout -- foo.py && git status --short`.
3. **Allow Safe Workspace-Scoped Temp File Cleanup in `PolicyMode::Eval`**:
   - Keep `rm` / `git clean` permanently blocked in `PolicyMode::Dev`.
   - In `PolicyMode::Eval`, permit safe single/multi-file removal ONLY when:
     - No recursive/force-root flags (`-r`, `-R`, `--recursive`), no wildcards (`*`, `?`) matching outside workspace, no `..`, no leading `/` outside `/testbed/<relative>` or `/tmp/<safe_name>` (reuse `is_allowed_eval_cd_target` / `/tmp/` safety rules; forbid removing `/testbed` itself or `.git`). Valid flags: `-f`, `--force` only. (Assign e.g. weight `65`, `use_shell = false` unless chained).
     - Also permit safe `git clean -f <single_relative_path>` (forbid `-fd`, `-fx`, `-x`, `-d` repo-wide nuke) in `PolicyMode::Eval` (`weight = 65`).
4. **Allow Standalone Harmless POSIX Inspection Tools & Workspace `mkdir`/`touch` + `;` Chaining in `PolicyMode::Eval`**:
   - Keep **`PolicyMode::Dev` 100% unchanged** (`grep`, `cat`, `ls`, `mkdir`, `;` remain denied in `Dev`).
   - In `PolicyMode::Eval` top-level `evaluate_single_subcommand`:
     - Allow read-only POSIX inspection utilities (`weight = 15`): `grep`, `rg`, `cat`, `head`, `tail`, `ls`, `find` (forbid `-exec` / `-execdir` / `-delete` / `-ok`), `wc`, `pwd`, `which`, `nl`, and read-only `sed -n` (forbid `sed -i` / `--in-place` — reuse existing `evaluate_eval_pipe_filter` safety checks!). All paths still inherit `..` and sensitive-file checks.
     - Allow safe workspace-bounded directory/file creation (`weight = 40`): `mkdir` (allow `-p`; validate every non-flag path target with `is_allowed_eval_cd_target` or `/tmp/...`), `touch` (validate path targets similarly).
     - Allow `;` command delimiter in `split_and_chains_for_mode` ONLY when `mode == PolicyMode::Eval` (quote-aware, splitting into segments validated identically to `&&`, setting `use_shell = true`).
     - Keep all anti-cheat & security red lines intact: `git fsck`, `git rev-list`, `git log --all`, `git branch -a`, `git tag`, `bash`/`sh`/`zsh`/`sudo`/`curl`/`wget`/`ssh`, `..`, sensitive keys/files, dangerous env vars (`LD_*`, `DYLD_*`, `BASH_ENV`, etc.).

**PVE Build & Verification**:
- Sync/implement on PVE (`/root/Projects/EnginEdge`), verify `cargo test` (100% pass with thorough `PolicyMode::Eval` vs `PolicyMode::Dev` parity unit tests), `cargo clippy --all-targets`, `cargo build --release` (`/root/Projects/EnginEdge/target/release/enginedge`), and push to `catclever/EnginEdge`.
- **Execution Note**: PVE-Native project; dispatch via `pve-dispatch` or execute on `Antigravity:/root/Projects/EnginEdge`. Once `#038` binary is compiled on PVE, resume/re-run `Duhem` 100-task clean cohort to measure before/after Pass@1 delta.

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 交付验收清单（已核销）
- [x] Fix `.env` 敏感模式误报（`matches_dotenv_secret` 基于前后词/路径边界匹配，放行 `os.environ`、`sys.env`、`dotenv`，同时在 `Dev` 与 `Eval` 模式 100% 拦截 `.env`、`.env.*`、`/.env`、`/.env.*`）
- [x] 修复 `git checkout -- <file>` / `git restore <file>` 与 `cd` 链式权重 `80 > 75` 死锁（`PolicyMode::Eval` 单文件回滚权重降为 `65`，`cd /testbed && git checkout -- foo.py && git status --short` 权重 `75 <= 75`；`PolicyMode::Dev` 保持权重 `70` 不变；补充 `git log --all/--branches/--tags/--remotes/--glob/--reflog/-g` 与 `git branch -a/--all/-r/--remotes/-d/-D/-m/-M/-c/-C/-f` 防作弊拦截）
- [x] `PolicyMode::Eval` 安全临时文件清理（`evaluate_eval_rm` 仅允许 `-f`/`--force` 与工作区相对路径、`/testbed/<rel>` 或 `/tmp/<safe_name>`，禁止 `-r`/`-R`/`--recursive`、通配符 `*`/`?`/`[`/`]`、`.`、`.git` 及 `/testbed` 自身，权重 `65`；允许 `git clean -f [--] <single_relative_path>`，禁止 `-fd`/`-fx`/`-d`/`-x`；`PolicyMode::Dev` 保持永久拦截）
- [x] `PolicyMode::Eval` 独立只读 POSIX 检查工具、工作区 `mkdir`/`touch` 与 `;` 分号链（放行 `grep`/`rg`/`cat`/`head`/`tail`/`ls`/`wc`/`pwd`/`which`/`nl`/`sed -n`/只读 `find`（禁止 `-exec*`/`-ok*`/`-delete`/`-fprint*`/`-fls*`）权重 `15`；放行路径受控 `mkdir`/`touch` 权重 `40`；`split_and_chains_for_mode` 仅在 `Eval` 模式放行未引号 `;` 并置 `use_shell = true`；`PolicyMode::Dev` 100% 保持严格不变）
- [x] `PolicyMode::Eval` vs `PolicyMode::Dev` 单元测试与 `src/tools.rs` 端到端 `use_shell` 验证、PVE Release 编译及 GitHub 推送

## 验证结论
- **质量验收 (PVE `Antigravity:/root/Projects/EnginEdge`)**:
  - `cargo test` → **69 passed; 0 failed; 0 ignored** (1.30s)，含新增 `test_dotenv_boundary_no_false_positives_and_strict_secret_blocking`、`test_eval_git_rollback_weight_and_anti_cheat_parity`、`test_eval_safe_rm_and_git_clean_and_dev_parity`、`test_eval_standalone_posix_tools_mkdir_touch_semicolon_and_dev_parity` 及 `tools::tests::test_run_verification_eval_shell_features` 新增 `os.environ` / `;` / `touch` / `grep` / `rm -f` 端到端用例。
  - `cargo clippy --all-targets` → `src/policy.rs` 与 `src/tools.rs` **0 warning**（仅余 1 条原有 `src/ast.rs:459` `manual_pattern_char_comparison` 告警）。
  - `cargo build --release` → 构建成功（6.45s），产出 `/root/Projects/EnginEdge/target/release/enginedge`（13M）。
- **交付轨迹**:
  - Commit SHA: `b0b2a811493285480793036c6853ef703eac774b` (`b0b2a81`)
  - Push Target: `github.com:catclever/EnginEdge.git` (`cdc1e65..b0b2a81 main -> main`)
