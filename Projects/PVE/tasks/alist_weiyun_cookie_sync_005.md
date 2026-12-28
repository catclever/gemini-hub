---
id: alist_weiyun_cookie_sync_005
title: 编写 AList 微云 Cookie 半自动一键续命脚本
status: backlog
priority: low
tags:
- alist
- weiyun
- script
session: null
---

# 编写 AList 微云 Cookie 半自动一键续命脚本

## 任务目标与背景
为 CT 103 (alist-bridge, v3.64.0, 172.16.51.13:5244) 中的微云存储 (id=8, mount_path=/微云, driver=WeiYun) 编写半自动一键 Cookie 续命脚本：用户在 Mac 浏览器登录微云网页版后，通过 AList Admin API (POST /api/admin/storage/update) 一键推送最新 cookies 字段并重载存储（不硬刚扫码/滑块风控）。

前置注意：AList WeiYun 驱动仅含 root_folder_id / cookies / order_by / order_direction / upload_thread 字段，无 refresh_token；2026-12-28 巡检发现旧 Cookie (2026-09-28) 已失效且会导致 rclone 扫描 alist: 根目录卡住。AList Token 通过环境变量或钥匙串读取，严禁硬编码。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1
