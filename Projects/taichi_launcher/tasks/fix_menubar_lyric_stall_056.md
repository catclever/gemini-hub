---
id: fix_menubar_lyric_stall_056
title: 修复菜单栏歌词卡在单句问题
status: in_review
priority: high
tags:
- island
- lyrics
- bugfix
session: conversation://f8e298cc-dd7a-4b20-ae90-580807a6b5c3
---

# 修复菜单栏歌词卡在单句问题

## 任务目标与背景
修复菜单栏歌词卡在单句、切到下一首才恢复的三个根因：\n1. MediaObserver.swift：duration <= 0 时 currentElapsedTime 停表，以及播放态收到不含 elapsedTime 的 playing: true diff 时未先结算进度导致时间倒拨。\n2. LyricManager.swift：带 bundleIdentifier 的推送缺少歌名/歌手校验（旧歌延迟推送覆盖新歌）、不带 bundleIdentifier 推送的标题严格匹配过脆弱，以及单行推送取消网易云兜底且污染 600s 缓存。\n3. MenuBarLyricManager.swift：补齐 duration 变化监听，并在离屏 CGImage 烘焙成功后再更新 currentFullLyric 以避免偶发失败后整句不重试。\n\n注意：保持 macOS 27+ NSSceneStatusItem 零子视图架构、8Hz 单次滚动与 0Hz 停住策略不变；打包后禁止自动 killall/open。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- [x] **代码修改与草稿合入**：已通过 `dev` 编写并由 `merger` 备份合入以下 3 个文件（已清理 `_fix_menubar_lyric_stall.swift` 草稿）：
  - `Sources/TaiChi/Island/MediaObserver.swift`（备份：`MediaObserver.swift.bak`）
  - `Sources/TaiChi/Island/LyricManager.swift`（备份：`LyricManager.swift.bak`）
  - `Sources/TaiChi/Island/MenuBarLyricManager.swift`（备份：`MenuBarLyricManager.swift.bak`）
- [x] **质量验证（实测）**：
  - 草稿语法校验：`swiftc -parse Sources/TaiChi/Island/MediaObserver_fix_menubar_lyric_stall.swift Sources/TaiChi/Island/LyricManager_fix_menubar_lyric_stall.swift Sources/TaiChi/Island/MenuBarLyricManager_fix_menubar_lyric_stall.swift` -> PASS（exit 0，`SYNTAX_OK`）。
  - 合入后编译与签名：`bash build_app.sh` -> PASS（`Build complete! (7.84秒)`，exit 0，3 个修改文件零新增告警；使用 `TaiChi Self-Signed (0A9703F17A35AA91FAE638B1D64DB9295FF5C9D2)` 完成由内向外重签并通过 `codesign --verify --deep --strict`）。
- [ ] **运行态验收**：未自动执行 `killall` / `open`（遵循 `IRON_RULES.md`），待公主手动重启 `TaiChi.app` 后观察验证。

## v2 实证排查与修复补充（MusicFree 现场抓包定位）
- **实时证据**：
  1. 通过 MusicFree CDP (`http://127.0.0.1:9223`) 实测歌词行 DOM 只有 `data-lyric-index="46"`，不存在 `dataset.time`；旧版 `~/Library/Services/taichi/apps/fun.upup.musicfree/web/lyrics_push.js` 每句固定推送 `[00:00.00] 歌词` 且不带 `bundleIdentifier`，累积 2 句后取消网易云完整时间轴歌词并因 `Set` 去重吞掉副歌重复句，导致卡在最后一句。
  2. 通过 `mediaremote-adapter.pl get` 实测 `timestamp: "2026-12-31T08:14:35Z"` 存在，而 `MediaObserver` 未解析 `timestamp`，导致快照回填将进度锚点重置为 `now`。
- [x] **代码合入与外部脚本更新**：
  - `~/Library/Services/taichi/apps/fun.upup.musicfree/web/lyrics_push.js`（备份：`lyrics_push.bak.js`）：改用真实时间（`.l-*-time-current` / `localStorage['player.currentProgress']`），携带 `bundleIdentifier: 'fun.upup.musicfree'` 与 `liveLine: true`，按 `title|lyricIndex|lyricText` 去重并防抖 150ms。
  - `Sources/TaiChi/Island/LyricManager.swift`（备份：`LyricManager.swift.bak`）：新增 `hasSyncedTimestamps`（至少 2 个不同时间戳），`liveLine` 或单行零时间戳推送绝不入 `pushedCache`、绝不覆盖已同步歌词、绝不取消网易云兜底；提取共享 `parseLrcLines` 支持多时间戳副歌行和 `[mm:ss]`。
  - `Sources/TaiChi/Island/MediaObserver.swift`（备份：`MediaObserver.swift.bak`）：解码 ISO-8601 `timestamp` 作为 `elapsedTime` 锚点，并在同歌名 `artist` 由空补全时重查歌词。
  - `Sources/TaiChi/ServerManager.swift`（备份：`ServerManager.swift.bak`）：`handleLyricsPush` 透传 `liveLine`。
- [x] **质量验证（实测）**：
  - `node --input-type=module --check < lyrics_push.js` -> PASS（`JS_OK`）。
  - `swiftc -parse`（3 份 v2 草稿）-> PASS（exit 0，`SYNTAX_OK`）。
  - `bash build_app.sh` -> PASS（`Build complete! (5.13秒)`，使用 `TaiChi Self-Signed (0A9703F17A35AA91FAE638B1D64DB9295FF5C9D2)` 完成签名并通过 `codesign --verify --deep --strict`）。
- [ ] **运行态验收**：待殿下重启 `TaiChi.app`（及按需重启/刷新 MusicFree 以加载新版 `lyrics_push.js`）后验证。
