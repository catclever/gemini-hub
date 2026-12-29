---
id: qq_scrobble_and_key_autorefresh_005
title: 实现 QQ 音乐 qqmusic_key 自动续期与真实听歌上报
status: completed
priority: high
tags:
- qq
- scrobble
- auth-refresh
- proxy
session: conversation://b0a10de9-3f42-41e6-a63e-f915f129f05e
---

# 实现 QQ 音乐 qqmusic_key 自动续期与真实听歌上报

## 任务目标与背景
为 QQ 音乐打通自动续期与真实听歌上报闭环：
1. qq_api_proxy.js (9503)：
   - 新增 qqmusic_key 自动续期与缓存（通过 QQConnectLogin.LoginServer.QQLogin 使用 psrf_qqrefresh_token / psrf_qqopenid / psrf_qqaccess_token 续期，缓存到内存及本地 qq_auth_cache.json；在距到期 < 6h 或遇 upstream 1000/301 时自动刷新并防并发去重；自动将新鲜 qqmusic_key/qm_keyst 注入所有 9502 代理转发、AG-1 歌单写操作及上报请求）。
   - 升级 /scrobble 路由（替换原空壳日志）：解析数字 songId（如仅传 mid 则通过 PVE /song?songmid=... 反查数字 track_info.id），通过 PC 私有通道调用 u6.y.qq.com music.musicasset.PlayRecentlyWrite.ReportPlayRecentlyInfo（写入官方云端「最近播放」与 playCount），并同步发送 stat6.y.qq.com/pc/fcgi-bin/cgi_music_webreport.fcg 播放时长信标（可选/非阻塞，避免误伤主判定）；透传真实 { ok, code, ret, songid, songmid, time, webReportStatus }。
   - 新增 /qq/auth/status 只读诊断路由（脱敏输出，不泄露 key 原文）便于验证续期状态。
2. web/custom_panel.js：
   - QQ 音乐 scrobble 使用严格校验（res.ok && data.ok === true && data.code === 200），支持数字 songid（缺失时传 mid 由 9503 反查），接入双阶段/阈值触发、切歌补报、单曲循环复位，失败时入离线重试队列。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量验证
- **沙箱单测（复用 dev 报告）**：`node -c qq_api_proxy_task_005.js && node --input-type=module -c < custom_panel_task_005.js && node .../test_qq_scrobble_task_005.mjs` -> 退出码 `0`，**17/17 项通过，0 失败**（覆盖 token 缓存命中/提前6h续期/并发单飞/失败冷却/`code:1000` 自动重试/脱敏状态接口/`songlist/add` 重试/QQ `/scrobble` 校验与 `CgiGetTrackInfo` 回退/网易云非回归/`custom_panel` 严格校验与双平台离线队列）。
- **实网端到端验证（`verify_qq_e2e.mjs`）**：退出码 `0`，6/6 项全部通过：
  - `POST /qq/auth/status?refresh=1`：`200 { ok: true, hasCache: true, keyPrefix: "Q_H_L_63k3...", keyExpiresInSec: 259200 }`（脱敏），生成 `qq_auth_cache.json` 权限 **`0600`**。
  - 携带**旧过期 Cookie** 请求 `9503 /user/detail?id=234785556` → 自动注入新 Key，PVE `9502` 返回 **`result: 100, nick: "未见沧海"`**。
  - `POST /scrobble`（`id: "invalid"`）→ `400 { ok: false }`。
  - `POST /scrobble`（仅传 `songmid: "003hnnAw4cqzyW"`）→ 自动反查数字 `songid: 255422`，返回 `200 { ok: true, result: 100, code: 0, ret: 0, webReportStatus: 200 }`，`PlayRecentlyRead` 实时确认《明天会更好》`cnt` **`2` → `3`（`+1`）**。
  - `POST /netease/scrobble`（非法参数）非回归返回 `400`。

### 2. 交付追踪
- 已备份原文件为 `qq_api_proxy.bak_pre005.js` 与 `web/custom_panel.bak_pre005.js`，部署新版并重启 `fun.upup.musicfree.qqproxy` LaunchAgent；待用户重启 MusicFree 实测 QQ 听歌验收。

## 用户实测验收与双平台阈值统一（2026-12-29 14:15）
- **QQ 实播验收**：用户实际播完《心中的日月》（`0010pO163d2ozK`）后，`qq_proxy.log` 自动反查数字 `songid=105905408` 并写入 `[Xiaoan][QQScrobble] ... ok=true, code=0, ret=0, stat6=200`；QQ 云端 `PlayRecentlyRead` 第 1 条实时出现《心中的日月》（`cnt=1`, `2026/12/29 14:09:01`）。
- **双平台触发时机统一**：修改 `web/custom_panel.js` 将网易云与 QQ 上报阈值统一为 `min(floor(dur * 0.8), 90, floor(dur - 10))`（常规长歌 90s / 短歌 70% / 切歌 ≥45s 补报），网易云 `startplay` 也合并到 90s / 切歌时与 `playend` 间隔 1.5s 连发，同时网易云 `time` 保持传完整时长 `round(dur)` 以规避风控静默丢弃。
- **验证**：`node --input-type=module -c < web/custom_panel.js` 与 `__xiaoanScrobbleTestHooks` 实测通过：`237s→90s`（网易云报 `237s` / QQ 报 `90s`）、`90s→72s`、`40s→28s`、`0s→90s`。
