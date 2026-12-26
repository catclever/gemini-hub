---
id: enlarge_cloth_focus_bar_spacing_074
title: 放大并舒展单件衣物操控区（#stage-cloth-focus-bar）间距与滑条尺寸
status: completed
priority: low
tags:
- ui-polish
- css
- cloth-focus
session: conversation://38cb688f-3a20-4694-90f0-fc79d0dd7280
---

# 放大并舒展单件衣物操控区（#stage-cloth-focus-bar）间距与滑条尺寸

## 变更概述
放大并舒展 #stage-cloth-focus-bar 单件衣物操控区（加宽滑条至 132–210px、缩略图 36→52px、按钮统一 34px 高、增加毛玻璃底卡片与呼吸间距，单屏容器 max-inline-size 960→1040px）。
## 验证结论
- CSS 生效于 web/styles.css（静态文件 no-store 刷新即生效），运行 Tests/test_focus_stage_and_stroke_073.py 校验全部契约通过。

## 验证结论
- [x] 核心逻辑已实现并通过验证
