---
id: fix_netease_scrobble_pipeline_004
title: 修复网易云 clientlog eapi 听歌上报与前端采集链路
status: completed
priority: high
tags:
- scrobble
- netease
- proxy
session: conversation://b0a10de9-3f42-41e6-a63e-f915f129f05e
---

# 修复网易云 clientlog eapi 听歌上报与前端采集链路

## 任务目标与背景
彻底修复网易云听歌上报（Scrobble）被静默丢弃与前端漏报问题：
1. 服务端协议（qq_api_proxy.js 9503 本地常驻代理）：新增 /netease/scrobble 路由，通过实测验证通过的 https://clientlog.music.163.com/eapi/feedback/weblog (AES-128-ECB eapi + os=osx 客户端身份) 支持 startplay（写入最近播放）和 play/playend（写入听歌排行与年度报告）双阶段真实上报，离开局域网也能直连生效，并返回真实上游状态码。
2. 前端上报链路（web/custom_panel.js）：优先从 localStorage['player.currentMusic'] 读取精准歌曲 id/platform/duration 替代搜歌猜 ID；实现 startplay + 真实时长 playend 双阶段上报（支持短歌、单曲循环、切歌补报）；移除 innerText（改用 textContent）与泛选择器 [class*="time"]；严格校验 res.ok && data.code === 200 后才锁冷却并弹窗；增加 localStorage 离线失败重试队列。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量验证
- **沙箱单测（复用 dev 报告）**：`node -c qq_api_proxy_task_004.js && node --input-type=module -c < custom_panel_task_004.js && node .../test_scrobble_004.mjs` -> 退出码 `0`，**16/16 项单测通过，0 失败**（覆盖 `eapiEncrypt` AES-128-ECB 加解密闭环、`/netease/scrobble` 校验与上游状态透传、无 `innerText`/无 `[class*="time"]` 静态守卫、`player.currentMusic` 元数据解析、长短歌/单曲循环/切歌补报、非 200 禁止假成功弹窗、离线队列去重与回放）。
- **端到端实网验收**：重启 `launchctl kickstart -k gui/501/fun.upup.musicfree.qqproxy` 后执行 `node .../verify_e2e_all.mjs` -> 退出码 `0`：
  - 非法参数校验：`POST http://127.0.0.1:9503/netease/scrobble`（`id: 'invalid'`）返回 `400 { ok: false }`；
  - 真实上报：`startplay` + `playend`（《放鹤亭》`3327171722`，`sourceId: 149857133`，`time: 233`）均返回 `200 { ok: true, code: 200 }`；
  - 网易云统计实锤：`/user/record?type=1` 中《放鹤亭》周播放次数 **`1` → `2`（`delta: +1`）**，`/record/recent/song` 实时写入，且网易云首页实时算法已反馈出现「根据《放鹤亭》为你推荐」。

### 2. 交付追踪
- 已备份原文件为 `qq_api_proxy.bak.js`、`web/custom_panel.bak.js`，部署新版 `qq_api_proxy.js` 与 `web/custom_panel.js`，并已重启 `fun.upup.musicfree.qqproxy` LaunchAgent；等待用户重启 MusicFree（加载新注入脚本）实测验收。

## 用户实测验收（2026-12-29 11:38）
- 用户实际播放《Zeit der Sommernächte》(`437915847`)，`qq_proxy.log` 完整捕获 `startplay` (11:35:41) 与 `play` `time=148` (11:38:16) 均返回 `ok=true, code=200`；随后切歌 `20733580` 于 11:38:59 自动打出 `startplay`。
- 网易云服务端三项指标全部实时落账：累计听歌数 `listenSongs` `41697` → `41698` (+1)、`/record/recent/song` 第 1 条实时写入、`/user/record?type=1` 周榜出现 `playCount: 1`。
