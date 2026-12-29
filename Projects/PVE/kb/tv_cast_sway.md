---
title: tv-cast 投屏播放器与 Sway 待机桌面
description: PVE 宿主机 tv-cast 投屏容器、GTK4 混排待机界面与 tty1 开机自启最终生产配置
date: '2026-12-29'
domain: infra
---

# PVE 宿主机 tv-cast 投屏播放器与 Sway 待机桌面（最终生产版 · 2026-12-29）

## 1. 架构总览
- **宿主机目录**: `/opt/tv-cast/`（`Dockerfile`, `entrypoint.sh`, `docker-compose.yml`, `config/`）
- **镜像 / 容器**: `local/tv-cast:latest` (935 MB, Debian Trixie slim) / `tv-cast`
- **按需与独立策略**:
  - `tv-cast` 与 `steam-headless-v2` **均为 `RestartPolicy=no`**，相互完全独立、**互不关停**
  - `tv-cast` 随 Sway 启动自动拉起；`steam-headless-v2` 保持停止释放内存，按需在调度台输 `steam` / `steam_stop` 启停
- **容器运行时关键参数**:
  - `--network host`（运行时清空 `http_proxy`/`https_proxy`，避免局域网投屏绕代理）
  - `--security-opt apparmor=unconfined`（**关键**：PVE Debian 13 默认 Docker AppArmor 会拦截容器内 Wayland / Avahi / mpv IPC Unix Socket）
  - 设备透传：`--device /dev/dri/renderD128`（`LIBVA_DRIVER_NAME=iHD`）、`--device /dev/snd`、`--group-add 29/44/104`
  - 挂载：`/run/user/0`（Wayland socket）、`/var/run/avahi-daemon/socket`、`/var/run/dbus/system_bus_socket`、`/opt/tv-cast/config:/config`

## 2. 投屏组件与实测验证
- **AirPlay (`UxPlay 1.71.1`)**:
  - 命令：`stdbuf -oL -eL uxplay -n PVE-TV -nh -vs waylandsink -as alsasink -nofreeze -reset 3 -nohold`
  - 全屏由 Sway `for_window [app_id="uxplay"] fullscreen enable, inhibit_idle open` 接管；`entrypoint.sh` 通过命名管道监听 `raop_rtp_mirror->running is no longer true`，客户端断开后 0.3s 自动关闭渲染窗口并热重置 `uxplay`。
- **DLNA (`Macast 0.65.post1` + `mpv 0.40.0`)**:
  - 无头 `pystray` stub + `mpv`（Wayland + `hwdec=vaapi` + Sway `for_window [app_id="mpv"] fullscreen enable, inhibit_idle open`），监听 SSDP `:1900` + HTTP `:1068`。
- **HDMI 音频**:
  - 容器内 ALSA `dmix` 直出 `hw:1,3`（`card 1: HDA Intel PCH, device 3: HDMI 0 [Mi TV]`）。

## 3. Sway 桌面集成、原生 GTK4 待机界面与开机自启
- **待机画面 (`/root/.config/sway/tv_standby.py`，依赖 `gir1.2-gtk-4.0`)**:
  - 原生 Wayland GTK4 + CSS 双缓冲无闪烁窗口（`title="PVE-TV Standby"`，`workspace tv`，不锁 `fullscreen`）
  - 排版与字体：时间 `136px` 轻盈无衬线矢量大字；日期与英文星期（`2026-12-29  Tuesday`）`36px`、绿色状态 `20px`、底部双按键提示（`Mod+0 调度台 · Ctrl+Alt+F2 控制台`）`13px` 均使用等宽字体（`DejaVu Sans Mono / Noto Sans Mono CJK SC`）
- **调度脚本与配置**:
  - `/root/.config/sway/swaybridge_cast.sh`：自动探测最新 `SWAYSOCK`、Sway 重启自动重绑 `tv-cast`、通过 Sway tree 匹配 `"name": "PVE-TV Standby"` 防止重复拉起
  - `/root/.config/sway/swaybridge.sh`（备份 `swaybridge.sh.bak-20261229`）：无参数默认进 `workspace tv` + 拉起 `tv-cast`，调度台隐入 `workspace 0`；新增 `cast` / `cast_stop` / `steam` / `steam_stop`
  - `/root/.config/sway/config`（备份 `config.bak-20261229`）：已禁用 `swayidle`（不再自动息屏/退出），新增 `uxplay`/`mpv` 自动全屏防息屏规则
- **开机自启（仅限 `tty1`）**:
  - `/etc/systemd/system/getty@tty1.service.d/autologin.conf`（`After=docker.service avahi-daemon.service`）+ `/root/.profile`（备份 `.profile.bak-20261229`）仅在 `/dev/tty1` 拉起 `/root/desktop.sh`（不加 `exec`，手动 `swaymsg exit` 干净退回命令行）

## 4. 后续演进方向
- 媒体库（如 Jellyfin）部署在独立 LXC，宿主机 `tv-cast` 保持瘦客户端定位，按需追加 `Jellyfin MPV Shim` 或大屏客户端。
