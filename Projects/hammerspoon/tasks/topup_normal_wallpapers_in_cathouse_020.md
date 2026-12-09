---
id: topup_normal_wallpapers_in_cathouse_020
title: Top up normal wallpapers to 50 in CatHouse after sensitive cleanup
status: completed
priority: high
tags:
- wallpaper
- cathouse
- eagle
session: 4bf9c7ff-7bc0-4419-aaaf-02c559a11d06
---

# Top up normal wallpapers to 50 in CatHouse after sensitive cleanup

## 任务目标与背景
Add ensureMinimumWallpapers(50, 'wallpaper', '色气') logic in eagle_action.lua and chain it after removeEagleWallpapers in wifi_tailscale.lua when in CatHouse, so that if remaining wallpapers < 50 after sensitive cleanup, normal wallpapers are synced up to 50 without polluting sensitive_manifest.json.

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1
