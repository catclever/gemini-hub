---
title: MusicFree 红心状态同步防误匹配与切歌竞态规范
description: 记录 MusicFree 红心同步的播放器作用域限定、__xiaoanUpdateSongState 切歌清状态与接口失败防假成功约束。
date: '2026-12-04'
---

# MusicFree 红心状态同步防误匹配与切歌竞态规范

## 1. DOM 降级选择器作用域铁律
- `MediaObserver.syncLikeStatusIfNeeded()` 与 MusicFree 注入脚本 `web/media_controls.js` 的 DOM 红心兜底查询**必须严格限定在播放器容器内**（`.l-fullscreen-player`、`.l-player-bar`）。
- 若在其他未知 Web 播放器使用通用选择器兜底，也必须排除 `.song-table, table, [role="grid"], [role="table"]`；禁止直接全局 `document.querySelector('[aria-label*="喜欢"], .favorite-btn')`，否则在 `xiaoanGlobalState.isLiked === null`（切歌解析窗口或未登录/不支持音源）时会命中歌单表格第一行。

## 2. 切歌竞态与标题一致性守卫
- `custom_panel.js` 通过 `window.xiaoanGlobalState = { isLiked, title }` 绑定当前状态所属歌名，并暴露 `window.__xiaoanUpdateSongState()`。
- `media_controls.js` 的轮询推送与 `MediaObserver` 的 CDP 同步脚本在读取 `xiaoanGlobalState` 前，均必须先调用 `window.__xiaoanUpdateSongState?.()` 清理上一首歌残留状态，并校验 `xiaoanGlobalState.title === domTitle`。
- `resolveSongId()` 与 `togglePanel()` 异步查远端前必须捕获 `resolvedTitle`，返回时若已切歌直接丢弃。

## 3. 远端操作失败防假成功
- `custom_panel.js` 的 `handleLike()` 必须检查 `res.ok` 与平台成功码（NetEase `code === 200 || code === 0`，QQ `result === 100`）；遇到 `301 / 未登陆` 等错误时直接报错返回，严禁写入 `xiaoanGlobalState.isLiked` 或内存 `myFavSet`。
