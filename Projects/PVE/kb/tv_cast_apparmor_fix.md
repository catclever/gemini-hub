---
title: tv-cast AppArmor Unix Socket 修复记录
description: 记录 PVE Docker 默认 AppArmor 拦截 tv-cast Unix Socket 的根因与修复方案
date: '2026-12-29'
domain: infra
---

# PVE Debian 13 Docker AppArmor 拦截容器内 Unix Socket（已修复）

- **现象**: `tv-cast` 启动后同时出现 3 个报错：`avahi-browse` 报 `Access denied`（UxPlay 报 `No DNS-SD Server found`）、`Macast MPVRenderer` 报 `[Errno 13] Permission denied`（连接 `/tmp/macast_mpvsocket*`）、`UxPlay` GStreamer Wayland sink 报 `gst_poll_get_read_gpollfd: assertion 'set != NULL' failed`。
- **根因**: PVE (Debian 13) 的默认 Docker AppArmor 配置拦截容器内对 Unix Socket 的连接（包括宿主机 `/var/run/avahi-daemon/socket`、`/run/user/0/wayland-*` 以及容器自身 `/tmp` 下的 IPC socket）。
- **修复**: 为 `tv-cast` 添加 `--security-opt apparmor=unconfined`（同步写入 `/opt/tv-cast/docker-compose.yml`）。
- **验证**: 重建启动后，`avahi-browse -r -t _raop._tcp` 在 `vmbr0` 正常广播 `681DEF2AFF15@PVE-TV`，`Macast` SSDP `:1900` / HTTP `:1068` 与 `mpv` IPC 连接正常（无任何 Permission denied）。
- **附加修复**: 将 `swaybridge.sh` 中带嵌套引号的 `cast()` 拆分为独立脚本 `/root/.config/sway/swaybridge_cast.sh`，自动探测 `SWAYSOCK` 并全屏拉起 `tv_standby.sh`（`workspace tv`）。
