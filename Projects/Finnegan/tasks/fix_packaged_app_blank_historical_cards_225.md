---
id: fix_packaged_app_blank_historical_cards_225
title: 排查并修复打包版 Finnegan.app 启动空白读不到历史数据问题
status: completed
priority: high
tags:
- macos
- bugfix
- storage
- frontend
session: conversation://ebc42c03-ab02-467f-8b48-2422dc6daca2
---

# 排查并修复打包版 Finnegan.app 启动空白读不到历史数据问题

## 任务目标与背景
排查并修复 /Applications/Finnegan.app 启动后界面空白（0 张卡片）问题：补齐 Info.plist 文稿目录权限描述、打通生产端日志落盘与前端异常/加载诊断、修复发现的静默失败或 WebKit 渲染问题并重新打包签名安装至 /Applications/Finnegan.app。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

- **根因定位**：
  1. `App.svelte` 在 `onMount()` 中并发执行 `Promise.all([LoadLocalCards(), GetTempCards(), safeGetInitialPlan])`，其执行时机早于 `app.startup()` 完成外部插件加载与模块 `Init()` 后创建 `a.CardManager`（[app.go](file:///Users/kael/Projects/Finnegan/app.go#L116)）。`GetTempCards()` 未做 `a.CardManager == nil` 判空且 `NewApp()` 未预初始化 `CardManager`，导致启动竞态时发生 nil 指针解引用并使整个 `Promise.all` 失败、舞台空白（0 卡），而并行调用且有懒初始化的 `GetInitialStagePlan()` 仍成功写入了 `ambient_stage.json`。
  2. `build/darwin/Info.plist` 与 `Info.dev.plist` 缺少 `NSDocumentsFolderUsageDescription`，且 `storage.go` / `core/watcher/watcher.go` 静默吞掉了目录读取与卡片解析错误，生产包也缺少日志文件落盘。
- **质量与功能验证**：
  - `go test . ./core/ambient/... ./core/watcher/...` 全部通过（`ok Finnegan`, `ok Finnegan/core/ambient`, `ok Finnegan/core/watcher`）；前端 `node --test --test-reporter=spec src/lib/ambientStage.test.ts src/lib/stageDecay.test.ts` 17/17 通过。
  - `./scripts/build_finnegan.sh --all --install` 构建、签名（`Finnegan Self-Signed`）并安装至 `/Applications/Finnegan.app` 成功（exit 0）。
  - 实机 `open -a /Applications/Finnegan.app` 启动验证：`codesign --verify --deep --strict /Applications/Finnegan.app` 通过，`Info.plist` 已含 `NSDocumentsFolderUsageDescription`，`~/Library/Logs/Finnegan/finnegan.log` 记录 `[Frontend:info] startup hydrated: local=31, temp=0, plan=5, staged=5` 且无异常。
- **交付与环境流向**：
  - 修改文件：`app.go`、`app_search_cmd.go`、`main.go`、`storage.go`、`core/watcher/watcher.go`、`build/darwin/Info.plist`、`build/darwin/Info.dev.plist`、`frontend/src/App.svelte`（待 PVE 统一提交 Git）。
  - 安装产物：`/Applications/Finnegan.app`、`/Users/kael/Projects/Finnegan/build/bin/Finnegan.app`、`/Users/kael/Documents/Finnegan/.finnegan/plugins/{curio,agora}.plugin`。
