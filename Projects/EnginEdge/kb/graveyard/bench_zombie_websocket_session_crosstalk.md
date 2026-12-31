---
title: Zombie WebSocket Session Cross-Talk & Eval-Mode Path Escape
description: Post-mortem of timed-out benchmark tasks leaking late Cloud Bridge WebSocket
  execute_tool calls into subsequent tasks, duplicate WS connects, and Eval-mode python3
  -c path escape to /root/Projects/polyglot-benchmark.
date: '2026-12-31'
domain: benchmark-isolation
---

# Zombie WebSocket Session Cross-Talk After Benchmark Timeout

## Symptom (Observed 2026-12-31)
During the WorkBuddy 4-model 30-task benchmark (`wb30_glm-5.4.log`), Task 1 (`rust_doubly-linked-list`) timed out at `181.264s` (`08:32:25`). When Task 2 (`rust_react`) and Task 3 (`rust_wordy`) started immediately afterward:
- `rust_doubly-linked-list` logged **two** `Successfully connected to Cloud Bridge` lines (`08:29:24.322`, `08:29:24.844`).
- Inside `rust_react.log`, `read_file("src/lib.rs")` returned `LinkedList<T>` content from Task 1 (`doubly-linked-list`).
- Inside `rust_wordy` (`[3/30]`), a stale cloud agent attempted `shutil.copy('/tmp/enginedge_bench_1151616_1798705944711703441/react/src/lib.rs', '/root/Projects/polyglot-benchmark/rust/exercises/practice/doubly-linked-list/src/lib.rs')`.
- `/root/Projects/polyglot-benchmark/rust/exercises/practice/doubly-linked-list/{Cargo.toml,src/lib.rs}` was modified outside the temporary sandbox via Python/shell fallback after `read_file` security denial.

## Root Cause
1. Upon client-side wall-clock timeout, `enginedge bench` moves on to the next task without confirming the previous cloud session on `dalembert-production.up.railway.app` was aborted/closed.
2. Duplicate `Successfully connected to Cloud Bridge` connections are opened per task, allowing a lingering secondary WebSocket/session to survive task teardown and deliver late `execute_tool` frames against the next task's active workspace.
3. Also note: `run_verification` allows `python3 -c` (`weight: 60` in Eval mode), so an agent knowing an absolute path like `/root/Projects/polyglot-benchmark/...` can escape the `read_file`/`write_file` chroot jail during Eval runs.

## Mitigation & Fix Plan (Tracked in Task `#040`)
- Send an explicit session cancel/abort frame and close the WebSocket cleanly on both task timeout and normal completion.
- Attach a unique per-task `session_id`/`task_nonce` and drop any `execute_tool` frame not matching the current active task.
- Deduplicate the double WebSocket connect in `enginedge::bridge` / `enginedge::bench`.
- Restore dirty files in `/root/Projects/polyglot-benchmark` after benchmark batches.
- Related: check whether `kimi-3.2-flash` silent 100s hang (fixed by exact slug `kimi-k3.2-flash`) is also exacerbated by upstream retrying unknown model IDs instead of returning HTTP 404.
