---
id: tv_cast_sway_polish_autostart_011
title: 优化 tv-cast 投屏与 Sway 待机界面并开启 tty1 开机自启
status: completed
priority: medium
tags:
- docker
- sway
- autostart
- polish
session: conversation://31ac6a8d-2738-4346-b7d1-b43dbdc63fbe
---

# 优化 tv-cast 投屏与 Sway 待机界面并开启 tty1 开机自启

## 变更概述
完成 tv-cast 与 Sway 电视待机桌面的生产化联调、界面升级与开机自启配置：
1. 修复 PVE Debian 13 Docker AppArmor 拦截 Unix Socket（--security-opt apparmor=unconfined）；
2. 修复 UxPlay waylandsink + -fs 闪断与 glimagesink 黑帧，改为 waylandsink + Sway for_window 自动全屏防息屏 + 断开日志触发 0.3s 自动关窗热重置；
3. 禁用 Sway swayidle（移除 600s 息屏与 3600s swaymsg exit）；
4. 重写 tv_standby.sh 为 Python 单缓冲零闪烁待机界面（7 行超大数字时钟 + 日期 + 较小绿色状态 + 底部极暗 2 个按键提示，去掉 :8006）；
5. 配置 getty@tty1 自动登录 + /root/.profile 仅限 tty1 安全拉起 /root/desktop.sh，并实测重启 getty@tty1 完整走通开机自启链路。

## 验证结论
- 开机自启实测：`systemctl restart getty@tty1.service` 后 4 秒内自动拉起 Sway (`tty1`)、`tv_standby.sh` (`workspace tv`, `visible: true`) 与 `tv-cast`（自动检测新 Wayland socket 并重启重绑）。
- 无休眠验证：`ps aux` 确认已无 `swayidle` 进程。
- 投屏协议验证：AirPlay `PVE-TV` 已在宿主机实机镜像投屏验证通过；DLNA 已收到小米安卓 15 手机 (`172.16.51.162`) 自动请求 `/description.xml` & `/dlna/AVTransport.xml` (`200 OK`)。
- 备份留存：`config.bak-20261229`、`swaybridge.sh.bak-20261229`、`.profile.bak-20261229`。
- 知识库已同步更新至 `kb/tv_cast_sway.md` 及防坑墓园索引。

## 验证结论
- [x] 核心逻辑已实现并通过验证
