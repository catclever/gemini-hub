---
id: split_zen_pinned_browser_target_021
title: Split Zen pinned routing target from mainBrowserBundleId
status: completed
priority: high
tags:
- routing
- zen
- mode-a
- mode-b
session: conversation://336ed5c4-89ee-4723-85de-85787d2117ec
---

# Split Zen pinned routing target from mainBrowserBundleId

## 任务目标与背景
Split routing destination for Zen Browser pinned/Essential matches from `mainBrowserBundleId` (Option B): preserve `config.mainBrowserBundleId` (e.g. `com.google.Chrome`) for `directToMainBrowserDomains`, `⌘O` promotion, and `⌘+Click`, while routing Zen pinned/Essential matches directly to `app.zen-browser.zen` via `.openInZenBrowser`.

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量验证 (Quality Verification)**:
  - Scratch 验证副本（6 个 `_task_021` 草案覆盖）执行 `swift build --disable-sandbox` 通过（49.27s）。
  - 执行 `DEVELOPER_DIR=/Applications/Xcode.app/Contents/Developer CLANG_MODULE_CACHE_PATH=/tmp/glint-clang-cache SWIFT_MODULECACHE_PATH=/tmp/glint-swift-cache swift test --disable-sandbox`：**108 tests executed, 0 failures (0 unexpected) in 0.063 (0.084) seconds**。
  - 依据单测单次执行原则，合并后未重复运行单测；`merger` 已完成 6 个文件的 SHA-256 校验合入并备份原文件至 `.drafts/bak_task_021/`，无残留 `_task_021` 草案。
- **交付追踪 (Delivery Trace)**:
  - `bash scripts/build_app.sh --release --install` 执行成功（Release 编译 18.53s），已停止旧 Glint 进程，使用 `Glint Local Dev Signing` 签名并安装至 `/Applications/Glint.app`，已完成 `lsregister -f` 注册。
  - `~/.config/glint/config.json` 未修改（仍保持 `mainBrowserBundleId: "com.google.Chrome"`）。
  - 待用户实测 `https://boardgamegeek.com/applications`（命中 Zen pinned → 打开 Zen）及 `github.com`/`linear.app`（仍打开 Chrome）后标记 `completed` 并回收 `dev` 子代理。

- **用户验收 (User Acceptance)**: 2026-12-30 公主实测点击 `https://boardgamegeek.com/applications` 已确认直接通过 Zen Browser 打开；结单并清理子代理。
