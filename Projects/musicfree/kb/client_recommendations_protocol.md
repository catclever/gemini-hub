---
title: 网易云与 QQ 客户端级推荐歌单协议规范
description: 网易云 /homepage/block/page 雷达推荐与 QQ musicu.fcg (ct=11) 客户端推荐流接入规范
date: '2026-12-29'
domain: recommendations
---

无需在 PVE 上挂桌面真客户端即可直接拉取两家客户端级个性化推荐流，已落地至 `netease_pve.js` (`v1.1.0`) 和 `qq_pve.js` (`v1.1.0`)。

### 1. 网易云音乐（PVE `9501`）
- **避开泛推荐池**：原 `/personalized` 返回大众公池；改用并行调用 `/homepage/block/page`（`refresh=true`）+ `/recommend/resource`：
  - `HOMEPAGE_BLOCK_MGC_PLAYLIST`：个人雷达全家桶（私人/时光/华语私人/乐迷/会员/宝藏/新歌雷达）。
  - `HOMEPAGE_BLOCK_PLAYLIST_RCMD`：首页个性化推荐歌单。
  - `HOMEPAGE_BLOCK_STYLE_RCMD`：猜你喜欢的风格好歌，封装为虚拟歌单 `special_style_rcmd`。
  - `/personal_fm`：封装为虚拟歌单 `special_personal_fm`（需兼容 `album`/`artists`/`duration` 字段，与标准 `al`/`ar`/`dt` 并存）。
- **防 `apicache` 碰撞**：并发/快速连发请求时，仅靠 `Date.now()` 毫秒时间戳可能碰撞导致不同歌单返回相同缓存，须使用 `${Date.now()}_${++reqSeq}` 唯一时间戳。

### 2. QQ 音乐（直连 `u.y.qq.com/cgi-bin/musicu.fcg`）
- **绕开停更库与 Web 端阉割**：`jsososo/QQMusicApi` (`/songlist/list?category=10000000` 及 `/recommend/playlist/u`) 为泛/旧池；直连 `musicu.fcg` 若用网页端 `ct=24` 仅返回 1 个区块。
- **客户端标识 `ct=11` / `cv=13020508`**：携带现有 Cookie 与 `authst`（`qm_keyst`/`qqmusic_key`），免签名即可调用 `music.recommend.RecommendFeed.get_recommend_feed`（`dir0` + `dir1`）：
  - **AI 歌单与个性化歌单货架**（`jumptype === 10014`，排除 `6970758534`）：用 `music.srfDissInfo.aiDissInfo.uniform_get_Dissinfo` 直接拉取完整 50 首曲目（失败再回退 `/songlist`）。
  - **单曲推荐流货架**（`jumptype === 10046`，需过滤 `>= 3` 首以剔除单条播客/杂项入口，并跳过标题含 `节目`/`直播`/`排行榜`/`有声`/`广播剧`/`专辑` 的货架）：封装为虚拟歌单 `special_qq_feed_*`，点开时调用 `music.trackInfo.UniformRuleCtrl.CgiGetTrackInfo` 批量补全可播 `songmid`。
- 备注：`每日30首` (`6970758534`) 在 QQ 侧接口本身仍偏老旧，主要依赖上述 AI 歌单与虚拟单曲流获得高精准度推荐。
