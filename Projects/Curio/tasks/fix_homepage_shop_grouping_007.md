---
id: fix_homepage_shop_grouping_007
title: 修复 1688 首页与搜索页被误归入厂家分组的 Bug
status: in_review
priority: high
tags:
- bugfix
- browser
- '1688'
session: conversation://01ac71a0-1a29-45c6-be43-0e7725eea3e4
---

# 修复 1688 首页与搜索页被误归入厂家分组的 Bug

## 变更概述
- 在 `TabURLNormalizer` 新增 `isEligibleForShopGrouping(url:)` 严格门槛：仅放行具体店铺页（`extractShopGroup(from: url) != nil`）与带商品 ID 的具体单品详情页，将 `www.1688.com`、`s.1688.com`、`air.1688.com`、`www.taobao.com`、`s.taobao.com` 等多商家聚合页排除在厂家归组外。
- 在 `TabURLNormalizer.resolveShopGroup` 与 `BrowserSessionManager.inspectShopMeta` 双重守卫（不满足条件的页面主动清空厂家分组字段且不执行提取脚本与延迟重试）。
- 收窄 `BrowserCaptureScript.extractTabShopMetaJS()` 的 DOM `shopURL` 兜底选择器，移除全局 `a[href*=".1688.com"]`/`a[href*="/winport/"]`，仅限店头容器及顶部区域（`top + scrollY < 420`），防商品页误抓底部推荐流其他厂家链接。
- 在 `TabDeduplicationTests.swift` 补充 `rejectsPlatformHomeAndSearchPagesFromShopGrouping` 回归单测。

## 验证结论
- **质量与功能验证**（复用 `dev` 沙盒测试与构建，未重复重跑）：
  - `DEVELOPER_DIR="/Applications/Xcode.app/Contents/Developer" swift build`：`Build complete! (2.85秒)`，0 error / 0 warning。
  - `DEVELOPER_DIR="/Applications/Xcode.app/Contents/Developer" swift test`：`Test run with 38 tests in 4 suites passed after 0.166 seconds.`（38/38 全部通过，含新增回归测试）。
  - `bash scripts/build_app.sh`：Release 构建 `40.08秒`，`codesign --verify --verbose=2` 通过，`codesign -d --entitlements -` 确认 Non-App-Sandbox；`open /Users/kael/Projects/Curio/dist/Curio.app` 退出码 `0` 拉起成功。
- **交付与环境流向**：
  - 本地仓库 `/Users/kael/Projects/Curio`（`main` 分支）：Commit `545d0d474c1c2155fbc521990ff3dc1762490656`（4 files changed, 105 insertions(+), 19 deletions(-)，工作树干净）。
  - 应用产物：`/Users/kael/Projects/Curio/dist/Curio.app`。
