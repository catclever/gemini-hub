---
id: pve_monthly_lxc_fstrim_cron_009
title: 配置运行中 LXC 容器每月自动 pct fstrim 定时任务
status: completed
priority: low
tags:
- cron
- storage
- fstrim
session: conversation://6265424f-dbbe-40f9-94eb-172cc5bb1afa
---

# 配置运行中 LXC 容器每月自动 pct fstrim 定时任务

## 变更概述
在 PVE 宿主机新增每月 1 号 04:00 自动执行运行中 LXC 容器在线 pct fstrim 的脚本 (/root/pve_lxc_fstrim.sh) 与定时任务 (/etc/cron.d/pve-lxc-fstrim)，带 flock 防重入与日志记录 (/var/log/pve-lxc-fstrim.log)。

## 验证结论
- [x] 核心逻辑已实现并通过验证

## 验证结论
- **质量与功能验证**：
  - `bash -n /root/pve_lxc_fstrim.sh` → 退出码 `0`
  - 目标检测验证：`pct list | awk 'NR>1 && $2=="running"{print $1, $3}' | sort -n` → 正确识别 `100 Cyber-Door`, `103 alist-bridge`, `106 mihomo`, `107 DepotShip`, `109 Antigravity`（跳过已停容器与 `199` 模板）
- **交付与环境流向**：
  - 已部署 `/root/pve_lxc_fstrim.sh`（`750`）与 `/etc/cron.d/pve-lxc-fstrim`（`644`，`0 4 1 * *`）；日志写入 `/var/log/pve-lxc-fstrim.log`
