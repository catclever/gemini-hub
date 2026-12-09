---
id: fix_caxins_pending_sync_retry_on_wake_017
title: Fix caxins wallpaper pending sync retry on wake
status: completed
priority: high
tags:
- wallpaper
- caxins
- eagle
- sync
session: 4bf9c7ff-7bc0-4419-aaaf-02c559a11d06
---

# Fix caxins wallpaper pending sync retry on wake

## 任务目标与背景
Fix state machine dead-end where pending_caxins_sync is not retried on system wake in caxins network, fix wallpaper_action.lua directory path typo (wallpapers -> wallpaper), and delete custom unsplash wallpaper.

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1
