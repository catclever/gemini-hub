---
id: shuffle_and_rotate_eagle_wallpaper_sync_025
title: Add shuffled non-repeating rotation to Eagle wallpaper sync
status: completed
priority: medium
tags:
- wallpaper
- eagle
- sync
session: conversation://4bf9c7ff-7bc0-4419-aaaf-02c559a11d06
---

# Add shuffled non-repeating rotation to Eagle wallpaper sync

## 任务目标与背景
Add Fisher-Yates random shuffle combined with persistent non-repeating cycle rotation (v3/atelier/sync_history.json) for syncEagleWallpapers and ensureMinimumWallpapers in v3/actions/eagle_action.lua, bucketed per filter rule and only advancing history on successful copy/existing local file.

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1
