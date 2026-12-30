---
id: app_icon_and_alfred_duplicate_cleanup_015
title: 添加 Glint 原生 App 图标并消除 Alfred 重复索引项目 build 产物
status: completed
completed_at: 2026-12-30T07:58:08.626Z
priority: medium
tags:
- release
- icon
- packaging
session: d25f347a-2455-4c3e-9789-ebf7f850452b
---

# 添加 Glint 原生 App 图标并消除 Alfred 重复索引项目 build 产物

## 任务目标与背景
为 Glint 生成原生 macOS AppIcon.icns 图标并修复打包脚本导致 Alfred 索引项目目录 build/Glint.app 的问题：
1. 生成品牌契合的高清 1024px squircle macOS App 图标 (`Resources/AppIcon.icns`) 并配置 `Resources/Info.plist` (`CFBundleIconFile=AppIcon`)。
2. 更新 `scripts/build_app.sh`：拷贝 `AppIcon.icns`；在 `build/` 创建 `.metadata_never_index`；当传入 `--install` 时先注销并清理本地 `build/Glint.app` 仅注册 `/Applications/Glint.app`，杜绝 Alfred 双重命中。
3. 清理先前遗留的 `*.swift.bak` 备份文件，重新执行 Release 打包安装与签名/图标/LaunchServices 验证。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
1. **质量验收（图标资源、脚本打包与签名验证）**：
   - 原生图标生成：通过 `make_icns.swift` + `iconutil -c icns` 生成 16~1024px 多分辨率 macOS Squircle 图标 `/Users/kael/Projects/glint/Resources/AppIcon.icns`（1.4M），已在 `/Users/kael/Projects/glint/Resources/Info.plist` 配置 `CFBundleIconFile = AppIcon`。
   - 打包与去重脚本更新：更新 `/Users/kael/Projects/glint/scripts/build_app.sh`，拷贝 `AppIcon.icns` 到 `Contents/Resources/`、写入 `build/.metadata_never_index` 屏蔽 Spotlight/Alfred 索引；在 `--install` 模式下自动对 `build/Glint.app` 执行 `lsregister -u` 注销并删除本地产物，仅注册 `/Applications/Glint.app`。
   - 残留清理与 Release 安装：已清理 task 014 遗留的 8 个 `*.swift.bak` 文件（`Build complete! (0.25秒)` 零警告）；执行 `bash scripts/build_app.sh --release --install` 退出码 `0`。
   - 实测断言全部通过：`local_build_removed=OK`、`metadata_never_index=OK`、`icon_present=OK`、`CFBundleIconFile=AppIcon`、`codesign --verify --deep --strict /Applications/Glint.app` -> `codesign=OK`，`open -a /Applications/Glint.app` 拉起运行（PID `23872`）。
2. **交付追踪（本地安装状态）**：
   - `/Applications/Glint.app` 已携带原生 `AppIcon.icns` 重新安装并注册为唯一 LaunchServices 入口，`/Users/kael/Projects/glint/build/Glint.app` 已注销移除。
   - 看板置为 `in_review`，待公主在 Alfred 中验收图标及唯一搜索结果。
