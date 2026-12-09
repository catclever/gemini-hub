---
id: 修复_data_main_content_body_实色背景导致的对话界面黑雾遮罩_068
title: 修复 data-main-content-body 实色背景导致的对话界面黑雾遮罩
status: completed
priority: high
tags: []
session: 9121fe6d-93bf-4b57-83c0-aa3e25a6da14
---

# 修复 data-main-content-body 实色背景导致的对话界面黑雾遮罩

## 变更概述
通过 DevTools 控制台探针精准定位，发现官方最新分屏与面板架构中 `div[data-main-content-body]` 带有不透明实色背景 `rgb(7, 7, 8)`，在 `agy-shell` 磨砂层之上二次叠加导致对话界面被蒙上一层黑雾。在 `web/background.js` 的反套娃规则中追加 `[data-main-content-body]`、`[data-main-content-header]`、`[data-split-root]`、`div[data-pane-id]` 及 `[data-testid="overview-panel-host"]` 的穿透透明化规则，彻底消除对话页面的黑色遮罩。

## 验证结论
- [x] 核心逻辑已实现并通过验证

### 交付追踪 (Delivery Trace)
- **提交哈希**: `1f66000`
- **提交信息**: `fix(ui): restore background transparency for data-main-content-body and split pane containers`
- **修改文件**: `web/background.js`
- **推送分支**: `origin/main` (`4c64141..1f66000 main -> main`，推送成功)
