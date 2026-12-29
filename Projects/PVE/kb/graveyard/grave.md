# The Graveyard (Negative Knowledge Index)

- **[Pitfall]** PVE Debian 13 默认 Docker AppArmor 会拦截容器内 Wayland/Avahi/mpv IPC Unix Socket，需加 --security-opt apparmor=unconfined *(来源: [tv-cast AppArmor Unix Socket 修复记录](../tv_cast_apparmor_fix.md))*
- **[Pitfall]** UxPlay 1.71 在 waylandsink 下加 -fs 会触发 gst_wl_window_ensure_fullscreen 闪断，应改由 Sway for_window 控制全屏 *(来源: [tv-cast 投屏播放器与 Sway 待机桌面](../tv_cast_sway.md))*
- **[Pitfall]** 容器内 Intel vah264dec + glimagesink 易出现黑帧，应使用 waylandsink + Sway for_window 全屏 *(来源: [tv-cast 投屏播放器与 Sway 待机桌面](../tv_cast_sway.md))*
- **[Pitfall]** UxPlay + waylandsink 断开镜像后默认保留最后一帧窗口，需监听 raop_rtp_mirror->running is no longer true 热重置 uxplay 关闭窗口 *(来源: [tv-cast 投屏播放器与 Sway 待机桌面](../tv_cast_sway.md))*
- **[Pitfall]** swaymsg exec 后若跟带 -- 的程序参数必须写 swaymsg -- exec，否则参数会被 swaymsg 吞掉 *(来源: [tv-cast 投屏播放器与 Sway 待机桌面](../tv_cast_sway.md))*
- **[Pitfall]** Sway 重启后 wayland-* socket 会重建，swaybridge_cast.sh 需按 mtime 检测并 docker restart tv-cast 重绑 *(来源: [tv-cast 投屏播放器与 Sway 待机桌面](../tv_cast_sway.md))*
- **[Pitfall]** 待机脚本若锁 fullscreen enable 会盖住同 workspace 新弹出的投屏窗口，且循环内 clear 会导致屏幕闪烁 *(来源: [tv-cast 投屏播放器与 Sway 待机桌面](../tv_cast_sway.md))*
