---
id: fix_antigravity_inspector_target_and_capture_024
title: 精准锁定 Antigravity 工作区 CDP 目标并升级寻星镜事件捕获机制
status: completed
priority: high
tags:
- inspector
- antigravity
- cdp-target
- capture-phase
session: 3ea16956-6738-4bff-a09a-c5599e60eb4f
---

# 精准锁定 Antigravity 工作区 CDP 目标并升级寻星镜事件捕获机制

## 变更概述
修复 Antigravity 多 Target 架构下寻星镜注错离屏空白页与 React 事件截断问题：在 ServerManager 中增加 findBestPageTarget 方法，过滤 devtools 与 data: 空白靶点，精准匹配 Antigravity 激活工作区窗口；将 mousemove 监听调整为 Capture 捕获阶段，并将遮罩层 z-index 提升至 2147483647。

## 验证结论
- [x] 核心逻辑已实现并通过验证
