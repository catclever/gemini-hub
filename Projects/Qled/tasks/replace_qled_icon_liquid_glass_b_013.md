---
id: replace_qled_icon_liquid_glass_b_013
title: 替换 Qled 为 Scheme B 液态玻璃图标并更新 v0.1.0 Release
status: completed
priority: medium
tags:
- visual
- icon
- release
session: conversation://ee37aedc-6290-47de-a072-735c5d7564a6
---

# 替换 Qled 为 Scheme B 液态玻璃图标并更新 v0.1.0 Release

## 任务目标与背景
将 Qled 图标升级为与 Glint 孪生配套的 Scheme B Apple Liquid Glass 浅色磨砂图标（珍珠白陶瓷超椭圆底座 + 蜜糖琥珀果冻玻璃文档 + 迷你电弧青星），精准对称裁切外圈白边生成全尺寸 Resources/AppIcon.icns 与 Resources/AppIcon.png，重编安装 /Applications/Qled.app，重新打包 v0.1.0 DMG/ZIP 并同步更新 catclever/qled 仓库与 Release 附件。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量与功能验证**：
  - 图标裁切与多分辨率校验：`Resources/AppIcon.icns`（1,536,736 bytes，`1024×1024` 含 `icp4`–`ic14` 全尺寸 PNG chunks，连续 macOS 超椭圆 `n=4.6` 对称裁切，零白边）与 `Resources/AppIcon.png`（`256×256` RGBA PNG，70,505 bytes）已通过 `file`/`sips` 与深浅双底 QA 视觉检查。
  - 构建安装与分发包：`bash scripts/build_app.sh --release --install` 完成签名安装并重启 `/Applications/Qled.app`；`bash scripts/package_release.sh` 重新产出 `Qled-v0.1.0-macos-arm64.dmg`（2.0M，SHA256 `175f3a653312a0161021febbc151aefaed6118d389b11e072105a62adbbe7ada`）、`Qled-v0.1.0-macos-arm64.zip`（1.7M，SHA256 `6f9060efb5ff2e6fb0bf38a918c9b4b94fc3b64d1a687af10c0b619aedea20bf`）及 `SHA256SUMS.txt`。
- **交付与环境流向**：
  - Git Commit：`9e6f57a` 已推送至 `https://github.com/catclever/qled`（`main` 分支）。
  - GitHub Release：`v0.1.0` 已通过 `gh release upload --clobber` 原位覆盖更新 3 个分发资产。
