---
id: yusi_skip_virtual_recent_anchors_253
title: 防止虚拟语丝卡抢占首页「近期锚点」席位
status: completed
priority: low
tags:
- yusi
- ambient
- backend
session: conversation://e86df2fd-e7e9-4b33-a667-141ea918422f
---

# 防止虚拟语丝卡抢占首页「近期锚点」席位

## 变更概述
调整 core/ambient/engine.go BuildLocalLineup 第 2 步（近期锚点）：跳过 c.IsVirtual 虚拟语丝卡，防止其抢占最新卡片的连续性席位；仍保留其在第 3 步历史偶遇加权抽样（上限 MaxVirtualLinesPerLineup=2）及其他原有机制不变。并补充 TestBuildLocalLineup_VirtualLinesDoNotStealRecentAnchors 单测。

## 验证结论
- [x] 核心逻辑已实现并通过验证

## 验证结论
- 质量与功能验证：`go test -v ./core/ambient/...` 退出码 `0`（`9 / 9 passed`, `ok Finnegan/core/ambient 0.636s`，含新增 `TestBuildLocalLineup_VirtualLinesDoNotStealRecentAnchors`）。
- 交付范围：`core/ambient/engine.go`、`core/ambient/ambient_test.go`。
