# Knowledge Base Index

- [hover_logic_design.md](hover_logic_design.md): Hover 逻辑与显隐机制设计
- [macos_space_transition_gotchas.md](macos_space_transition_gotchas.md): macOS 切屏 (Space Transition) 与焦点管理陷阱及解决方案
- [macOS 状态栏歌词与桌面灵动岛功耗深度优化规范](power_optimization_architecture.md): 完善功耗深度优化架构规范，补充灵动岛 .drawingGroup() 120fps RenderBox 风暴陷阱与纯 CALayer CABasicAnimation 规范、状态栏 8Hz 均衡裁剪策略及 Cyber 红心状态竞态防抹除与按需拉取机制。
- [mediaremote_playback_and_bundle_gotchas.md](mediaremote_playback_and_bundle_gotchas.md): macOS MediaRemote 通信协议、第三方应用精准播控、全生命周期窗口唤醒与 SwiftPM 6.3 资源 Bundle 解析架构规范
- [multiscreen_wallpaper_mapping_gotchas.md](multiscreen_wallpaper_mapping_gotchas.md): macOS 多显示器壁纸目标匹配机制、静默降级陷阱及屏幕拓扑同步规范
- [状态栏歌词悬浮窗全生命周期与跨Space架构规范](menubar_lyric_space_and_overlay_specification.md): macOS 状态栏歌词悬浮穿透窗全生命周期管理、失焦保活、Space 跨屏同步与全屏辅助规范。
- [TaiChi GitHub Actions 云端自动构建与 DMG 发布架构](github_actions_ci_cd_release_architecture.md): 记录 TaiChi 基于 GitHub Actions (macos-latest) 实现的自动打包流水线与 DMG/ZIP 产物发布标准
- [SMB 原生 NetFS 静默挂载、状态机守恒与唤醒自动重连架构规范](smb_netfs_mount_and_reconnect_specification.md): 规范 DiskMonitorManager 基于 NetFSMountURLAsync (NetAuthSysAgent XPC + kNAUIOptionNoUI) 的静默 Keychain 挂载与按需 UI 回退、stopRetryTimer/cancelRetry 状态机分离、/Volumes/<Share>-1 远端归一化去重、网络/休眠唤醒重连机制及 NetAuthSysAgent 死锁恢复 + 300s 慢速巡检两级自愈架构。
- [macOS 27+ NSSceneStatusItem 状态栏歌词架构与多屏零子视图规范](macos27_scene_status_item_lyrics_architecture.md): 更新 macOS 27+ NSSceneStatusItem 状态栏歌词规范，记录 8Hz (0.125s/2.5pt, 20pt/s) 单次滚动到最右边即停住 (hasFinishedCurrentLyricScroll) 的 0Hz 节能逻辑与 advanceScroll 防错拍保护。
- [macOS 27+ 非刘海屏原生菜单栏极简收起器与刘海屏让位架构规范](menubar_collapser_non_notched_architecture.md): 记录 macOS 27 MenuBarAgent / MenuBarOverflowComponent 在非刘海屏不收起的原因、Thaw 3.0.0-alpha.15 系统替身冲突机制，以及 TaiChi 纯原生双 NSStatusItem 收起与刘海屏自动让位架构。
- [macOS 27 菜单栏前景应用宽度自适应与原生 « 点击联动规范](macos27_menubar_overflow_ax_sync.md): 记录通过 AX 测量前景应用菜单宽度与检测点击系统原生 « 自动消除空白隔离条的架构规范。
- [MusicFree 红心状态同步防误匹配与切歌竞态规范](musicfree_like_status_sync_guards.md): 记录 MusicFree 红心同步的播放器作用域限定、__xiaoanUpdateSongState 切歌清状态与接口失败防假成功约束。
- [TaiChi 本地自签代码签名与权限持久化规范](self_signed_codesign_architecture.md): 记录 TaiChi 本地自签代码签名脚本 scripts/setup_self_sign.sh、build_app.sh 证书自动探测/CI回退机制、由内向外签名顺序及 TCC/NECP 能力边界。

## island

- [灵动岛多应用播控会话池与收起态双图标交互规范](island_multi_app_session_architecture.md): 记录灵动岛多应用播控 MediaSession 状态池、可控能力分级、歌词/红心隔离与收起态左右图标（左键统一播停、左侧右键唤醒、右侧右键弹列表）交互规范
