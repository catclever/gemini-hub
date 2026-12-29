---
title: 网易云 clientlog eapi 听歌上报与前端采集规范
description: 网易云 clientlog.music.163.com eapi (os=osx) 双阶段真实听歌上报协议与前端采集重构规范
date: '2026-12-29'
domain: scrobble
---

已于 2026-12-29 实测验证并通过本地 `9503` 代理 (`qq_api_proxy.js`) + `web/custom_panel.js` 落地。

### 1. 服务端协议（`qq_api_proxy.js` `/netease/scrobble`）
- **根因**：PVE `9501` 部署的旧版 `NeteaseCloudMusicApi v4.27.0` `/scrobble` 走老 `weapi/feedback/weblog`，即使补齐真实 `sourceid`、完整 `time` 和 `os=pc`，网易云仍返回 `200 { code: 200, data: "success" }` 并静默丢弃，不写入最近播放、听歌排行和年度报告。
- **有效方案**：本地 `127.0.0.1:9503/netease/scrobble` 直连 `https://clientlog.music.163.com/eapi/feedback/weblog`（离线/离开内网亦可用）：
  - **加密**：AES-128-ECB（key `e82ckenh8dichen8`），明文 `${apiUrl}-36cd479b6b5-${json}-36cd479b6b5-${md5}`，大写 Hex 作为 `params` 提交（`e_r: false`）。
  - **身份指纹**：Cookie 与 `header` JSON 中显式携带 `os=osx`、`appver=3.1.10.5100`、`osver=15.5`、`channel=netease`、`MUSIC_U`、`__csrf`、`deviceId`。
  - **双阶段上报**：
    1. `action: 'startplay'`（播满 5s）→ 实时写入 `/record/recent/song`（「最近播放」）。
    2. `action: 'play'` + `end: 'playend'` + 接近真实时长 `time`（秒）→ 计入 `/user/record`（「周榜」）、`listenSongs`（「累计听歌数」）、年度报告及实时首页推荐算法。
  - **严禁假成功**：透传真实上游状态 `{ ok, code, action, id, data }`，网络异常返回 HTTP 502。

### 2. 前端采集与可靠性（`web/custom_panel.js`）
- **精准元数据**：优先读取 `localStorage['player.currentMusic']` 获取 `id`/`platform`/`duration`，兼容迷你模式与隐藏播放栏；仅在 `#/musicsheet/<platform>/<id>` 或 `#/album/<platform>/<id>` hash 中提取上下文 `sourceId`（缺省回退用户红心歌单 `149857133`）。
- **复合切歌键**：以 `platform:(id || title|artist)` 判定切歌，避免同名曲漏触发。
- **进度采集**：优先读取 `<audio>` 元素 `currentTime`/`duration`；降级仅查询 `.l-fullscreen-player__progress .l-fullscreen-player__time`、`.l-player-bar__time`、`.play-bar__time` 并统一使用 `.textContent`（禁止 `.innerText` 与泛选择器 `[class*="time"]`），支持 `hh:mm:ss`。
- **完整场景覆盖**：动态阈值（长歌/短歌 <60s/未知时长）、切歌补报、单曲循环复位，仅在 `res.ok && data.ok === true && data.code === 200` 后置位并弹 Toast。
- **离线重试队列**：失败记录持久化到 `localStorage['xiaoan_scrobble_queue']`（上限 100 条、60s 去重、7 天/10 次重试淘汰），每 60s 低频回放 1 条（`startplay` 与 `play` 间隔 1.5s）。

### 3. 实测验证结果（2026-12-29）
- 用户播放《Zeit der Sommernächte》(`437915847`)，`listenSongs` `41697` → `41698` (+1)，最近播放第 1 条与周榜 `playCount: 1` 均实时落账；此前测试《放鹤亭》(`3327171722`) 后几分钟内网易云首页即产生实时推荐响应。
