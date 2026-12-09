---
id: fix_qq_pve_like_cookie_and_fallback_003
title: 恢复 QQ_PVE 红心状态与云端喜欢同步
status: completed
priority: high
tags:
- qq_pve
- cookie
- custom_panel
session: conversation://d9897f9e-e1e8-4074-a8d0-e3dee47bc204
---

# 恢复 QQ_PVE 红心状态与云端喜欢同步

## 任务目标与背景
恢复 QQ_PVE 红心状态与云端喜欢同步：1) 加固 custom_panel.js 中 checkLikeStatus 的“我喜欢”歌单查找回退逻辑（/user/songlist dirid=201 缺失时回退 /user/detail data.mymusic[0].id，且仅在请求成功返回曲目数组时缓存 myFavSet）；2) 待用户提供有效 y.qq.com Cookie（QQ 234785556）后同步至 PVE 172.16.51.7:9502 与本地注入配置，并实测 /songlist/add、/songlist/remove 及 MusicFree CDP 状态。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
1. **质量与功能验证**：
   - 语法校验：`node --check qq_api_proxy.js` 与 `node --check web/custom_panel.js` 均退出码 `0`。
   - 读接口与 Cookie 鉴权实测：PVE `172.16.51.7:9502` `/user/setCookie` 返回 `{"result":100}`；通过 `127.0.0.1:9503` 携带新 Cookie 请求 `/user/detail?id=234785556` 返回 `result: 100`（`mymusic[0].id = 2450030742`），`/user/songlist?id=234785556` 返回 50 个歌单（含 `dirid: 201, tid: 2450030742, song_cnt: 30`），`/songlist?id=2450030742` 返回 30 首曲目。
   - 写接口实测（`qq_api_proxy.js` AG-1 签名转发 `u6.y.qq.com/cgi-bin/musics.fcg`）：`test_qq_like_ops.py` 实测对非喜欢测试曲目《稻香》（`mid=003aAYrm3GE0Ac, id=449205`）调用 `/songlist/add?mid=003aAYrm3GE0Ac&dirid=201` 返回 `result: 100` 且曲目数增至 31；随后调用 `/songlist/remove?id=449205&dirid=201` 返回 `result: 100` 且曲目数恢复 30。
   - MusicFree CDP 实测（端口 `9222`）：`Page.reload` 重载后注入正常（`__taichi_injected === true`），当前播放《暮色回响》（`QQ_PVE`，不在 30 首喜欢列表内）解析出 `window.xiaoanGlobalState.isLiked === false`；页面内 `fetch('http://127.0.0.1:9503/user/songlist?id=234785556&cookie=...')` 返回 `200 / result: 100`（50 个歌单含 `dirid: 201`）。
2. **交付与环境流向**：
   - 本地修改 [custom_panel.js](file:///Users/kael/Library/Services/taichi/apps/fun.upup.musicfree/web/custom_panel.js) 与 [qq_api_proxy.js](file:///Users/kael/Library/Services/taichi/apps/fun.upup.musicfree/qq_api_proxy.js)；通过 `launchctl kickstart -k gui/501/fun.upup.musicfree.qqproxy` 重启生效。
