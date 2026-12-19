---
id: leviosa_env_panel_ui_135
title: 实现 Leviosa 侧边栏底部服务管理按钮与极简毛玻璃面板
status: backlog
priority: high
tags:
- ui
- frontend
- leviosa
session: null
---

# 实现 Leviosa 侧边栏底部服务管理按钮与极简毛玻璃面板

## 任务目标与背景
在实装目录 `/Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/env_panel.js` 与 `web/main.js` 实现左侧边栏底部 `[data-testid="settings-button"]` 同行右对齐服务按钮及极简毛玻璃面板：默认仅展示运行中与已固定服务（按 `project` 分组），支持 `已注册服务 (N)` 折叠展开与搜索、`📌` 固定、`▶`/`↻`/`⏹` 启停、`🐱` Kitty Attach（纯远端项目 `cwd: '~'` 兜底）及 `✎ 配置` 打开 `services.json`。严格遵循 `kb/dom-manipulation.md` 与防永动机死循环规范。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1
