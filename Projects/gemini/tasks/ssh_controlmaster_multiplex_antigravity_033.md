---
id: ssh_controlmaster_multiplex_antigravity_033
title: Enable SSH ControlMaster multiplexing for Antigravity PVE host
status: completed
priority: medium
tags:
- ssh
- pve
- watchdog
- performance
session: 4778236a-e850-40dd-b2f9-7741935d4210
---

# Enable SSH ControlMaster multiplexing for Antigravity PVE host

## 变更概述
Enable OpenSSH connection multiplexing for the Antigravity PVE host so watchdog 15s polls, scp deploys and ad-hoc ssh share one TCP/auth session.

## 实施
- 备份 `~/.ssh/config` -> `~/.ssh/config.bak.20261117`
- 新建 `~/.ssh/cm/`（700）
- `Host Antigravity` 增加：`ControlMaster auto` / `ControlPath ~/.ssh/cm/%C` / `ControlPersist 10m` / `ServerAliveInterval 15` / `ServerAliveCountMax 3`

## 验证结论
1. 质量验证：
   - `ssh -G Antigravity` 生效：controlmaster auto, controlpersist 600, serveraliveinterval 15
   - `ssh -O check Antigravity` -> `Master running (pid=53807)`
   - 首次连接 0.521s（建立 master），随后 5 次复用合计 0.356s（约 70ms/次）
   - `lsof` 确认：剩余 7 条直连全部为 mutagen-agent 同步会话（1h 前建立的长连接，正常基线），其余流量走 `[mux]` 主连接
2. 交付追踪：本机 `~/.ssh/config` 已修改，无 git 仓库。

## 验证结论
- [x] 核心逻辑已实现并通过验证
