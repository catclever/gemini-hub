---
title: PVE 深度配置与服务依赖图
description: PVE 宿主机硬件/路由/Docker/rclone/宿主备份脚本、9 个 LXC 全量挂载透传依赖矩阵及 2026-12-28 只读审计发现
date: '2026-12-28'
domain: infra
---

# PVE 深度配置与服务依赖图（2026-12-28 只读审计）

## 1. 硬件与存储底层
- **OS / PVE**: Debian 13.7 / `pve-manager/9.2.20` (kernel `7.0.14-19-pve`), hostname `pve.home`
- **CPU**: 11th Gen Intel Core i7-1165G7 (4C/8T) + Intel Iris Xe (`00:02.0`)
- **NIC / WiFi**: Intel I219-V (`nic0`, active) + Realtek RTL8852BE (`wlp88s0`, down)
- **NVMe (`nvme0n1`, 476.9G, Firebat FETE34-512G / MAP1202 DRAM-less)**:
  - `pve` VG: `475G` total, `16G` free
  - `root` 96G (20% used), `swap` 7.5G (641M used, prio `-1`), `data` thinpool 348.4G (`Data% 39.69`, `Meta% 1.77`)
- **zram**: `zram0` 2.3G swap (prio `100`，巡检时已占满 2.3G)
- **HDD (`sda1`, 931.5G, WDC WD10SPZX, ext4)**:
  - systemd mount `mnt-pve-hdd\x2dstorage.mount` → `/mnt/pve/hdd-storage` (408G used / 462G avail, 47%)
  - 关键子目录：`101_factory`, `aria2`, `CyberData`, `EagleVault`, `Games`, `hf_home`, `pve-backups`, `rclone_cache`, `SteamHeadlessV2_Home`, `tianyi` (rclone FUSE), `UploadCache`, `wandb`, `yike`

## 2. 网络、路由与防火墙
- **`vmbr0`**: `172.16.51.100/24`, gw `172.16.51.1`, `bridge-ports nic0`
- **宿主机静态路由** (`/etc/network/interfaces` `post-up`):
  - `100.64.0.0/10` → `172.16.51.254` (`Cyber-Door` / CT 100，Tailscale 网段)
  - `198.19.0.0/16` → `172.16.51.254` (`Cyber-Door` / CT 100，Fake-IP/透明代理网段)
- **宿主机 DNS** (`/etc/resolv.conf`): `8.8.8.8`, `114.114.114.114`
- **网关依赖拓扑**:
  - `gw = 172.16.51.254` (`Cyber-Door` 100): `101`, `105`, `107`, `109`
  - `gw = 172.16.51.6` (`mihomo` 106): `199` (rustdesk 模板)
  - `gw = 172.16.51.1` (主路由): `100`, `103`, `106`, `108`
  - **宿主机 Docker 代理** (`/etc/systemd/system/docker.service.d/http-proxy.conf`): 指向 `http://172.16.51.6:7890` (`mihomo` 106)
- **防火墙**: `pve-firewall` 为 `disabled/running`，无自定义 `.fw` 规则
- **权限**: `/etc/pve/user.cfg` 仅 `root@pam`（暂无 API Token 或子账号）

## 3. 宿主机自建服务与魔改项
- **Docker (宿主机直跑)**: `steam-headless-v2` (`josh5/steam-headless:2`, Up 4 days)
- **rclone 挂载** (`rclone-tianyi.service`): `alist:/天翼` → `/mnt/pve/hdd-storage/tianyi` (`--vfs-cache-mode writes`, `--vfs-cache-max-size 80G`, `--vfs-cache-max-age 72h`, cache 在 `rclone_cache/tianyi`)
- **宿主机桌面脚本** (`/root/desktop.sh`): 设置 `XDG_RUNTIME_DIR=/run/user/0`、`LIBVA_DRIVER_NAME=iHD` 并拉起 `sway`；另有 `/usr/local/bin/moonlight -> /opt/moonlight/AppRun`
- **月度宿主机配置备份**: root crontab `0 3 1 * * /root/host_backup.sh` 打包 `/etc/pve`, `/etc/network`, `/etc/systemd/system`, `/etc/hosts`, `/etc/fstab`, `/root`, `/usr/local/bin` 至 `/mnt/pve/hdd-storage/pve-backups/pve-host-YYYYMMDD_HHMM.tar.gz`（排除 `/root/.cache`）

## 4. 容器设备透传、挂载与依赖关系
| VMID | Name | 关键 Bind Mounts | 设备/特殊透传 | 备注 |
| :--- | :--- | :--- | :--- | :--- |
| `100` | `Cyber-Door` | 无 | `/dev/net/tun` (`c 10:200`) | `onboot=1`, `nameserver 119.29.29.29` |
| `101` | `PhotoFactory` | `CyberData/photos`, `101_factory`, `UploadCache` | `renderD128` + 宿主机 `rclone.conf` (ro) | stopped |
| `103` | `alist-bridge` | `CyberData`, `UploadCache` | 无 | `onboot=1`, live 37M RAM / 840M disk |
| `105` | `SpecterDesk` | `CyberData/books` → `/mnt/books` | `dev0: card0 (gid=44)`, `dev1: renderD128 (gid=104)` | stopped, `swap: 0` |
| `106` | `mihomo` | 无 | `/dev/net/tun` (`c 10:200`) | `onboot=1`, 宿主 Docker 依赖其 `:7890` |
| `107` | `DepotShip` | `aria2`, `wandb`, `CyberData/books` | `features: fuse=1,keyctl=1,nesting=1` | `onboot=1`, live 2.47G RAM / 39.53G disk |
| `108` | `Browser` | `tianyi`, `aria2`, `CyberData` → `/mnt/FB/*` | `renderD128` + `/run/user/0` → `/mnt/host_run` | **privileged**, stopped |
| `109` | `Antigravity` | 无 | `features: nesting=1` | `onboot=1`, live 402M RAM / 23.8G disk, `ip6=dhcp` |
| `199` | `rustdesk` | 无 | `renderD128` | `template: 1` (`base-199-disk-0`) |

> 全量 9 个容器均无 LXC 快照（仅 `current`）。

## 5. 2026-12-28 巡检发现的可优化点（只读观察，未做修改）
1. **`/root/host_backup.sh` 清理规则不匹配**：生成文件名为 `pve-host-$DATE.tar.gz`，但清理命令写成了 `find ... -name "pve-host-custom-*.tar.gz" -mtime +60 -delete`（前缀不一致且注释写 14 天、参数写 60 天），旧宿主备份不会被自动清理。
2. **CT 107 (`DepotShip`) 内存在 Docker cgroup OOM**：`2026-12-28 12:08:53` `docker-4c7ce249...scope` 触发 `CONSTRAINT_MEMCG` OOM，杀掉了 `uvicorn` 与 `python`（容器自身目前仅占 2.47G/8G，属于子 Docker 容器内存上限触发）。
3. **残留已删除容器 CT 110 备份**：`/mnt/pve/hdd-storage/pve-backups/dump/` 中仍有 2 份 `vzdump-lxc-110-2026_09_*` 归档（合计约 5.26 GiB），当前 9 个容器本身均有 `2026-11-29` 和 `2026-12-27` 两轮完整备份（总 `dump/` 约 77G）。
4. **thin LV 分配率虚高（未 fstrim）**：`vm-103-disk-0` LV `Data% 98.59%`（FS 实际 840M/1.9G）、`vm-106-disk-0` `91.12%`（FS 实际 1.05G/1.9G）、`vm-100-disk-0` `82.82%`（FS 实际 1.75G/2.88G），可按需对容器做 `pct fstrim`。
5. **配置小瑕疵**：CT 107 (`mp0`/`mp1`) 与 CT 108 (`mp0`/`mp1`/`mp2`) 存在双逗号 `,,backup=0`；`zram0` (2.3G) 当前已满、DM swap 用了 641M；`vzdump` 快照日志出现 `write access unavailable, skipping orphan cleanup`（只读快照挂载常见提示）。
6. **核心重启顺序**：宿主机重启后 `100`、`103`、`106`、`107` 随 `startall` 自动拉起，但 `109` (`Antigravity`) 是随后约 1 小时手动/另行启动（`6B2CAFAE` vs `6B2CBFC0`）——需留意 `onboot` 实际状态或启动依赖顺序。
