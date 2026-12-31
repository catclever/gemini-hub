---
id: fix_bench_timeout_zombie_session_isolation_040
title: Fix Bench Timeout Zombie WebSocket Session Cross-Talk & Isolation
status: backlog
priority: high
tags:
- bug
- bench
- websocket
- isolation
session: null
---

# Fix Bench Timeout Zombie WebSocket Session Cross-Talk & Isolation

## 任务目标与背景
Observed during WorkBuddy 4-model 30-task benchmark (glm-5.4, 2026-12-31): When Task 1 (rust_doubly-linked-list) timed out at 181s, the cloud session on dalembert-production.up.railway.app continued executing and sent stale execute_tool calls into Task 2 (rust_react) and Task 3 (rust_wordy). Also noticed duplicate 'Successfully connected to Cloud Bridge' lines per task and mutations to /root/Projects/polyglot-benchmark/rust/exercises/practice/doubly-linked-list/. Fix: (1) send explicit abort/close frame on task timeout/completion, (2) tag/validate per-task session_id or task_nonce and ignore stale execute_tool frames, (3) fix duplicate WS connect, (4) audit/restore /root/Projects/polyglot-benchmark git dirty files. (Check whether glm-5.4 Go 0/5 was also affected after run finishes.)

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1
