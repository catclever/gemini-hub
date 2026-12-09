---
title: 禁止在 Ad-Hoc 签名的 TaiChi 进程内用原生 BSD/NW 局域网 Socket 预检拦截系统级 XPC 挂载
description: 'macOS 15+/26 的 Local Network Privacy (NECP) 按 Mach-O LC_UUID 追踪无 Team
  ID 的 ad-hoc 签名应用；每次 build_app.sh 重编译都会生成新 LC_UUID，导致进程内直接向局域网 IP 发起的 TCP connect
  在 0.000s 内被内核以 EHOSTUNREACH (errno 65, reason: NECP) 丢弃。SMB 挂载必须直接调用 NetFSMountURLAsync
  (kNAUIOptionNoUI) 走系统签名进程 NetAuthSysAgent XPC，严禁前置进程内 TCP 探针。'
date: '2026-11-15'
---

## 现象与日志特征

在 macOS 15+ / 26 上运行 `build_app.sh`（使用 `codesign --force --deep --sign -` 做 ad-hoc 签名）后，即使局域网 SMB 端口完全可达（`nc -G 2 -z -v 172.16.51.100 445` 成功）且系统设置中已授予 Local Network 权限，`TaiChi` 进程内直接向局域网 IP 发起的原生 BSD Socket / `NWConnection` 仍会在 0ms 内失败。

典型统一日志签名：
- `kernel: tcp drop outgoing [<local>:...<-><lan_ip>:445] interface: en0 ... process: TaiChi:<pid> t_state: SYN_SENT so_error: 0 reason: NECP`
- `kernel: tcp connect outgoing: ... process: TaiChi:<pid> ... Duration: 0.000 sec ... error: 65 (EHOSTUNREACH)`
- `nehelper: No team ID found for (bundleID: com.kael.taichi, name: TaiChi)` / `UUID cache hit for com.kael.taichi`

## 根因机制

1. `build_app.sh` 无商业开发者证书，使用 ad-hoc 签名（无 Team ID）。
2. macOS Local Network Privacy（`nehelper` + XNU 内核 `NECP`）对无 Team ID 的 ad-hoc 应用改按 Mach-O `LC_UUID` 跟踪授权状态。
3. 每次重新编译都会生成全新的 `LC_UUID`，而 `nehelper` 缓存的仍然是旧版 `LC_UUID`，导致内核 `NECP` 直接在 `SYN_SENT` 阶段以 `errno = 65 (EHOSTUNREACH)` 拦截并丢弃 `TaiChi` 进程内发出的所有局域网 TCP 包。
4. 当 SMB 挂载逻辑（如 `DiskMonitorManager.connect()`）将进程内 TCP 探针（`isHostReachable` / `probeTCPReachability`）作为前置门控时，挂载请求会被错误拦截，永远无法调用 `NetFSMountURLAsync`。

## 正确工程架构（已验证方案）

1. **严禁** 在 ad-hoc 签名的 `TaiChi` 进程内用原生 BSD `connect()` / `NWConnection` 局域网探针拦截系统级 XPC 服务调用。
2. **直接调用 `NetFSMountURLAsync`**：`NetFS` 通过 XPC 交由系统签名的 `/System/Library/CoreServices/NetAuthAgent.app/Contents/MacOS/NetAuthSysAgent` 发起连接与挂载，完全不受宿主 App `LC_UUID` 变更导致的 `NECP` 拦截影响。
3. **无弹窗静默挂载与按需鉴权回退**：
   - 首轮（包括手动点击与自动重连）均先传 `kNAUIOptionNoUI`（在 `NetAuthSysAgent` 内部关闭 Keychain UI 交互，使用现有 `login.keychain-db` 凭证静默登录；若主机离线则安静返回错误，不弹系统错误框）。
   - 仅在人工主动触发（`!isRetry`）且返回明确认证/权限错误码（`EAUTH` 80 / `ENEEDAUTH` 81 / `EACCES` 13 / `-5045` / `-5046` / `-5997` / `-5999` / `-6004` / `-25308`）时，才回退调用一次 `kNAUIOptionAllowUI`。
4. 在 `Info.plist` 中声明 `NSLocalNetworkUsageDescription` 并通过 `os.Logger` 输出可观测日志（脱敏不记录明文凭证）。
