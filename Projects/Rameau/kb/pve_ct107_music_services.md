---
title: PVE CT 107 Music Services (LX / QQ / NetEase)
description: PVE CT 107 (172.16.51.7) internal music API stack endpoints (lxmusic-api:9510,
  qqmusic-api:9502, netease-api:9501) and operational caveats.
date: '2026-12-23'
---

## PVE Container 107 (`172.16.51.7`) Music Service Stack

Reachable directly over PVE internal LAN from `Antigravity` (`172.16.51.19`) without auth tokens:

| Service | Container | Base URL | Verified Endpoints |
| :--- | :--- | :--- | :--- |
| **LX Music API** | `lxmusic-api` (`sunuo/lx-music-api-server`) | `http://172.16.51.7:9510` | `GET /url?source=<tx\|wy\|kw\|kg\|mg>&songId=<id>&quality=<128k\|320k\|flac>`, `GET /info`, `GET /lyric` |
| **QQ Music API** | `qqmusic-api` | `http://172.16.51.7:9502` | `GET /search?key=<q>&pageSize=<n>` (returns `data.list[]` with `songmid`, `songname`, `singer[].name`, `albumname`, `interval`) |
| **NetEase API** | `netease-api` (`binaryify/netease_cloud_music_api`) | `http://172.16.51.7:9501` | `GET /cloudsearch?keywords=<q>&limit=<n>` (returns `result.songs[]` with `id`, `name`, `ar[].name`, `al.name`, `dt` in ms) |
| **Any-Listen Web** | `any-listen` | `http://172.16.51.7:9500` | Web UI container hosting the stack (`/opt/stacks/any-listen` in CT 107) |

### Operational Notes
- Signed audio URLs returned by `lxmusic-api /url` carry `canExpire: true` (`expireAt`); never cache raw signed URLs long-term — resolve freshly before downloading.
- YouTube search via `yt-dlp` (`ytsearchN:...`) also works from `Antigravity` as a fallback for Western/Japanese/live tracks; Bilibili search (`bilisearch`) returns HTTP 412 without cookies and is excluded as a default source.
- Never log or commit signed `vkey` URLs or `qq_cookie.txt`.
