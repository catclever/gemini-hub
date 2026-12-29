---
title: QQ 音乐自动续期与真实听歌上报规范
description: QQ 音乐 qqmusic_key 自动续期缓存、PlayRecentlyWrite 真实上报与双平台 90s 统一触发规范
date: '2026-12-29'
domain: scrobble
---

已于 2026-12-29 实测验证并通过本地 `9503` 代理 (`qq_api_proxy.js`) + `web/custom_panel.js` 落地。

### 1. `qqmusic_key` 自动续期与持久化缓存（`qq_api_proxy.js`）
- **背景**：Cookie 中的 `psrf_access_token_expiresAt` 为刷新令牌有效期（~90 天），而真正鉴权用的 `qqmusic_key`（`Q_H_L_...`）约 72 小时（`259200s`）即过期，导致 PVE `9502` 与私有 `musicu.fcg` 返回 `301` / `1000`。
- **方案**：调用 `https://u.y.qq.com/cgi-bin/musicu.fcg` 的 `QQConnectLogin.LoginServer.QQLogin`（携带 `psrf_qqrefresh_token` / `psrf_qqopenid` / `psrf_qqaccess_token` / `psrf_qqunionid`, `loginMode: 1`），无需扫码即可签发新 `musickey` 并持久化到 `qq_auth_cache.json`（权限 `0600`）。
- **注入与兜底**：距到期 `< 6h` 自动单飞续期（失败冷却 60s），遇上游 `1000` / `301` 强制刷新并重试一次；透明注入所有 `9502` 代理转发、AG-1 歌单写操作与 `/scrobble` 请求。脱敏诊断入口：`GET/POST http://127.0.0.1:9503/qq/auth/status`（`?refresh=1` 可强制刷新）。

### 2. QQ 真实听歌上报通道（`9503` `/scrobble`）
- **主通道（云端「最近播放」）**：PC 私有通道 `POST https://u6.y.qq.com/cgi-bin/musicu.fcg`（`ct=19, cv=2276`, `Content-Type: application/x-www-form-urlencoded`, 经 `curl --noproxy '*'`），调用 `music.musicasset.PlayRecentlyWrite.ReportPlayRecentlyInfo`，参数 `{ data: [{ id: String(songId), lastTime: nowSec, listenCnt: 1, type: 2 }] }`，严格校验 `resp.code === 0 && inner.code === 0 && inner.data.ret === 0`；对应读取验证接口为 `PlayRecentlyRead.GetPlayRecentlyInfo`。
- **ID 反查**：仅传 `songmid` 时，自动经 PVE `9502 /song?songmid=...` 反查数字 `track_info.id`，失败回退 `u.y.qq.com` `CgiGetTrackInfo`。
- **辅助信标**：主写入成功后非阻塞发送 `GET https://stat6.y.qq.com/pc/fcgi-bin/cgi_music_webreport.fcg`（`Fplay_time`, `Fstart_time`, `Fsong_id`, `Fqq`, `Ftype=3`），状态记录于 `webReportStatus`；已知 `stat6 sdk.fcg` 缺 `_key` 返回 `-1005` 暂未启用。

### 3. 双平台统一上报时机（`web/custom_panel.js`）
- 网易云与 QQ 统一按 **`90s`（`min(floor(dur * 0.8), 90, floor(dur - 10))`，短歌 `<60s` 为 `70%`）或切歌时（≥ `45s`）** 触发；网易云在触发点合并连发 `startplay` + `1.5s` + `playend`（且 `playend` 的 `time` 保持传歌曲完整时长 `round(dur)` 以防风控丢弃）。
- 两平台共用 `localStorage['xiaoan_scrobble_queue']` 离线重试队列（`platform: 'qq' | 'netease'`，兼容旧项默认 `'netease'`）。
