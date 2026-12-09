---
title: QQ 音乐 9503 代理 AG-1 歌单写操作与 Cookie 鉴权机制
description: QQ 音乐 9503 代理通过 u6.y.qq.com/cgi-bin/musics.fcg (zzc + AG-1) 实现 /songlist/add
  与 /songlist/remove 歌单写操作，并说明 PVE 9502 透传 Cookie 限制。
date: '2026-12-05'
---

# QQ 音乐 9503 代理 AG-1 歌单写操作与 Cookie 鉴权机制

## 1. 上游 PVE 9502（jsososo/QQMusicApi）已知限制
1. **必须随请求透传 Cookie**：即使向 PVE `172.16.51.7:9502` 调用 `POST /user/setCookie` 返回 `result: 100`，未带 `Cookie` 请求头的请求仍会返回 `result: 301 / 未登陆`。因此 `web/custom_panel.js` 中的 `API_CONFIG.qq_pve.cookie` 必须保留有效登录态 Cookie，由 `qq_api_proxy.js` 转发给上游。
2. **歌单增删路由上游已失效**：
   - PVE `9502` 的 `/songlist/add` 返回 `result: 200, errMsg: "删除出错: invalid request"`；
   - PVE `9502` 的 `/songlist/remove` 返回 `result: 400, errMsg: "系统异常：Request failed with status code 404"`；
   - 即使直连明文 `https://u.y.qq.com/cgi-bin/musicu.fcg`，对“我喜欢”（`dirId=201`）执行 `AddSonglist` 也会被风控拦截返回 `code: 80105`。

## 2. 9503 代理本地拦截与 AG-1 协议实现
`qq_api_proxy.js` 在本地 `127.0.0.1:9503` 拦截 `/songlist/add`（`AddSonglist`）与 `/songlist/remove`（`DelSonglist`），直接向 `https://u6.y.qq.com/cgi-bin/musics.fcg?_=<ts>&encoding=ag-1&sign=<zzc>` 发送签名加密请求：
- **请求签名**：`zzcSign(payload)` 对明文 JSON 字符串计算 SHA-1 并按 `ZZC_PART1_IDX` / `ZZC_PART2_IDX` / `ZZC_SCRAMBLE` 混淆拼接为 `zzc...`。
- **请求体加密**：`encodeAG1Request` 使用 `12` 字节随机 IV + `AES-128-GCM`（`AG1_REQ_KEY`）加密后输出 **Base64 字符串**（`Content-Type: text/plain`；若发原始二进制会返回 `code: 2001`）。
- **响应解密**：`decodeAG1Response` 使用 21 字节密钥 `AG1_RESP_KEY` 循环异或解码。
- **网络与证书**：通过 `curl --noproxy '*'` 发起 POST，绕开本机代理环境变量拦截并使用 macOS 系统 CA（Node 内置 TLS 链对 `u6.y.qq.com` 会报 `UNABLE_TO_GET_ISSUER_CERT_LOCALLY`）。
- **ID 兼容**：`custom_panel.js` 在 `likePath`、`unlikePath`、`addToPlaylist` 中同时携带 `id` 与 `mid`；若外部仅传 `mid`，`qq_api_proxy.js` 自动通过 PVE `/song?songmid=...` 反查数字 `track_info.id`。
