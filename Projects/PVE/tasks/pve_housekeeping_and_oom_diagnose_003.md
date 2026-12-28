---
id: pve_housekeeping_and_oom_diagnose_003
title: PVE 例行清理、配置规范化与 OOM 定位
status: completed
priority: medium
tags:
- maintenance
- cleanup
- backup
session: conversation://6265424f-dbbe-40f9-94eb-172cc5bb1afa
---

# PVE 例行清理、配置规范化与 OOM 定位

## 变更概述
修复 /root/host_backup.sh 旧备份清理文件名不匹配 Bug；清理已删除 CT 110 残留 vzdump 归档（~5.26 GiB）；规范化 CT 107/108 mp* 配置双逗号语法（变更前已备份至 /root/cfg-backup-2026-12-28/）；并定位 12:08 OOM 目标为 CT 107 内 rameau-api（512 MiB 上限偏紧）。

## 验证结论
- [x] 核心逻辑已实现并通过验证

## 验证结论
- **质量与功能验证**：
  - `bash -n /root/host_backup.sh` → 退出码 `0`；`diff -u` 确认仅修改注释 `14 天 -> 60 天` 及通配符 `pve-host-custom-*.tar.gz -> pve-host-*.tar.gz`
  - `rm -fv` 删除 6 个 `vzdump-lxc-110-*` 残留文件 → 验证 `*-110-*` 数量为 `0`，`/mnt/pve/hdd-storage` 可用空间 `462G -> 467G`（已用 `408G -> 403G`）
  - `pct config 107` / `pct config 108` → `mp0~mp2` 已无双逗号，且 `CT 107` 运行态未受中断
  - `CT 107` OOM 定位确认：`rameau-api`（`uvicorn rameau.main:app`）`MemLimit=512 MiB`，`2026-12-28 12:25:33 +08` 重建后当前仍占 `365.9 MiB / 512 MiB (71.47%)`
- **交付与环境流向**：
  - 变更前原文件均已备份至宿主机 `/root/cfg-backup-2026-12-28/`（`host_backup.sh`, `107.conf`, `108.conf`）
