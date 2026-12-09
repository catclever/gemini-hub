---
id: browser_sidebar_and_tab_dedup_006
title: 浏览工作台左侧标签栏、隐藏地址栏与重复标签自动去重
status: in_review
priority: high
tags:
- phase1
- browser
- ui
- ux
session: conversation://01ac71a0-1a29-45c6-be43-0e7725eea3e4
---

# 浏览工作台左侧标签栏、隐藏地址栏与重复标签自动去重

## 变更概述
- 移除浏览区顶部水平标签条与常驻地址栏，新增默认隐藏的 `Smoked Plum Glass` 悬浮地址栏（`⌘L` 或侧栏按钮/域名条唤出，回车/点外部遮罩/`Esc` 自动收起，附一键复制链接）。
- 实现可折叠（`⌘\`）左侧 Arc 风格垂直买手侧栏：顶部紧凑导航控制行、2×2 快捷入口磁贴（`1688`/`淘宝`/`天猫`/`京东`）、垂直标签列表（带 `清其他` 一键清场）以及按同一厂家/店铺自动聚合的可折叠分组块（支持悬停一键关闭整组厂家标签）；按用户反馈移除侧栏赤陶盲收按钮。
- 新增 `TabURLNormalizer` 实现电商级商品 ID 归一化去重（忽略 `spm`/`tracelog`/`bxsign`/`utm_*` 等追踪参数）与 1688/淘宝/天猫厂家归组，并在 `BrowserSessionManager` + `CurioWebView` 全链路（`target="_blank"`、302 跳转落地、快捷入口、地址栏跳转）落地「只保留一个 + 切换并刷新」。

## 验证结论
- **质量与功能验证**（复用 `dev` 沙盒测试与构建，未重复重跑）：
  - `DEVELOPER_DIR="/Applications/Xcode.app/Contents/Developer" swift build`：`Build complete! (1.58秒)`，0 error / 0 warning。
  - `DEVELOPER_DIR="/Applications/Xcode.app/Contents/Developer" swift test`：`Test run with 37 tests in 4 suites passed after 0.176 seconds.`（37/37 通过）。
  - `bash scripts/build_app.sh`：Release 构建 `43.27秒`，`codesign --verify --verbose=2` 通过，`codesign -d --entitlements -` 确认 Non-App-Sandbox。
- **交付与环境流向**：
  - 本地仓库 `/Users/kael/Projects/Curio`（`main` 分支）：Commit `0da1fe2f7a89b6a0a6a0bc75d1fd1990aaf6d245`（8 files changed, 1956 insertions(+), 278 deletions(-)）。
  - 产物：`/Users/kael/Projects/Curio/dist/Curio.app`。
