---
id: cyber_notch_context_menu_and_queue_remove_052
title: 刘海右侧图标 Cyber 右键菜单与播放列表移出功能
status: completed
priority: high
tags:
- cyber
- island
- menubar-lyrics
- musicfree
session: conversation://38fe1cf2-7445-47f6-a140-f2e532cda7ae
---

# 刘海右侧图标 Cyber 右键菜单与播放列表移出功能

## 任务目标与背景
在刘海播放条右侧应用图标上支持右键弹出 Cyber 模式专属原生 NSMenu（通过 CDP 按需调用 window.__taichiGetContextMenu / window.__taichiInvokeContextMenuAction），同步在 MusicFree 注入脚本与菜单栏歌词播控弹窗（MenuBarPlayerView）中新增“从播放列表中移出”（removeFromQueue）与红心喜欢支持。

涉及变更：
1. TaiChi Swift 侧：
   - ServerManager.swift：findBestPageTarget 优先命中 main_window；新增 fetchCyberContextMenu(appId:isPlaying:)（顺带扫描 CDP targets 判断 isMinimode）与 invokeCyberContextMenuAction(appId:action:)；新增 hasActiveCyberMediaHandler 辅助查询。
   - MediaObserver.swift：sendTargetedCommand 新增 commandId 7 -> "removeFromQueue"（仅 Cyber 模式）；新增 isRemoveFromQueueSupported()。
   - IslandStateModel.swift / IslandManager.swift / IslandView.swift：新增 isContextMenuOpen 锁防菜单弹出期间自动收起/误展开；右侧播放应用图标增加支持右键+acceptsFirstMouse+hitTest 坐标转换的交互层，右键仅在当前应用处于 activeInjectedApps 时弹出原生 NSMenu（支持子菜单、勾选态、分隔线、快捷键、activateApp）。
   - MenuBarLyricManager.swift：MenuBarPlayerView 在支持 removeFromQueue 时显示“从播放列表移出”按钮（text.badge.minus），并动态适配弹窗宽度。
2. MusicFree Cyber 注入脚本（~/Library/Services/taichi/apps/fun.upup.musicfree/web/）：
   - 新增 context_menu.js 暴露 window.__taichiGetContextMenu、window.__taichiInvokeContextMenuAction、window.__xiaoanRemoveCurrentFromQueue。
   - 更新 media_controls.js 注册 removeFromQueue handler，更新 main.js 激活 context_menu 模块，更新 worker/index.js 支持热重注时补挂载 context_menu。

参考知识库：kb/mediaremote_playback_and_bundle_gotchas.md, kb/musicfree_like_status_sync_guards.md, kb/power_optimization_architecture.md, kb/hover_logic_design.md

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量与功能验证**：
  - `dev` 影子构建 `swift build` 退出码 `0`（clean `16.33s`，增量 `2.50s`，0 errors，新增代码 0 warnings）。
  - MusicFree 4 个 Cyber 注入脚本（`web/context_menu.js`、`web/media_controls.js`、`web/main.js`、`worker/index.js`）经 `node` `vm.Script` 语法校验全部 `SYNTAX_OK`（退出码 `0`）。
  - `bash build_app.sh` 退出码 `0`（`Build complete! 13.94s`，已使用 `TaiChi Self-Signed` 完成由内向外自签名）。
- **交付与环境流向**：
  - 本地应用产物：`/Users/kael/Projects/taichi_launcher/TaiChi.app`（遵循铁律未自动强杀/重启进程，待用户手动重启验收）。
  - 本地注入脚本：`/Users/kael/Library/Services/taichi/apps/fun.upup.musicfree/`（原文件已备份至 `/tmp/musicfree_cyber_backup_052/`）。

### 验收微调记录
- [MenuBarLyricManager.swift](file:///Users/kael/Projects/taichi_launcher/Sources/TaiChi/Island/MenuBarLyricManager.swift)：按用户反馈将状态栏歌词播控的移出按钮图标由 `text.badge.minus` 更换为 `minus.circle`，字号缩小为 `13.5pt` `.medium` + `.secondary` 色调（保留 `22x22` 点击热区），弹窗宽度微调为 `264pt`。
- 增量打包验证：`bash build_app.sh` 退出码 `0`（`Build complete! 2.43s`，自签名通过）。
