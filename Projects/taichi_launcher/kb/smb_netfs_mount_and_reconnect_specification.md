---
title: SMB 原生 NetFS 静默挂载、状态机守恒与唤醒自动重连架构规范
description: 规范 DiskMonitorManager 基于 NetFSMountURLAsync (NetAuthSysAgent XPC + kNAUIOptionNoUI)
  的静默 Keychain 挂载与按需 UI 回退、stopRetryTimer/cancelRetry 状态机分离、/Volumes/<Share>-1 远端归一化去重、网络/休眠唤醒重连机制及
  NetAuthSysAgent 死锁恢复 + 300s 慢速巡检两级自愈架构。
date: '2026-11-29'
---

# SMB 原生 NetFS 静默挂载、状态机守恒与唤醒自动重连架构规范

## 1. 原生 NetFS XPC 挂载管线（`mountSMBVolume` 与 `connect`）

1. **严禁前置进程内局域网 Socket 探针**：
   - 必须直接调用 `NetFSMountURLAsync` 发起挂载，通过 XPC 交由系统签名的 `/System/Library/CoreServices/NetAuthAgent.app/Contents/MacOS/NetAuthSysAgent` 执行网络连接与挂载。
   - 由于 ad-hoc 签名在重编译后会轮换 Mach-O `LC_UUID`，导致 XNU 内核 `NECP` 以 `errno = 65 (EHOSTUNREACH)` 丢弃进程内发出的局域网 TCP 包，**禁止** 在 `connect()` 前引入进程内 BSD `connect()` 或 `NWConnection` 预检门控（详见 `kb/graveyard/necp_adhoc_uuid_lan_socket_drop.md`）。
2. **选项字典与并发超时门控**：
   - `open_options` 与 `mount_options` 必须使用可变的 `NSMutableDictionary` 桥接为 `CFMutableDictionary`（`kNAUIOptionKey`、`kNetFSSoftMountKey = true`），防止不可变字典触发底层异常。
   - 使用 `NetFSMountGate`（`NSLock` 保护 `CheckedContinuation` 与 `AsyncRequestID`）保证回调与超时竞争只恢复一次；锁释放后再执行 `continuation.resume(...)` 与 `NetFSMountURLCancel(...)`。
3. **无弹窗静默 Keychain 认证与按需 UI 回退**：
   - 首轮（无论自动重连 `isRetry == true`、慢巡检 `isSlowHeal == true` 还是人工触发）统一先以 `kNAUIOptionNoUI`（`8.0s` 超时）静默挂载，在 `NetAuthSysAgent` 内读取既有 `login.keychain-db` 凭证，确保主机离线时不弹出系统错误对话框。
   - 仅当 `!isRetry && !isSlowHeal && DiskMonitorManager.isNetFSAuthError(errorCode)` 命中明确认证/权限错误码（`EAUTH` 80、`ENEEDAUTH` 81、`EACCES` 13、`-5045`、`-5046`、`-5997`、`-5999`、`-6004`、`-25308`）时，才回退执行一次 `kNAUIOptionAllowUI`（`30.0s` 超时）。
   - 用户主动取消码 `-128`（`userCanceledErr`）不触发失败通知弹窗。

---

## 2. 状态机守恒与 `isActive` 持久化不变量

1. **`stopRetryTimer(id:)` 与 `cancelRetry(id:)` 职责严格分离**：
   - **内部生命周期回调**（`handleMountEvent`、`connect`、`syncMountedVolumes`）必须调用 `stopRetryTimer(id:)`：仅取消 `retryTasks[id]` 与 `slowHealTasks[id]`、清零 `retryCount` 并将 `.retrying` 复位为 `.disconnected`，**严禁**篡改 `isActive`。
   - **`cancelRetry(id:)`** 通过 `setTargetActive(id:isActive: false)` 同步修改内存与持久化设置，严格保留给用户显式暂停自动重连、移除配置或手动断开（`disconnect` / Toggle 开关）。
2. **历史受损数据一次性自愈**：
   - `TaiChiSettings.loadActiveSMBMounts()` 通过持久化标记 `didHealSMBBug462a267IsActive` 对曾被误置为 `isActive = false` 的已配置 SMB 挂载执行一次性恢复。
3. **并发去重与失败前状态对账**：
   - `mountingIDs: Set<String>` 防止同一 SMB 目标并发重入 `NetFSMountURLAsync`（在触发 `NetAuthSysAgent` 自愈前须用单次移除标志提前移出自身，再校验是否仍有其他并发挂载）。
   - 挂载返回失败分支时，必须先调用 `refreshMountStates()` 重新对账；若确认目标已通过 `didMountNotification` 或 Finder 并发完成挂载（`state == .connected`），则重置超时计数并直接返回，不覆写状态。

---

## 3. URL 构造、归一化与 `/Volumes/<Share>-1` 去重

1. **安全 URL 构造（`makeSMBURL(from:)`）**：
   - 保留已存在的合法百分号编码避免双重转义，同时对包含未编码空格、中文路径、特殊密码字符、IPv6 `[host]` 及自定义端口的输入分段转义，供 `DiskMonitorManager` 与 `DiskMonitorTab` 共用。
2. **远端归一化与挂载点漂移收编（`normalizeSMBRemote(_:)`）**：
   - 统一剥离 `smb://`、`//`、用户信息、默认端口 `:445` 及末尾 `/`，主机名小写解码。
   - `resolveMountedSMBRemote(for:mountLines:)` 优先通过 `NetFSCopyURLForRemountingVolume`（并以 `/sbin/mount` 输出兜底）解析已挂载 SMB 卷的真实远端；当 macOS 生成 `/Volumes/<Share>-1` 后缀挂载点时，`syncMountedVolumes` 与 `handleMountEvent` 按归一化远端匹配并原地更新 `localPath`，避免重复创建挂载项。

---

## 4. 事件驱动重连调度与可观测性

1. **网络边沿防抖与休眠唤醒监听**：
   - `setupNetworkMonitor()` 基于 `NWPathMonitor` 检测 `becameAvailable` 边沿（含启动初始状态），防抖 `0.8s` 后触发 `refreshMountStates()` + `triggerAutoReconnect()`；断网时取消待执行防抖任务及 `slowHealTasks`，**严禁**清除 `isActive`。
   - `setupWorkspaceObserver()` 监听 `NSWorkspace.didWakeNotification`，延迟 `3.0s` 等待网卡就绪后刷新挂载并触发重连。
2. **首跳快速重连退避（`scheduleRetry(for:)`）**：
   - `maxRetries = 5`，采用 `(currentRetry == 0) ? 0.5 : (5.0 * pow(3.0, Double(currentRetry - 1)))`，退避序列为 `0.5s, 5s, 15s, 45s, 135s`。
3. **脱敏日志与权限声明**：
   - 使用 `os.Logger(subsystem: "com.kael.taichi", category: "DiskMonitor")` 输出关键事件（仅以 `privacy: .public` 记录 `id`、归一化远端、错误码与路径，不记录明文账号密码）。
   - `build_app.sh` 在生成的 `Info.plist` 中声明 `NSLocalNetworkUsageDescription`。

---

## 5. 两级故障自愈机制（`NetAuthSysAgent` 死锁恢复 + 300s 慢速巡检）

1. **`NetAuthSysAgent` 死锁自愈（`recoverNetAuthAgent()`）**：
   - **成因特征**：当 NAS/PVE 在 SMB `LsarOpenPolicy2` DCERPC 阶段卡死（如服务端 Swap 抖动导致 `smbd` 进入 `D` 状态），Apple `NetAuthSysAgent` 工作线程会无超时阻塞于 `dcethread_cond_wait` 并锁死主线程 `objc_sync_enter`，导致后续所有 `NetFSMountURLAsync` 在 `8.0s` 超时返回 `ETIMEDOUT (60)`，即使服务端恢复也无法自动解冻。
   - **触发条件（`shouldRecoverNetAuthAgent`）**：仅当 `isNetworkAvailable == true`、`mountingIDs` 无其他并发挂载、连续 `ETIMEDOUT (60)` 失败次数 `>= 2`、且距上次恢复超过冷却期 `120.0s` 时触发。任何一次挂载成功、`refreshMountStates()` 状态迁移为 `.connected` 或非超时错误（`!= ETIMEDOUT`）均将连续计数清零。
   - **执行守则**：触发前立即清零计数并记录时间戳防止重入；后台执行 `/usr/bin/pkill -9 -u <uid> -x NetAuthSysAgent` 让 `launchd` 拉起新实例，等待 `1.5s` 并调用 `refreshMountStates()`；并发中的后续 `connect()` 须等待 `netAuthRecoveryTask` 完成后再发起 XPC 请求。
2. **低功耗慢速后台巡检（`scheduleSlowHeal(for:)`）**：
   - 5 次快速指数退避耗尽后，通过 `transitionToSlowHeal(for:)` 将状态置为 `.disconnected`（`retryCount = 0`、保留 `isActive = true` 并在 UI 保持蓝色 `Mount` 按钮），仅发送一次暂停进入巡检的通知。
   - 只要 `isActive && isNetworkAvailable && state == .disconnected && !mountingIDs.contains(id)`，每 `300.0s` 发起一次静默 `connect(id: id, isRetry: false, isSlowHeal: true)`（强制 `allowUI: false` 且不弹失败通知）；切网恢复或系统唤醒时，`triggerAutoReconnect()` 自动取消慢巡检并升级回首跳 `0.5s` 快速退避。
