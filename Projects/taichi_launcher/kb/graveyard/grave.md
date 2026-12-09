# Anti-Patterns Graveyard Index

- [media_control_anti_patterns.md](media_control_anti_patterns.md): 第三方媒体播控、mr_target 崩溃、按键模拟与显隐死锁防坑记录
- [状态栏歌词悬浮窗失焦隐身与切屏闪现防坑记录](menubar_lyric_space_deactivate_anti_patterns.md): 记录使用 NSPanel 作为状态栏歌词悬浮窗时，因 hidesOnDeactivate 默认 true、同级层级竞争及切屏焦点时序导致的失焦隐身与切屏闪现反模式。
- [禁止在 Ad-Hoc 签名的 TaiChi 进程内用原生 BSD/NW 局域网 Socket 预检拦截系统级 XPC 挂载](necp_adhoc_uuid_lan_socket_drop.md): macOS 15+/26 的 Local Network Privacy (NECP) 按 Mach-O LC_UUID 追踪无 Team ID 的 ad-hoc 签名应用；每次 build_app.sh 重编译都会生成新 LC_UUID，导致进程内直接向局域网 IP 发起的 TCP connect 在 0.000s 内被内核以 EHOSTUNREACH (errno 65, reason: NECP) 丢弃。SMB 挂载必须直接调用 NetFSMountURLAsync (kNAUIOptionNoUI) 走系统签名进程 NetAuthSysAgent XPC，严禁前置进程内 TCP 探针。
- [禁止向 .app 根目录复制未密封资源及原地覆盖可执行文件](bundle_root_unsealed_codesign_launch_162.md): 记录 build_app.sh 向 TaiChi.app 根目录复制 bundle 及原地覆盖二进制导致 codesign 失效和 Launchd 162 报错的防坑规范。
- [macOS 27 MenuBarAgent 下禁止使用 5000pt/10000pt 超宽菜单栏隔离条](macos27_menubar_5000pt_spacer_dropped.md): 记录 macOS 27 MenuBarAgent 会淘汰 5000pt 超宽 NSStatusItem 隔离条本身而保留左侧图标的防坑经验与屏幕自适应宽度规范。
- [macOS 27 灵动岛切屏闪现大白块与 NSPanel.isFloatingPanel 重置层级防坑记录](island_space_switch_white_flash_and_floating_level_reset.md): 记录 macOS 27 下灵动岛因 CGSAddWindowsToSpaces 双重 Space 挂载与大画布透明层回退导致切屏闪白块，以及 isFloatingPanel = true 重置 level 导致刘海下沉 33pt 的根因与修复规范。
- [macOS 27+ 多屏 NSSceneStatusItem 禁止挂载 NSTextField 子视图（92.5% CPU 自激死循环）](macos27_scene_status_item_nstextfield_replicant_loop.md): 记录 macOS 27+ 多屏模式下 NSSceneStatusItem.button 内挂载 NSTextField 引发 setAppearance -> _windowNeedsReplicantUpdate 自激 92.5% CPU 死循环的机理与禁止事项。
