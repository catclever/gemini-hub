---
title: PVE 115 异地备份方案
description: PVE vzdump 与宿主配置经 AList WebDAV 自动同步至 115 网盘 (Repository/pve-backups)
  及 30/65 天自动清理方案
date: '2026-12-28'
domain: ops
---

# PVE 115 异地备份方案（已部署）

- **脚本**: `/root/pve_backup_to_115.sh`（支持 `--dry-run`，日志 `/var/log/pve-backup-115.log`，锁 `/var/lock/pve-backup-115.lock`）
- **定时任务**: `/etc/cron.d/pve-backup-115` — **每周日 `03:30`** 执行（避开周日 `01:00` `vzdump` 及每月 1 号 `03:00` `host_backup.sh`）
- **目标路径**: `alist:115/Repository/pve-backups/`（经 `CT 103` AList WebDAV `http://172.16.51.13:5244/dav`）
  - `dump/`：`vzdump-*.tar.zst` / `.notes` / `.log`，`--max-age 30d` 上传 + `--min-age 30d` 自动清理（保留约 4 周）
  - `host/`：`pve-host-*.tar.gz`，`--max-age 65d` 上传 + `--min-age 65d` 自动清理（保留约 2–3 份月备）
- **防坑参数**:
  - `flock -n` 防重入 + `pgrep -x vzdump` 检测备份完成
  - `--transfers 1 --checkers 2 --timeout 30m --ignore-existing`（防止 AList WebDAV 并发流式上传 10G–16G 大文件超时或因时间戳误差重复上传）
  - 使用 `--filter` 而非 `--include`/`--exclude`
- **注意**: 首次全量同步尚未手动触发（当前待同步约 `70.9 GiB`），会在下周日 `03:30` 自动执行，也可按需手动后台触发 `nohup /root/pve_backup_to_115.sh >/dev/null 2>&1 &`。
