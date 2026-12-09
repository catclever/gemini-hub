---
id: antiverse_done_signal_reaper_sentinel_032
title: 'Dual-layer DONE reaper: in-runner sentinel + watchdog-triggered reap so agy
  -i exits after task completion and 2h warm period actually starts'
status: completed
priority: high
tags:
- pve
- antiverse
- zellij
- lifecycle
- resource-leak
session: 4778236a-e850-40dd-b2f9-7741935d4210
---

# Dual-layer DONE reaper: in-runner sentinel + watchdog-triggered reap so agy -i exits after task completion and 2h warm period actually starts

## 任务目标与背景
Root cause: agy -i stays resident in TUI after writing DONE signal, so the runner never reaches the warm-period loop; sessions accumulated 10h+ (10 agy x ~80MB, swap full, load 270). Fix: (B) antiverse-sentinel watches --signal-file inside the runner; on DONE/FAILED waits 60s grace, defers while a client is attached, then gracefully terminates the agy subtree (reap marker suppresses Level-1 auto-revive) so the lightweight 2h warm loop takes over and later sleeps to EXITED. (A) pve_watchdog.sh / remote_watchdog.sh trigger `antiverse reap` after DONE as redundancy.

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 实施
- 新增 `config/scripts/antiverse-sentinel`（watch / reap 两种模式，幂等，reap marker 抑制 Level-1 自动复活，先 TERM 后 KILL 整棵 agy 子进程树，排除哨兵自身）
- `antiverse-run`：新增 `--signal-file` / `--reap-grace`；runner 写 `/tmp/antiverse_<safe>.pid`，后台拉起哨兵；主命令返回后关闭哨兵（避免误杀回车复活的 agy -c）；修复 `--as-tab` 模式保温到期会误杀共享 Session 的问题；保温提示改为原地刷新
- `antiverse`：新增 `reap <TARGET> [--force]` 子命令
- `pve_watchdog.sh`：传 `--signal-file`，检测到 DONE/FAILED 后在 PVE 上 detached 执行 `sleep 60; antiverse reap`
- `remote_watchdog.sh`：传 `--signal-file`；EXIT trap 串联 `cleanup_local_proc; reap_session_async`
- `pve-dispatch/SKILL.md`：更新生命周期说明 + 新派发器必须传 `--signal-file` 的约束

## 验证结论
1. 质量验证：
   - `bash -n` 5 个脚本全部 OK
   - PVE 端到端测试（假 agy：写 DONE 后 `exec sleep 100000` 常驻，模拟 `agy -i`）：
     - Layer B `[test] reap_b`（grace 5s, warm 0h）：哨兵自动收起，Session 自行进入 `(EXITED - attach to resurrect)`，无 `agy -c` 复活尝试
     - Layer A `[test] reap_a`（`antiverse reap`，warm 1h）：常驻进程被清除，pane 显示 `Command finished with exit code: 0` + 保温倒计时 60→57 分，Session 保持活跃
     - 测试后无残留 sentinel / sleep / agy -c 进程，测试 Session 与临时文件已清理
2. 交付追踪：已 scp 部署 `/usr/local/bin/{antiverse,antiverse-run,antiverse-sentinel}`（755）；`remote_watchdog.sh` / `pve_watchdog.sh` 经 mutagen 同步到 `/root/.gemini/config/scripts/`。config 目录非 git 仓库，无 commit。

## 事故背景
清理前：10 个已 DONE 的 Session 常驻 8–10h，10 个 agy × ~80MB，Swap 511/512Mi，load 271。清理后：内存 2.6G→956M，load 2.13。
