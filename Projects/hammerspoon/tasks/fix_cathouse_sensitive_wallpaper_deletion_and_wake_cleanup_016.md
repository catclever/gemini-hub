---
id: fix_cathouse_sensitive_wallpaper_deletion_and_wake_cleanup_016
title: Fix CatHouse sensitive wallpaper deletion, wake check and Eagle launch watcher
status: completed
priority: high
tags:
- wallpaper
- eagle
- wifi
session: 4bf9c7ff-7bc0-4419-aaaf-02c559a11d06
---

# Fix CatHouse sensitive wallpaper deletion, wake check and Eagle launch watcher

## 任务目标与背景
Fix sensitive wallpaper deletion in CatHouse by: 1) Triggering deletion on Eagle launch in CatHouse; 2) Performing offline manifest cleanup on wake in CatHouse even if network state didn't change; 3) Updating sensitive manifest to persist all known sensitive items from Eagle for reliable offline deletion; 4) Cleaning up leftover legacy sensitive wallpapers.

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1
