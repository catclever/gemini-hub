---
id: pve_config_deep_audit_002
title: 完成 PVE 全量配置只读深度审计
status: completed
priority: medium
tags:
- audit
- infra
- read-only
session: conversation://6265424f-dbbe-40f9-94eb-172cc5bb1afa
---

# 完成 PVE 全量配置只读深度审计

## 变更概述
对 PVE (172.16.51.100) 完成全面只读配置审计：采集硬件/PCI/LVM、网络路由/防火墙、宿主机 Docker/rclone/systemd/crontab、全量 9 个 LXC 挂载透传依赖与实时资源、备份历史及近期报错，沉淀至 kb/pve_deep_config.md。

## 验证结论
- [x] 核心逻辑已实现并通过验证

## 验证结论
- **质量与功能验证**：
  - 通过两次只读 SSH 采集（`ssh -o BatchMode=yes -o ConnectTimeout=5 pve bash -s`）完成全量审计，两次均退出码 `0`
  - 已核对：硬件/LVM (`pve-data` Data `39.69%` / Meta `1.77%`)、`interfaces` 静态路由、宿主机 `steam-headless-v2` 与 `rclone-tianyi.service`、`/root/host_backup.sh`、`pvesh get /nodes/pve/lxc` 实时资源与 9 个容器全量 `pct config`、20 份 `.tar.zst` 归档清单及近 2 天 `journalctl -p err`
  - 发现 5 项具体可优化点：`host_backup.sh` 清理前缀不匹配、CT 107 内 Docker cgroup OOM (`2026-12-28 12:08:53`)、已删 CT 110 残留备份 ~5.26 GiB、`103/106/100` thin LV 未 `fstrim`、`mp*` 双逗号小瑕疵
- **交付与环境流向**：
  - 零宿主机写入（纯只读）；已新增 `/Users/kael/.gemini/Projects/PVE/kb/pve_deep_config.md` 并同步 `kb/knowledge.md`
