---
id: fix_smb_mount_state_machine_and_netfs_027
title: 根治 SMB 挂载后自动关闭重连、探针误杀及休眠唤醒漏重连问题
status: completed
priority: high
tags:
- smb
- disk_monitor
- netfs
- bugfix
session: conversation://26cdb6b0-5cfe-4e36-a007-c9e1e41508ad
---

### 任务背景与问题现象
用户反馈 SMB 挂载（`EagleVault` 等）断联后无法自动重连；首轮修复合并并重启 `TaiChi.app` 后，实机日志显示启动及手动触发仍无法挂载 `EagleVault`。

### 根因分析
1. **`handleMountEvent` 误调 `cancelRetry` 污染 `isActive`**：此前每次 SMB 成功挂载或 `connect()` 执行时均调用 `cancelRetry(id:)`，把 `isActive` 持久化写回为 `false`，导致断线或休眠后永不触发自动重连。
2. **`osascript` 挂载阻塞与弹窗缺陷**：旧实现依赖 `osascript` 调用 `mount volume`，存在 AppleEvent 阻塞与重试期间弹出系统报错窗口问题，且无法准确回收 `/Volumes/<Share>-1` 漂移路径。
3. **macOS 15+/26 Ad-Hoc 签名 `NECP` 丢弃进程内局域网探针（Round 2 关键定位）**：`build_app.sh` 使用 ad-hoc 签名（无 Team ID），每次构建均产生新的 Mach-O `LC_UUID`；`nehelper` 按旧 `LC_UUID` 缓存导致内核 `NECP` 在 `SYN_SENT` 阶段以 `errno = 65 (EHOSTUNREACH, reason: NECP)` 在 `0ms` 丢弃 `TaiChi` 进程内的 `probeTCPReachability` 探测包，导致 `connect()` 提前中止、从未调用 `NetFSMountURLAsync`。
4. **事件感知与 URL/路径匹配缺口**：缺少 `NSWorkspace.didWakeNotification` 唤醒重连、网络瞬断抖动防护，以及特殊字符 URL 构造与 `/Volumes/<Share>-1` 后缀路径去重机制。

### 核心修复方案
- **`Sources/TaiChi/Models.swift`**：在 `TaiChiSettings.loadActiveSMBMounts()` 中加入一次性自愈迁移 `didHealSMBBug462a267IsActive`，恢复历史被误关的 `isActive`。
- **`Sources/TaiChi/Island/DiskMonitorManager.swift`**：
  - 分离 `stopRetryTimer(id:)` 与 `cancelRetry(id:)`，保证仅用户显式暂停/卸载/删除才置 `isActive = false`；引入 `mountingIDs` 并发锁与失败前 `refreshMountStates()` 状态对账。
  - 移除 `OnceResumeGate`、`extractHostAndPort`、`isHostReachable`、`probeTCPReachability`，改为直接调用 `NetFSMountURLAsync`（走系统签名进程 `NetAuthSysAgent` XPC 绕过进程 `LC_UUID` `NECP` 限制），并由 `NetFSMountGate` 管理异步超时与 `NetFSMountURLCancel` 取消。
  - 首轮挂载（自动重连与手动点击）统一采用 `kNAUIOptionNoUI`（`8.0s` 超时）通过 Keychain 静默登录并抑制离线弹窗；仅在 `!isRetry && isNetFSAuthError(errorCode)`（`80, 81, 13, -5045, -5046, -5997, -5999, -6004, -25308`）时回退一次 `kNAUIOptionAllowUI`（`30.0s` 超时），`-128` 用户取消不报错。
  - 完善 `makeSMBURL(from:)`、`normalizeSMBRemote(_:)` 与 `resolveMountedSMBRemote(for:mountLines:)` 归一化去重；接入 `didWakeNotification`（`3.0s` 延迟）与 `NWPathMonitor` 边沿防抖（`0.8s`），首跳重试延迟缩短为 `0.5s`（`0.5s, 5s, 15s, 45s, 135s`）；引入 `os.Logger`（`com.kael.taichi` / `DiskMonitor`）输出脱敏日志。
- **`Sources/TaiChi/DiskMonitorTab.swift`**：新增服务器连接入口复用 `DiskMonitorManager.shared.makeSMBURL(from:)` 并延迟刷新挂载状态。
- **`build_app.sh`**：在生成的 `Info.plist` 中新增 `NSLocalNetworkUsageDescription` 权限声明。
- **知识沉淀**：活跃规范 [smb_netfs_mount_and_reconnect_specification.md](file:///Users/kael/.gemini/Projects/taichi_launcher/kb/smb_netfs_mount_and_reconnect_specification.md)；防坑公墓 [necp_adhoc_uuid_lan_socket_drop.md](file:///Users/kael/.gemini/Projects/taichi_launcher/kb/graveyard/necp_adhoc_uuid_lan_socket_drop.md)。

## 验证结论
1. **质量与功能验证**：
   - Swift 6 类型检查与构建脚本语法检查（`dev` 合并前验证）：`bash -n /Users/kael/Projects/taichi_launcher/build_app_task_fix_smb_mount_state_machine_and_netfs_027.sh` 与 `swiftc -typecheck -swift-version 6` 均返回 **exit code 0**（0 error, 0 warning）。
   - 核心逻辑单元测试（直接复用 `dev` 沙盒单次验证）：`swiftc -swift-version 6 -module-cache-path /tmp/swift-module-cache /Users/kael/.gemini/antigravity/brain/3a359993-edd5-4cfa-9f63-74b7d04cf5e9/scratch/test_smb_logic.swift -o /tmp/test_smb_logic && /tmp/test_smb_logic` -> **65 passed, 0 failed**（覆盖 `isNetFSAuthError`、`[0.5, 5.0, 15.0, 45.0, 135.0]` 退避、`makeSMBURL`、`normalizeSMBRemote`、`stopRetryTimer` vs `cancelRetry`、`/Volumes/Media-1` 去重与 `didHealSMBBug462a267IsActive` 迁移）。
   - 合并后全量编译、Bundle 校验与实机验收：`bash build_app.sh` 返回 **exit code 0**（`Build complete! (4.59秒)`），`plutil -lint TaiChi.app/Contents/Info.plist && plutil -p TaiChi.app/Contents/Info.plist` 返回 `OK`（含 `NSLocalNetworkUsageDescription`）；用户手动重启 `TaiChi.app` 后实机确认 `EagleVault` 自动挂载修复并正常工作。
2. **交付与环境流向**：
   - 修改文件：`Sources/TaiChi/Models.swift`、`Sources/TaiChi/Island/DiskMonitorManager.swift`、`Sources/TaiChi/DiskMonitorTab.swift`、`build_app.sh`（原文件均保留 `.bak` 备份）。
   - 应用产物：`/Users/kael/Projects/taichi_launcher/TaiChi.app` 已签名生效。
   - 知识库索引：`kb/knowledge.md` 与 `kb/graveyard/grave.md` 已通过 `knowledge-manager` MCP 同步更新。
