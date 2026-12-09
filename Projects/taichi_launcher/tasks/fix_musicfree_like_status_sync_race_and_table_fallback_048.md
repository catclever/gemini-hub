---
id: fix_musicfree_like_status_sync_race_and_table_fallback_048
title: 修复 MusicFree 红心切歌竞态与歌单表格 DOM 兜底误匹配
status: completed
priority: medium
tags:
- bugfix
- musicfree
- media-observer
session: 1bd62f7b-6920-4281-92a4-42d24fcc45ca
---

# 修复 MusicFree 红心切歌竞态与歌单表格 DOM 兜底误匹配

## 变更概述
修复 MusicFree 红心状态切歌竞态、DOM 兜底误抓歌单行，以及点赞接口失败仍假成功的问题。

## 验证结论
1. **质量验证**：
   - `node --check /Users/kael/Library/Services/taichi/apps/fun.upup.musicfree/web/custom_panel.js && node --check /Users/kael/Library/Services/taichi/apps/fun.upup.musicfree/web/media_controls.js`：退出码 `0`。
   - `bash build_app.sh`（于 `/Users/kael/Projects/taichi_launcher`）：退出码 `0`（`Build complete! (5.98秒)`，`TaiChi.app: replacing existing signature`）。
2. **交付与运行态说明**：
   - 按 `kb/playbook.md` 规定未自动重启 `TaiChi` 与 `MusicFree`；需手动重启 `TaiChi.app` 与 `MusicFree` 后加载最新二进制与 `media_controls.js`/`custom_panel.js`。
   - 同时确认 `custom_panel.js` 内置 QQ 音乐 Cookie 当前返回 `result: 301 / 未登陆`，如需恢复 QQ 云端“我喜欢”识别需后续更新该 Cookie。

## 验证结论
- [x] 核心逻辑已实现并通过验证
