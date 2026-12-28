---
title: PVE 宿主机拓扑与容器清单
description: PVE 宿主机 (172.16.51.100) 版本、硬件资源、存储池、9 个 LXC 容器清单与 vzdump 定时备份策略基线
date: '2026-12-28'
domain: infra
---

# PVE 宿主机拓扑与容器清单（2026-12-28 巡检快照）

## 1. 宿主机概览
- **SSH 入口**: `ssh pve` (`172.16.51.100`, `root`, 已免密直连)
- **版本**: `pve-manager/9.2.20/49318c671b82f31e` (kernel `7.0.14-19-pve`)
- **CPU / 内存**: 8 cores / 7.5 GiB RAM（巡检时已用 4.7 GiB，可用 2.8 GiB）+ 9.8 GiB Swap（已用 2.9 GiB）
- **网络**: `vmbr0` (`172.16.51.100/24`, 上联 `nic0`)；`wlp88s0` down；`docker0` down (`172.17.0.1/16`)
- **ZFS**: 无 zpool

## 2. 存储池 (`/etc/pve/storage.cfg`)
| Name | Type | Path / Pool | Content | 用量（巡检时） |
| :--- | :--- | :--- | :--- | :--- |
| `local` | `dir` | `/var/lib/vz` | `iso,import,vztmpl,backup` | ~18.4% (93.9 GiB total) |
| `local-lvm` | `lvmthin` | `pve/data` | `images,rootdir` | ~39.7% (348.4 GiB total) |
| `hdd-storage` | `dir` | `/mnt/pve/hdd-storage` (`is_mountpoint 1`) | `snippets,rootdir,images,iso,backup,vztmpl` | ~44.5% (915.8 GiB total) |
| `PVE-Backups` | `dir` | `/mnt/pve/hdd-storage/pve-backups` | `backup` (`keep-all=1`) | ~44.5% (与 `hdd-storage` 同盘) |

> **注意**：`PVE-Backups` 位于 `hdd-storage` 同一挂载盘子目录下，与系统盘 (`local` / `local-lvm`) 分离，但并非独立于 `hdd-storage` 的第二块物理备份盘。

## 3. LXC 容器清单（无 QEMU VM）
| VMID | Name | Status | IP / GW | vCPU / Mem / Disk | OnBoot | 备注 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `100` | `Cyber-Door` | running | `172.16.51.254/24` → `.1` | 1C / 512M / 3G | yes | unprivileged；内网网关节点（被 101/105/107/109 用作 GW） |
| `101` | `PhotoFactory` | stopped | `172.16.51.101/24` → `.254` | 4C / 4096M / 128G | no | unprivileged |
| `103` | `alist-bridge` | running | `172.16.51.13/24` → `.1` | 1C / 512M / 2G | yes | unprivileged |
| `105` | `SpecterDesk` | stopped | `172.16.51.51/24` → `.254` | 4C / 8192M / 128G | no | unprivileged；swap 0 |
| `106` | `mihomo` | running | `172.16.51.6/24` → `.1` | 1C / 512M / 2G | yes | unprivileged；代理网关（被 199 用作 GW） |
| `107` | `DepotShip` | running | `172.16.51.7/24` → `.254` | 6C / 8192M / 80G | yes | unprivileged；内存上限超配于宿主机 7.5G |
| `108` | `Browser` | stopped | `172.16.51.8/24` → `.1` | 4C / 4096M / 15G | no | **privileged**；透传 1165G7 核显 DRM 及 Wayland socket |
| `109` | `Antigravity` | running | `172.16.51.19/24` → `.254` | 4C / 4096M / 64G | yes | unprivileged；Remote/PVE Agent 算力节点 (`ip6=dhcp`) |
| `199` | `rustdesk` | stopped | `172.16.51.99/24` → `.6` | 2C / 2048M / 128G | no | unprivileged；`base-199-disk-0`（模板盘） |

## 4. 备份任务 (`/etc/pve/jobs.cfg`)
- **Job**: `vzdump: backup-34560669-edb5`（已启用）
- **调度**: 每周日 `01:00` (`sun 01:00`)，全量 (`all 1`)，`mode snapshot`，`compress zstd`
- **目标**: `PVE-Backups` (`/mnt/pve/hdd-storage/pve-backups`)
- **保留策略**: `keep-weekly=1,keep-monthly=1`
