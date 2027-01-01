---
id: download_progress_indicator_mode_a_and_b_025
title: Mode A 与 Mode B 实时下载进度展示与访达快捷定位
status: completed
priority: high
tags:
- webkit
- downloads
- mode-a
- mode-b
- ux
session: conversation://25790616-5d7d-4c49-98d2-aaae8b20f35d
---

# Mode A 与 Mode B 实时下载进度展示与访达快捷定位

## 任务目标与背景
Add real-time download progress tracking (WKDownload.progress KVO) and persistent progress UI across Mode A (PeekHeaderView trailing capsule with inner fill + bottom progress line + clickable Finder-reveal badge), Mode B (persistent ToastCapsuleView with 2pt progress bar + live %/MB readout), and OAuth popups, plus retain WKWebsiteDataStore on active downloads so closing Mode A mid-download does not abort ephemeral transfers.

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量验收（Quality Verification）**:
  - `dev` 沙盒单次编译验证：`swift build` EXIT 0（`11.38s`，0 编译错误、0 Swift 6 并发警告）。
  - `dev` 沙盒单次单测验证：`swift test` EXIT 0，**113/113 项全通过（0 失败）**，新增 `DownloadPolicyTests` 5 组进度格式化/截断/字节换算/快照边界单测（9/9 通过）。
  - `merger` 7/7 份文件合入完毕（原文件备份于 `.drafts/backups/task_025/`），`find Sources Tests \( -name '*_task_*' -o -name '*.bak' \)` 返回空。
  - Release 打包安装：`scripts/build_app.sh --release --install` EXIT 0（`35.51s`），使用 `Glint Local Dev Signing` 签名并安装至 `/Applications/Glint.app`，已清理 `build/Glint.app` 并刷新 LaunchServices。
  - 实机窗口校验（`CGWindowListCopyWindowInfo`）：冷启 Mode A `open -a /Applications/Glint.app "https://www.baidu.com"` 正常创建 `800×540` 预览窗（`bounds=(781, 87, 800×540)`，无崩溃）。
- **交付状态（Delivery Trace）**:
  - 已安装至 `/Applications/Glint.app`；工作区 7 个已修改源码文件待用户实测 Mode A / Mode B 实时下载进度后提交至 `main`。
