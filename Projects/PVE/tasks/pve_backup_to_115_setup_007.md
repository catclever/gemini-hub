---
id: pve_backup_to_115_setup_007
title: 配置 PVE 备份每周自动同步至 115 与定期清理
status: completed
priority: medium
tags:
- backup
- '115'
- rclone
- cron
session: conversation://6265424f-dbbe-40f9-94eb-172cc5bb1afa
---

# 配置 PVE 备份每周自动同步至 115 与定期清理

## 变更概述
创建 /root/pve_backup_to_115.sh 及 /etc/cron.d/pve-backup-115（每周日 03:30），经 AList WebDAV 将 PVE vzdump 与宿主配置备份同步至 alist:115/Repository/pve-backups/，并分别按 30 天 / 65 天自动清理；已完成 WebDAV 写删探针与 --dry-run 校验。

## 验证结论
- [x] 核心逻辑已实现并通过验证

## 验证结论
- **质量与功能验证**：
  - WebDAV 探针写入/列举/删除 `alist:115/Repository/pve-backups/.probe.txt` → 退出码 `0`，输出 `43 .probe.txt`、`PROBE OK`
  - `bash -n /root/pve_backup_to_115.sh` → 退出码 `0`
  - `/root/pve_backup_to_115.sh --dry-run` → 退出码 `0`，零 `ERROR`；精准筛选 `dump/` 30 天内归档 `70.886 GiB`、`host/` 65 天内归档 `79.196 MiB`（跳过 8–10 月旧宿主备份）
- **交付与环境流向**：
  - 已部署 `/root/pve_backup_to_115.sh`（`750`）与 `/etc/cron.d/pve-backup-115`（`30 3 * * 0`）；尚未触发首次全量上传（待下周日自动跑或用户确认手动触发）
