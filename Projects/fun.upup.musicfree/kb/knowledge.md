# MusicFree Project Knowledge Base

## UI & DOM Interaction
- **Text Retrieval**: Always use `textContent` instead of `innerText` when extracting text from the MusicFree player DOM (e.g., track title, artist, source badge). This prevents empty strings when the elements are hidden behind custom panels.
- **React Fiber Property Inspection**: In playlist and album detail views, playlist metadata is stored on the title/header fiber under `memoizedProps.musicSheet` (for sheets) or `memoizedProps.album` (for albums). Detail see [CDP Direct Debugging & Architecture](file:///Users/kael/.gemini/Projects/fun.upup.musicfree/kb/cdp_direct_debugging.md).
- **MusicFree URL Hash Routing**: URL hashes follow `#/musicsheet/<platform>/<id>` and `#/album/<platform>/<id>`. Avoid naive `/sheet/` substring matching.

## CDP Direct Debugging SOP
- **Automated Zero-Copy Debugging**: MusicFree listens on CDP port `9222` (while Antigravity IDE listens on `9224`). Always verify via `lsof -iTCP -sTCP:LISTEN -n -P | grep -E "MusicFree|922"` and use CDP `Runtime.evaluate` to inspect live React state autonomously without burdening the user with manual console copying. See [CDP Direct Debugging](file:///Users/kael/.gemini/Projects/fun.upup.musicfree/kb/cdp_direct_debugging.md).

## QQ Music API (Proxy)
- **Playlist ID**: When fetching playlist details via the proxy (`/songlist?id=...`), always prioritize `dissid` over `tid` or `dirid`, as modern QQ API versions may omit `tid`.
- **My Favorite Playlist**: The "I Like" playlist usually has `dirid === 201`.

## Plugin Config Management
- **Source Mapping**: The MusicFree plugin source identifiers (e.g. `qq`, `qq音乐`, `netease`, `网易云`) must be explicitly mapped to the respective `API_CONFIG` objects to ensure custom panels can correctly match the current song's origin.
- [QQ 音乐本地 9503 代理与播放上报架构规范](qq_9503.md): QQ 音乐本地 9503 代理常驻守护与播放上报 (Scrobble) 拦截规范
- [QQ 音乐 9503 代理 AG-1 歌单写操作与 Cookie 鉴权机制](qq_playlist_ag1_write.md): QQ 音乐 9503 代理通过 u6.y.qq.com/cgi-bin/musics.fcg (zzc + AG-1) 实现 /songlist/add 与 /songlist/remove 歌单写操作，并说明 PVE 9502 透传 Cookie 限制。

## scrobble

- [网易云 clientlog eapi 听歌上报与前端采集规范](netease_clientlog_eapi_scrobble.md): 网易云 clientlog.music.163.com eapi (os=osx) 双阶段真实听歌上报协议与前端采集重构规范
- [QQ 音乐自动续期与真实听歌上报规范](qq_scrobble_and_autorefresh.md): QQ 音乐 qqmusic_key 自动续期缓存、PlayRecentlyWrite 真实上报与双平台 90s 统一触发规范
