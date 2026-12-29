---
id: github_public_release_v0_1_022
title: 公开发布 Glint 至 GitHub 并打包 v0.1.0 Release（中英文 README + MIT-NC）
status: completed
priority: high
tags:
- release
- github
- documentation
- packaging
session: conversation://c75f1e0a-002d-45de-99a5-1c165babf1e2
---

# 公开发布 Glint 至 GitHub 并打包 v0.1.0 Release（中英文 README + MIT-NC）

## 任务目标与背景
Prepare Glint for public GitHub open-source release v0.1.0: ignore .vscode/ and release artifacts, sanitize personal/company test references, add MIT-NC LICENSE, write detailed English & Chinese READMEs with slogan 'Quick Look for URL page', build & package Apple Silicon DMG + ZIP release artifacts, push to public GitHub repo, and publish v0.1.0 GitHub Release.

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量验证（Quality Verification）
- **隐私与忽略规则检查**：更新 `.gitignore` 忽略 `.vscode/`、`dist/`、`*.dmg`、`*.zip`，执行 `git rm --cached .vscode/settings.json` 移出版本跟踪；脱敏 `Sources/GlintCore/BitwardenModels.swift`、`Tests/GlintTests/BitwardenMatcherTests.swift`、`Tests/GlintTests/GlobalLinkPickerPolicyTests.swift` 中 3 处个人/公司字样，`grep` 复查输出 `PRIVACY_CLEAN`。
- **单元测试**：`DEVELOPER_DIR=/Applications/Xcode.app/Contents/Developer CLANG_MODULE_CACHE_PATH=/tmp/glint-clang-cache SWIFT_MODULECACHE_PATH=/tmp/glint-swift-cache swift test --disable-sandbox` → **Executed 108 tests, with 0 failures (0 unexpected) in 0.052 seconds**。
- **Release 构建与签名校验**：`bash scripts/package_release.sh` 完成 Swift 6 Release 构建、Ad-hoc 签名（`codesign --verify --deep --strict` 通过），生成：
  - `dist/Glint-v0.1.0-macos-arm64.dmg` (2.1M, SHA-256: `14c667bc7ffad21488036d2092b4ebdb929badcb5373a07d734a8a1cc7365fee`)
  - `dist/Glint-v0.1.0-macos-arm64.zip` (1.8M, SHA-256: `aa3539e9f52ca60d2721bb19271433763cc22dce98536f91aabf73f7cbd16fa4`)
  - `dist/SHA256SUMS.txt`

### 2. 交付追踪（Delivery Trace）
- **Commit SHA**: `5e21919` (`feat: ship Glint v0.1.0 (Mode B drawer, smart routing, global Fn+Click picker, bilingual docs & release packager)`)
- **GitHub 公开仓库**: https://github.com/catclever/glint (branch `main`, topics configured)
- **GitHub Release**: https://github.com/catclever/glint/releases/tag/v0.1.0 (attached `.dmg`, `.zip`, `SHA256SUMS.txt`)
- **文档与协议**: `README.md` (EN), `README.zh-CN.md` (ZH-CN), `LICENSE` (MIT-NC), `Resources/AppIcon.png`, `scripts/package_release.sh`
