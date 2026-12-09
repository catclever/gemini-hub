---
id: harden_swe_bench_retry_prompts_and_sandbox_isolation_011
title: 加固 Dalembert 429 退避重试、Stage 3 收尾提示词与 Modal 防泄露离线评测沙箱
status: completed
priority: high
tags:
- swe-bench
- retry
- modal
- anti-leakage
- hy4
session: conversation://ff1557f6-91c8-450a-a1cb-4e0e3f1d89bb
---

# 加固 Dalembert 429 退避重试、Stage 3 收尾提示词与 Modal 防泄露离线评测沙箱

## 任务目标与背景
基于首轮 12 仓库基线审计执行四项系统加固：1) Dalembert LLM 调用增加 429/5xx/网络抖动指数退避自动重试（最多 4 次，仅计一次逻辑 turn）；2) SweBenchWorkflow Stage 2/3 提示词加固（严禁修好后临时回滚自证 Red Light、严禁全仓慢回归、提示 replace_symbol 同名方法与整类覆盖避坑及单行命令约束）；3) Modal Solver 沙箱启动前固化脏配置基线并清洗 .git 后续提交防泄露，sandbox_timeout 拉大至 720s 保底收割补丁；4) Clean Eval 沙箱开启 block_network=True 对齐官方离线评测，部署 Railway 并重跑 seed=42 的 12 题对比验证。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 阶段进展 (代码合并、双栈单测与线上部署推送已完成，等待 Modal v2 批测结果)
- **质量验证（Quality Verification）**:
  - Ruby 单测：`bundle exec rspec` -> **`105 examples, 0 failures`**（0.05772s），验证 `429/502/503/Net::ReadTimeout` 指数退避重试、可重入保护、重试不额外扣减 Stage 轮次预算、Stage 1–3 加固提示词。
  - Python 单测：`python3 -m unittest discover -s benchmarks/swe_bench/tests -v` -> **`Ran 24 tests in 0.027s — OK`**，验证 Solver `.git` 基线固化与历史清洗、780s 超时余量与 `rc=124` 补丁保底收割、Clean Eval `block_network=True` 离线评测及 2 并发错峰派发。
- **交付与环境流向（Delivery Trace）**:
  - Commit SHA: `c69256b` (`fix(swe-bench): add LLM 429 retry, Stage 3 anti-timeout rules, git scrub, and offline eval`)
  - 推送目标：`origin/main` (`39c7410..c69256b`)，触发 Railway 自动滚动部署。

## 最终验证与线上实测结论 (completed)
- **双栈单测与代码交付**:
  - Ruby 单测：`bundle exec rspec` -> **`105 examples, 0 failures`** (0.05772s)
  - Python 单测：`python3 -m unittest discover -s benchmarks/swe_bench/tests -v` -> **`Ran 24 tests in 0.027s — OK`**
  - Commit SHA: `c69256b` -> 已推送 `origin/main` 并验证 Railway `/healthz` HTTP 200 OK。
- **Modal 云端 v2 实测核验 (`swe_verified_12repos_hy4_s42_v2`)**:
  - Solver 容器基线固化与 `.git` 历史清洗全部生效（12/12 容器 `[Baseline] Normalized solver git baseline & scrubbed history (rc=0)`，`sphinx-9258` 的 1457B 脏 `tox.ini` diff 已清零）。
  - 云端 `Dalembert::Agent` 指数退避重试生效（每波持续重试约 `450~475s`），但在 **10:54–11:39 CST 连续 45 分钟**内，上游 `hy4` 通道对第 1 轮第 1 次请求亦 100% 返回 `HTTP 429`（与 v1 在 `08:51 CST` 后 5 题全部首轮 429 完全吻合），证实并非瞬时并发限流，而是 **`hy4` 上游账号/日额度已耗尽（Hard Quota 429）**。
  - Modal 账单核验：`Metered Cost` `$0.69 -> $1.32`（本次消耗 `$0.63` 免费额度，月度 `$30` 免费额度剩余 `$28.68`），**`Billed Cost: $0.00`**，`CircuitBreaker: OK`。
