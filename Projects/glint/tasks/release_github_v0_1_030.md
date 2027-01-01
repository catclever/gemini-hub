---
id: release_github_v0_1_030
title: 打包并发布 Glint v0.1.1 至 GitHub Release
status: completed
priority: medium
tags:
- release
- github
- packaging
session: conversation://5a670da8-7617-49cb-8054-5db257ce96b2
---

# 打包并发布 Glint v0.1.1 至 GitHub Release

## 任务目标与背景
升版本号至 v0.1.1（Info.plist 与中英文 README），执行 scripts/package_release.sh 打包 DMG/ZIP/SHA256SUMS，提交推送 tag 并发布 GitHub Release v0.1.1。

包含自 v0.1.0 以来的全部变更：
- Apple HIG 液态玻璃原生 App 图标重绘（d8da432）
- Mode A 与 Mode B 实时下载进度展示与访达快捷定位（task 025）
- macOS 27.2.1 标题栏 32pt 排除区命中与点击投递修复（Mode B 多标签栏、Mode A 顶栏、OAuth 弹窗关闭按钮、Mode B 侧轨顶部按钮，task 026 / 027）
- 中英文 README 精简优化与 Play Manual 文档拆分

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1
