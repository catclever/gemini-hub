---
id: polish_eval_policy_guidance_and_workspace_cd_037
title: Polish PolicyMode::Eval Workspace cd, Env Prefixes & Actionable Error Hints
status: active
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
