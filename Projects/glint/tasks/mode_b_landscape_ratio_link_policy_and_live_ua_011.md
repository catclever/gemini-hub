---
id: mode_b_landscape_ratio_link_policy_and_live_ua_011
title: Mode B 偏右宽屏比例、温和链接路由与动态 Safari UA 修复
status: completed
priority: high
tags:
- mode-b
- ux
- webkit
- user-agent
- link-policy
session: 25790616-5d7d-4c49-98d2-aaae8b20f35d
---

# Mode B 偏右宽屏比例、温和链接路由与动态 Safari UA 修复

## 任务目标与背景
Fix three live-testing UX & compatibility issues in Glint Mode B & WebKit:
1. Mode B right-anchored landscape window proportion (`1080 × 820`, 44pt rail + 1036pt desktop web viewport, 12pt right edge margin, versioned frame key `glint.modeB.windowFrame.v2`).
2. Soften aggressive Mode B new-window routing (`DrawerLinkPolicy`): keep first-party SSO/login/landing->home flows and normal same-tab clicks (`isPopupWindow == false`) inside Mode B main window; restrict `OAuthPopupController` to genuine third-party OAuth popups; keep external `target="_blank"` links opening in Mode A Peek and same-domain `target="_blank"` secondary pages in Mode B sub-tabs.
3. Replace hardcoded stale `Version/17.6 Safari/605.1.15` User-Agent across Mode A, Mode B, and OAuth popups with dynamic live Safari version resolution from `/Applications/Safari.app/Contents/Info.plist` (`Version/27.0 Safari/605.1.15` on current macOS 26.7.1) to fix Google/Gmail "browser version not supported".

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量验收（Quality Verification）**:
  - `dev` 沙盒单次编译验证：`swift build` EXIT 0（`17.27s`，0 编译错误、0 Swift 6 并发警告）。
  - `dev` 沙盒单次单测验证：`swift test` EXIT 0，**75/75 项全通过（0 失败）**，新增 Mode B 偏右宽屏几何、`buildSafariUserAgent`/`safariUserAgent` 动态版本解析及 Gmail 第一方登录/同标签留主窗/第三方 OAuth 弹窗回归测试。
  - `merger` 8/8 份文件合入完毕（备份于 `.drafts/backups/task_011/`），`find Sources Tests \( -name '*_task_*' -o -name '*.bak' \)` 返回空。
  - 本地打包：`scripts/build_app.sh` EXIT 0（`3.92s`），已重签并刷新 LaunchServices。
  - 在屏实测（`CGWindowListCopyWindowInfo`）：`layer=3, bounds=(964, 274, 1080x820)`（在 `2056×1290` 屏幕右侧留整 `12pt` 边距，横屏 `1080×820` 正确上屏）。
- **交付状态（Delivery Trace）**:
  - 本地工作区 `/Users/kael/Projects/glint` 待用户实测 Gmail 与新窗口比例验收通过后，统一随 Mode B 提交至 `main` 并安装至 `/Applications/Glint.app`。
