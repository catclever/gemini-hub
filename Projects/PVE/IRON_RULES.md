# PVE Project Ironclad Rules

## [Global]
- **Project-Environment**: `Local`（本地运维控制入口，不向 PVE 宿主机做 Mutagen 代码同步）
- **Workspace**: `/Users/kael/Library/Services/PVE`（纯入口工作区，暂不启用本地 Git）
- **Remote Target**: `ssh pve`（`172.16.51.100`，`root`，已验证免密直连；按需短连接执行，无需额外长连接保活配置）
- **PVE-Test-Dir**: `None`
- **Theme-Color**: `#9A4300` (Proxmox 铁锈工业橙 / Rust Orange)
- **Backup Policy**: 依赖 PVE 原生 `vzdump`（每周日 01:00 全量 snapshot+zstd 至 `PVE-Backups`，详见 `kb/pve_topology.md`），不依赖本地 Git。

## [Main Agent]
- **操作分级红线**：
  1. **只读巡检（可直接执行）**：`pveversion`、`uptime`、`free -h`、`pvesm status`、`qm list`、`pct list`、`pct config`、`ip -br addr`、`cat /etc/pve/jobs.cfg`、`journalctl`、`pvesh get` 等零副作用查询。
  2. **常规变更（先确认再执行）**：启停/重启/快照 CT 或 VM、调整非关键配置、拉取日志归档；优先委托 `ops` 或经用户确认后执行。
  3. **高危/不可逆操作（显式确认 + 先备份配置）**：销毁 CT/VM（`pct destroy` / `qm destroy`）、修改 `/etc/network/interfaces` 或 `/etc/pve/storage.cfg`、内核/PVE 大版本升级、宿主机重启、删除备份文件。
- **元数据路径**：所有知识库、任务看板与设计记录集中存放于 `~/.gemini/Projects/PVE/`，严禁污染 `/Users/kael/Library/Services/PVE` 或宿主机 `/etc/pve`。

## [Dev Agent]
- 如后续在 `/Users/kael/Library/Services/PVE` 中新增运维脚本，优先保证幂等性、支持 `--dry-run` 或只读默认模式，且不得硬编码密码或 API Token。

## [Ops Agent]
- 远程执行统一使用 `ssh -o BatchMode=yes -o ConnectTimeout=5 pve "<cmd>"`（非幂等/变更命令执行前必须先核对目标 VMID、存储空间与备份状态）。
- 禁止在未确认的情况下动 `100 (Cyber-Door)`、`106 (mihomo)`、`109 (Antigravity)` 等常驻核心基础设施容器（`100` 与 `106` 承担内网网关/代理角色，`109` 为远程算力节点）。
