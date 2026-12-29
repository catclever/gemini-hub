---
id: upgrade_client_recommendations_001
title: 升级网易云与QQ客户端级推荐歌单流
status: completed
priority: high
tags:
- recommendation
- netease
- qq
session: conversation://b0a10de9-3f42-41e6-a63e-f915f129f05e
---

# 升级网易云与QQ客户端级推荐歌单流

## 任务目标与背景
升级 MusicFree 网易云与 QQ 音乐插件的推荐歌单流：
1. netease_pve.js：将每日推荐从泛公池 /personalized 升级为 /homepage/block/page（聚合私人雷达、时光雷达、华语/宝藏/会员/新歌雷达、客户端首页个性化推荐歌单、猜你喜欢华语好歌虚拟歌单）+ /recommend/resource + 私人 FM 虚拟歌单。
2. qq_pve.js：将每日推荐从全站随机热门广场升级为直连 u.y.qq.com/cgi-bin/musicu.fcg（伪装客户端 ct=11/20），聚合「为你精选的 AI 歌单」「你的歌单宝藏库」「歌单遨游指南」，并将「VIP 专属歌曲推荐」「打破音乐舒适圈」「今日精选单曲」封装为可直接点开播放的虚拟歌单；歌单详情使用 musicu.fcg uniform_get_Dissinfo 优先/兜底拉取（完整支持 50 首 AI 歌单）。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量验证
- **沙箱单测（复用 dev 报告）**：`node -c netease_pve_task_001.js && node -c qq_pve_task_001.js && node .../test_rec_plugins_001.mjs` -> 退出码 `0`，**9/9 项单测通过，0 失败**（覆盖网易云雷达/首页/FM/猜你喜欢/降级回退，及 QQ `musicu.fcg` AI 歌单、虚拟单曲流 `CgiGetTrackInfo`、`uniform_get_Dissinfo` 与降级回退）。
- **端到端实网冒烟**：`node .../verify_e2e_all.mjs` -> 退出码 `0`：
  - `netease_pve.js` (`v1.1.0`)：`discover` 返回 **23 个歌单**（含 6 个个人雷达、私人 FM 9 首、猜你喜欢 12 首、首页个性化推荐）。
  - `qq_pve.js` (`v1.1.0`)：`daily` 返回 **38 个歌单**（含 9 个 50 首真歌单的 AI 歌单、4 个 34–36 首的客户端虚拟单曲推荐流，已过滤单条播客入口）。

### 2. 交付追踪
- 已备份原文件为 `netease_pve.bak.js`、`qq_pve.bak.js`，并完成合并替换 `netease_pve.js`、`qq_pve.js`；等待用户在 MusicFree 中重新加载插件实测验收。

## 用户实测验收（2026-12-29）
- 用户重新加载插件后确认已看到新的客户端级个性化推荐歌单（网易云雷达全家桶与 QQ 客户端 AI 歌单/单曲推荐流），验收通过。
