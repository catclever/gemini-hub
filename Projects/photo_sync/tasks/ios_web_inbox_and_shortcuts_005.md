---
id: ios_web_inbox_and_shortcuts_005
title: 卡 C：面向 iOS 的收件箱重构与快捷指令 API 支持
status: backlog
priority: medium
tags:
- feature
- web
- ios
session: null
---

# 卡 C：面向 iOS 的收件箱重构与快捷指令 API 支持

## 任务目标与背景
卡 C：面向 iOS（iPhone/iPad）使用习惯重构 Web 收件箱 /inbox：
1. 支持「修图回传（选已有相册并触发 sync_edits，保留原文件名防撞名）」与「新建相册入库（含中文校验）」双模式；
2. 前端改为逐张队列上传（防 iOS 锁屏/切后台断连）+ PWA 添加主屏幕体验；
3. 后端提供标准 REST 接口支持 iOS 快捷指令（Shortcuts）一键共享上传，兼容 HEIC/PNG 转高质量 JPG 与文件名安全清洗；可复用卡 B 的多对多相册归属模型。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1
