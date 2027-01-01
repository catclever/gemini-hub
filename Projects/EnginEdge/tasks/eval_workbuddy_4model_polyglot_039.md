---
id: eval_workbuddy_4model_polyglot_039
title: 4-Model WorkBuddy Benchmark on 30-Task Stratified Polyglot Suite
status: completed
priority: high
tags:
- benchmark
- workbuddy
- polyglot
- multi-model
session: conversation://b081d43b-9151-4032-82f0-8fe25d7541f9
---

# 4-Model WorkBuddy Benchmark on 30-Task Stratified Polyglot Suite

## 任务目标与背景
Build a balanced 30-task 6-language stratified Polyglot benchmark subset (polyglot_stratified_30.jsonl) and evaluate 4 WorkBuddy models (hy4, glm 5.4, kimi 3.2 flash, MiniMax M4) on the upgraded Dec 10 EnginEdge harness (b0b2a81) on PVE. Compare against historical Hy4 (2026-11-06: 15/30 = 50.0%) and DeepSeek-V4.1-Flash baselines.

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

- **质量与实证结果（全部 4 模型 × 30 题分层集 + Go-5 补测均已 100% 跑完，PVE 节点 `Antigravity` 最新 `b0b2a81` Release 二进制，`--timeout 180 --max-turns 50`）**：
  - `minimax-m4`: **30/30 (100.0%)** — C++ 5/5, Java 5/5, JS 5/5, Python 5/5, Rust 5/5, Go 5/5 (Go-5 replay `14.5m`; non-Go ~`43.6m`)
  - `kimi-k3.2-flash`: **29/30 (96.7%)** — C++ 5/5, Java 5/5, JS 5/5, Python 5/5, Rust 5/5, Go 4/5 (only `go_counter`; Go-5 replay `10.3m`; non-Go ~`27.1m` — fastest!)
  - `glm-5.4`: **23/30 (76.7%)** — C++ 4/5, Java 4/5, JS 4/5, Python 4/5, Rust 4/5, Go 3/5 (`go_counter`, `go_react` failed; Go-5 replay `13.3m`)
  - `hy4` (Dec 10 Harness `b0b2a81`): **22/30 (73.3%)** — C++ 5/5, Java 5/5, JS 4/5, Python 5/5, Rust 1/5, Go 2/5 (Go-5 replay `21.3m`); compared to Nov 6 old Harness (`15/30 = 50.0%`), **+23.3% (+7 tasks)** overall!
  - Historical `DeepSeek-V4.1-Flash` (Nov 4): `25/30 (83.3%)` — C++ 5/5, Java 4/5, JS 2/5, Python 5/5, Rust 4/5, Go 5/5
- **环境修复与交付痕迹**：
  - 排查并修复 PVE `/root/.bashrc:30` 末尾中文全角冒号 `：`（`export PATH=$PATH:/usr/local/go/bin`），新 shell 验证 `go version go1.23.2 linux/amd64`。
  - 数据集：`datasets/polyglot_stratified_30.jsonl`（本地 + PVE）、`datasets/polyglot_go_5.jsonl`（PVE）。
  - 报告与日志归档：PVE `/root/Projects/EnginEdge/target/wb30_*_report.{md,json}`、`target/wb_go5_*_report.{md,json}`、`target/wb30_logs_*/`、`target/wb_go5_logs_*/`。
  - 发现的超时会话隔离与 Eval 沙箱逃逸问题已独立建卡 `#040` (`fix_bench_timeout_zombie_session_isolation_040`) 并记录至知识库墓地 `kb/graveyard/bench_zombie_websocket_session_crosstalk.md`。
  - 后台队列进程（`1151604`、`1187656`、`1182678`）及定时器已全部清理停止。

### 补充：OSINT 洁净度审计与文档归档 (2027-01-01)
- **云端 OSINT 外挂审计**：
  - `kimi-k3.2-flash`: **0/30** 任务调用云端 OSINT 工具（0 次），100% 洁净。
  - `glm-5.4`: **0/30** 任务调用云端 OSINT 工具（0 次），100% 洁净。
  - `minimax-m4`: **1/30** 任务（`go_robot-simulator`）调用 `doc_fetcher` + `github_code_search`（共 2 次，抓到了 `exercism/go/.../.meta/example.go`）；剔除后仍为 **29/29 (100.0% clean)**。
  - `hy4`: **9/30** 任务调用云端 OSINT 工具（46 次）。
- **文档更新**：已写入本地 `BENCHMARKS.md`（新增 Benchmark 03 全景报告 + 公开基准对比 + 洁净度审计表）与 `README.md`（新增 30 题分层榜单与更新选型建议）。待按需同步至 PVE 并提交 GitHub。

### 补充：严格 `/30` 分母修正（OSINT 排除题保留分母）
- `kimi-k3.2-flash`: Clean **29/30 (96.7%)** | Raw 29/30 | OSINT-Assisted **0** (0/0)
- `minimax-m4`: Clean **29/30 (96.7%)** | Raw 30/30 | OSINT-Assisted **1** (1 pass: `go_robot-simulator`, 0 fail)
- `glm-5.4`: Clean **23/30 (76.7%)** | Raw 23/30 | OSINT-Assisted **0** (0/0)
- `hy4` (12-31): Clean **15/30 (50.0%)** | Raw 22/30 | OSINT-Assisted **9** (**7 pass**, 2 fail — 全部 +7 原始涨分均来自 OSINT 辅助)
- 已同步更新本地 `BENCHMARKS.md` 与 `README.md` 全部表格。

### 交付追踪 (Delivery Trace)
- 已在 [BENCHMARKS.md](file:///Users/kael/Projects/EnginEdge/BENCHMARKS.md) 与 [README.md](file:///Users/kael/Projects/EnginEdge/README.md) 明确说明 5 个云端 OSINT 工具由 `Dalembert` / `descartes-produit` 在 `default` 模式注入（`enginedge run --no-cloud-tools` / `Duhem` 已隔离，`enginedge bench` 待 `#040` 修复）。
- 已同步至 PVE `/root/Projects/EnginEdge`，rebase 至 `origin/main`（`54d7daf chore(license): add MIT-NC license`），提交并推送至 `github.com:catclever/EnginEdge.git` `main`：**`47fec00`** (`2 files changed, 118 insertions(+), 2 deletions(-)`)。
