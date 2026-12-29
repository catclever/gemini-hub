---
id: app_icon_amber_theme_and_release_packager_009
title: 琥珀金主题 AppIcon 视觉统一与 Release 打包脚本（DMG/ZIP）
status: in_review
priority: medium
tags:
- visual
- theme
- release
session: conversation://ee37aedc-6290-47de-a072-735c5d7564a6
---

# 琥珀金主题 AppIcon 视觉统一与 Release 打包脚本（DMG/ZIP）

## 任务目标与背景
结合 Qled 自身项目主题色（琥珀金 #F59E0B / #F7B13C 配深空底色 #15202B，与 Glint 电弧青 #2DD4BF 形成冷暖双生家族感）：
1. 生成原生 AppIcon.icns 与 README 展示用 AppIcon.png，并在 Info.plist 中声明 CFBundleIconFile。
2. 评估将 HUD 视觉强调色（如微光边框/激活态指示）与琥珀金主题色轻量呼应。
3. 补齐与 Glint 对称的 scripts/build_app.sh 与 scripts/package_release.sh，支持一键产出 Ad-hoc 签名的 Qled-v0.1.0-macos-arm64.dmg、.zip 与 SHA256SUMS.txt。
（待确认主题色细节后激活执行）

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量与功能验证（复用 `dev` 沙盒实测 + 图标产物校验）**：
  - `Resources/AppIcon.icns`（1,624,440 bytes，`1024×1024` 含全套 `@1x/@2x` macOS HIG 透明圆角 squircle）与 `Resources/AppIcon.png`（`256×256` RGBA PNG）已通过 `file` 与 `sips` 校验。
  - `bash -n scripts/build_app.sh`、`bash -n scripts/package_release.sh`、`plutil -lint Info.plist` 全部 exit code `0`，`CFBundleIconFile = AppIcon`，`CFBundleShortVersionString = 0.1.0`。
  - `swift build --disable-sandbox --product Qled`（含琥珀金 `#F59E0B` @ 35% 微光边框与 `14pt` 连续圆角）：**PASS**，`Build complete! (34.88s)`，0 errors / 0 warnings。
- **交付与环境流向**：4 个改动文件已由 `merger` 备份合并并通过 `cmp -s` 校验（草稿清零），待 `#011` 合入后统一执行 Release 打包与实测。
