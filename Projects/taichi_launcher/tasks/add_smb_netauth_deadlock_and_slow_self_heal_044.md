---
id: add_smb_netauth_deadlock_and_slow_self_heal_044
title: 为 SMB 挂载增加 NetAuthSysAgent 死锁自愈与慢速后台巡检机制
status: completed
completed_at: 2026-12-07T06:13:54.552Z
priority: high
tags:
- smb
- netfs
- self_heal
- disk_monitor
session: c6bce0a6-6556-4fa7-b40e-1af53e0bfc56
---

# 为 SMB 挂载增加 NetAuthSysAgent 死锁自愈与慢速后台巡检机制

## 任务目标与背景
在 DiskMonitorManager 中为 SMB 挂载增加两级自愈机制：(1) NetAuthSysAgent 死锁自愈：严禁引入进程内 BSD/NW TCP 探针（遵守 necp_adhoc_uuid_lan_socket_drop.md），继续直接走 NetFSMountURLAsync (kNAUIOptionNoUI, 8s 超时)；统计连续 ETIMEDOUT (60) 次数，连续 >= 2 次且距离上次重启超冷却期 (120s) 且无其他并发挂载时，以 SIGKILL 终止当前用户的卡死 NetAuthSysAgent 让 launchd 拉起新实例；(2) 低功耗慢速后台巡检：5 次快速退避失败后保留 isActive 不变，以 300s 周期静默巡检挂载，直至成功、断网或手动暂停/卸载。参考 KB: ~/.gemini/Projects/taichi_launcher/kb/smb_netfs_mount_and_reconnect_specification.md 与 ~/.gemini/Projects/taichi_launcher/kb/graveyard/necp_adhoc_uuid_lan_socket_drop.md。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量验证（Dev 独立 Swift 6 沙盒单测 + Ops 完整应用构建签名）**：
  - 独立 Swift 6 严格并发单元测试（`/Users/kael/.gemini/antigravity/brain/b7ddea5f-56ef-467e-a9d0-5f669e22e70a/scratch/`）：`DEVELOPER_DIR=/Applications/Xcode.app/Contents/Developer swiftc -swift-version 6 ...` 编译并通过 **34 passed, 0 failed**（覆盖 `shouldRecoverNetAuthAgent` 连续超时阈值/冷却期/并发挂载互斥/离线门控、`nextConsecutiveTimeoutCount` 递增与重置不变量、`shouldFallbackToInteractiveAuth` 重试与慢巡检静默约束、`fastRetryDelaySeconds`/`nextFastRetryTransition` 5 级退避转 `.enterSlowHeal` 以及 `shouldScheduleSlowHeal` 前置条件）。
  - 完整项目构建与签名验证：`bash build_app.sh` 编译通过（`Build complete! (5.17秒)`，`codesign --verify --deep --strict TaiChi.app` 成功）。
- **交付轨迹**：
  - 已完成草稿合入 [DiskMonitorManager.swift](file:///Users/kael/Projects/taichi_launcher/Sources/TaiChi/Island/DiskMonitorManager.swift)（备份至 `DiskMonitorManager.swift.bak`，已清理 `.draft`）并打包更新 `TaiChi.app`；遵循 `IRON_RULES.md` 未自动杀启 `TaiChi` 进程，等待用户物理重启 PVE 及手动重启 `TaiChi.app` 后完成端到端挂载验收。
