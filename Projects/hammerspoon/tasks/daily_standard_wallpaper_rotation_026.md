---
id: daily_standard_wallpaper_rotation_026
title: Add daily network-agnostic non-repeating rotation for standard wallpapers
status: completed
priority: medium
tags:
- wallpaper
- eagle
- rotation
session: conversation://4bf9c7ff-7bc0-4419-aaaf-02c559a11d06
---

# Add daily network-agnostic non-repeating rotation for standard wallpapers

## 任务目标与背景
Implement network-agnostic daily rotation for standard wallpapers (tag 'wallpaper', excluding '色气'): pull 20 new shuffled non-repeating items first via sync_history.json, then evict old managed eagle_sync_ standard wallpapers down to 50 total standard wallpapers; persist last success date in daily_rotation_state.json so it runs once per day and retries when Eagle/NAS becomes available.

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1
