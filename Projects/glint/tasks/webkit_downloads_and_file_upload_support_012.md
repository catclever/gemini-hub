---
id: webkit_downloads_and_file_upload_support_012
title: WebKit 原生附件下载（WKDownload）与文件上传选择器支持
status: in_review
priority: high
tags:
- webkit
- downloads
- uploads
- mode-b
- mode-a
session: 25790616-5d7d-4c49-98d2-aaae8b20f35d
---

# WebKit 原生附件下载（WKDownload）与文件上传选择器支持

## 任务目标与背景
Implement full native macOS WKDownload support (attachments, Content-Disposition, <a download>, blob:/data: exports, companion CDN session preservation, ~/Downloads auto-dedup saving, clickable Finder-reveal toast) and native NSOpenPanel file upload picker (runOpenPanelWith) across Mode B, Mode A, and OAuth popups.

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量验收（Quality Verification）**:
  - `dev` 沙盒单次编译验证：`swift build` EXIT 0（`12.04s`，0 编译错误、0 Swift 6 并发警告）。
  - `dev` 沙盒单次单测验证：`swift test` EXIT 0，**81/81 项全通过（0 失败）**，新增 `DownloadPolicyTests`（4 组：响应头/MIME 判定、附件下载 URL 识别、文件名安全清洗、重复文件递增路径含 `.tar.gz` 保护）与 `DrawerLinkPolicyTests` 配套 CDN / 附件下载回归用例（12/12 通过）。
  - `merger` 8/8 份文件合入完毕（5 份原文件备份于 `.drafts/backups/task_012/`），`find Sources Tests \( -name '*_task_*' -o -name '*.bak' \)` 返回空。
  - 本地打包：`scripts/build_app.sh` EXIT 0（`31.48s`），已重签并刷新 LaunchServices。
  - 在屏实测（`CGWindowListCopyWindowInfo`）：`ON_SCREEN_GLINT_WINDOWS=1`，`layer=3, bounds=(420, 177, 1245x834)`（正确恢复用户上次手动调整的窗口尺寸与位置）。
- **交付状态（Delivery Trace）**:
  - 本地工作区 `/Users/kael/Projects/glint` 待用户实测邮箱附件下载、访达定位与附件上传验收通过后，统一提交至 `main` 并安装至 `/Applications/Glint.app`。
