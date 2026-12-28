---
title: PVE 常用运维 Playbook
description: PVE SSH 按需直连只读巡检、常规启停快照与变更前备份标准命令模板
date: '2026-12-28'
domain: ops
---

# PVE 常用运维 Playbook

> 所有远程操作默认通过 `ssh -o BatchMode=yes -o ConnectTimeout=5 pve "<cmd>"` 按需直连执行。

## 只读巡检（安全，随时可执行）
```bash
# 宿主机健康与资源
ssh -o BatchMode=yes -o ConnectTimeout=5 pve "pveversion; uptime; free -h; df -h / /mnt/pve/hdd-storage"

# 容器与虚拟机状态
ssh -o BatchMode=yes -o ConnectTimeout=5 pve "qm list; pct list"

# 存储与备份配置/历史
ssh -o BatchMode=yes -o ConnectTimeout=5 pve "pvesm status; cat /etc/pve/jobs.cfg; ls -lht /mnt/pve/hdd-storage/pve-backups/dump | head -n 15"

# 单个 CT 配置与资源
ssh -o BatchMode=yes -o ConnectTimeout=5 pve "pct config <VMID>"

# 最近 PVE 任务日志 / 系统日志
ssh -o BatchMode=yes -o ConnectTimeout=5 pve "tail -n 30 /var/log/pve/tasks/index; journalctl -p err -n 30 --no-pager"
```

## 常规变更（需确认后执行）
```bash
# 启停 / 重启 LXC
ssh -o BatchMode=yes -o ConnectTimeout=5 pve "pct start <VMID>"
ssh -o BatchMode=yes -o ConnectTimeout=5 pve "pct shutdown <VMID>"
ssh -o BatchMode=yes -o ConnectTimeout=5 pve "pct reboot <VMID>"

# 创建快照（变更前建议）
ssh -o BatchMode=yes -o ConnectTimeout=5 pve "pct snapshot <VMID> <snapname> --description '<reason>'"

# 手动触发单容器备份
ssh -o BatchMode=yes -o ConnectTimeout=5 pve "vzdump <VMID> --storage PVE-Backups --mode snapshot --compress zstd"
```

## 高危变更前配置备份
```bash
# 备份网络与 PVE 关键配置到 /root/cfg-backup-<date>
ssh -o BatchMode=yes -o ConnectTimeout=5 pve "mkdir -p /root/cfg-backup-$(date +%F) && cp -a /etc/network/interfaces /etc/pve/storage.cfg /etc/pve/jobs.cfg /root/cfg-backup-$(date +%F)/"
```
