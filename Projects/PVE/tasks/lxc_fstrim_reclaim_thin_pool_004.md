---
id: lxc_fstrim_reclaim_thin_pool_004
title: 执行 CT 100/103/106 在线 pct fstrim 回收空间
status: completed
priority: low
tags:
- maintenance
- storage
- fstrim
session: conversation://6265424f-dbbe-40f9-94eb-172cc5bb1afa
---

# 执行 CT 100/103/106 在线 pct fstrim 回收空间

## 变更概述
对 CT 100 (Cyber-Door)、CT 103 (alist-bridge)、CT 106 (mihomo) 执行在线 pct fstrim，回收未释放的 LVM-thin 空间并记录前后分配率。

## 验证结论
- [x] 核心逻辑已实现并通过验证

## 验证结论
- **质量与功能验证**：
  - `pct fstrim 100` → trimmed `1.1 GiB`（`vm-100-disk-0` `Data%`: `82.82% -> 62.23%`）
  - `pct fstrim 103` → trimmed `1.1 GiB`（`vm-103-disk-0` `Data%`: `98.59% -> 45.78%`）
  - `pct fstrim 106` → trimmed `852.2 MiB`（`vm-106-disk-0` `Data%`: `91.12% -> 59.29%`）
  - `pve/data` thinpool `Data%`: `39.69% -> 39.03%`（`Meta%`: `1.77% -> 1.78%`）
- **交付与环境流向**：
  - 在线执行，零停机、零容器重启；同时已核查 `alist:115` 顶层目录正常可访问（未发现 PVE 备份专用顶层目录）
