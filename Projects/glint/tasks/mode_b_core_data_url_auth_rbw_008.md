---
id: mode_b_core_data_url_auth_rbw_008
title: 'Mode B 进阶 Core: data URL, 子标签/OAuth 路由策略与 Bitwarden rbw 匹配/填充核心'
status: completed
priority: high
tags:
- mode-b
- core
- bitwarden
- subtabs
session: 25790616-5d7d-4c49-98d2-aaae8b20f35d
---

# Mode B 进阶 Core: data URL, 子标签/OAuth 路由策略与 Bitwarden rbw 匹配/填充核心

## 任务目标与背景
Mode B 进阶 Core（Task 1）：扩展 `GlintCore` 以支持 `data:text/html` 本地工具页（保留 `Icon Fetcher Pro`）、`authenticatedDomains`、子标签 / OAuth 弹窗（`openInSubTab` / `openInOAuthPopup`）与 `edu.cn` 根域解析、以及 `rbw` Bitwarden 凭据模型/域名匹配器/自动填充脚本生成器与完整单测。

相关文档：`/Users/kael/.gemini/Projects/glint/docs/mode_b_drawer_design.md`

## 目标产物
- `Sources/GlintCore/GlintConfig.swift`（`data:` URL 放行 + `authenticatedDomains`）
- `Sources/GlintCore/DrawerLinkPolicy.swift`（`openInSubTab` / `openInOAuthPopup` / `openInPeek(URL, authenticated: Bool)` + `edu.cn` / `ac.cn` + 扩充云控制台与高校 SSO 主机与 OAuth 路径识别）
- `Sources/GlintCore/BitwardenModels.swift`（`rbw list --raw` / `rbw get --raw` 解析、域名匹配器、安全 JSON 转义 React/Vue 兼容自动填充 JS 生成器）
- `Tests/GlintTests/{GlintConfigTests,DrawerLinkPolicyTests,BitwardenMatcherTests}.swift`

## 验证结论
（待定）

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量**：`dev` 子代理在独立沙盒复制树 `scratch/glint_008` 中执行 `DEVELOPER_DIR=/Applications/Xcode.app/Contents/Developer CLANG_MODULE_CACHE_PATH=/tmp/glint_008_modcache TMPDIR=/tmp /Applications/Xcode.app/Contents/Developer/Toolchains/XcodeDefault.xctoolchain/usr/bin/swift test --disable-sandbox --scratch-path /tmp/glint_008_spm --package-path ...`，编译 `1.94s` 0 警告，**59/59 全部通过（0 失败）**（含 `BitwardenMatcherTests` 6 项含 JavaScriptCore 实测、`DrawerLinkPolicyTests` 7 项、`GlintConfigTests` 12 项及既有 34 项）。
- **交付**：`merger` 子代理已将 4 份旧版文件备份至 `.drafts/backups/`，并将全部 6 份 `_task_008` 草稿按 SHA-256 校验合入规范路径，`Sources/` 与 `Tests/` 零残留。遵循单测单次执行原则，直接复用 `dev` 沙盒测试证据。
