---
id: platform_sandbox_sessions_002
title: 实现平台持久会话容器与多账号沙盒隔离
status: backlog
priority: high
tags:
- mvp
- webkit
- session
session: null
---

# 实现平台持久会话容器与多账号沙盒隔离

## 任务目标与背景
基于 WKWebsiteDataStore(forIdentifier:) 为各平台提供独立持久化登录态与多账号 Profile 隔离，复用 Glint 的本地代理探测/穿透（proxyConfigurations）与可选 Bitwarden (rbw) 填充能力，确保各站点会话长期保活且互不串号。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1
