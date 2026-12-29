---
id: tv_cast_sway_deploy_010
title: 部署 PVE 宿主机 tv-cast 投屏容器与 Sway 默认待机桌面
status: completed
priority: medium
tags:
- docker
- sway
- media
- casting
session: conversation://31ac6a8d-2738-4346-b7d1-b43dbdc63fbe
---

# 部署 PVE 宿主机 tv-cast 投屏容器与 Sway 默认待机桌面

## 变更概述
在 PVE 宿主机构建并部署轻量级 tv-cast Docker 容器（local/tv-cast:latest，Debian Trixie + UxPlay 1.71 + mpv 0.40 + Intel VA-API iHD + headless Macast DLNA + ALSA dmix 输出至 Mi TV HDMI 0），将 steam-headless-v2 与 tv-cast 均设为 restart=no 按需独立启停（并停止 steam-headless-v2 释放内存至 2.9 GiB 可用），新增 tv_standby.sh 极简待机时钟桌面并接入 swaybridge.sh 默认启动流程（保留原文件备份 swaybridge.sh.bak-20261229）。

## 验证结论
- 镜像构建：`docker build --pull=false --network=host -t local/tv-cast:latest /opt/tv-cast` 成功（59s，935MB，清华源直连绕开代理 502）。
- 音频与硬件：`aplay -l` 确认 `card 1, device 3: HDMI 0 [Mi TV]`；容器通过 `--device /dev/dri/renderD128` 与 `/dev/snd`、`--group-add 29/44/104`、host 网络、宿主机 `/var/run/avahi-daemon/socket` 透传。
- 运行验证：`docker start tv-cast` 正常启动并打印 `Waiting for Wayland socket in /run/user/0...`；`tv-cast` 与 `steam-headless-v2` 均为 `RestartPolicy=no`、`Status=exited`。
- 脚本验证：`bash -n /root/.config/sway/tv_standby.sh && bash -n /root/.config/sway/swaybridge.sh` 返回 `SYNTAX_OK`。
- 内存状态：停止 `steam-headless-v2` 后可用内存从 `2.4 GiB` 升至 `2.9 GiB`，Swap 从 `2.6 GiB` 降至 `1.9 GiB`。
- 后续待用户按需决定：是否开启 tty1 开机自动拉起 `/root/desktop.sh`，以及是否在电视实际拉起 Sway 后做 iPhone/Mac/小米实机投屏联调。

## 验证结论
- [x] 核心逻辑已实现并通过验证
