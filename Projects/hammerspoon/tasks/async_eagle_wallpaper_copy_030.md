---
id: async_eagle_wallpaper_copy_030
title: Convert Eagle wallpaper cp loops from hs.execute to async hs.task
status: completed
priority: medium
tags:
- eagle
- wallpaper
- performance
- bugfix
session: conversation://79cfa02a-d63d-4eb9-b9df-b4f38d70762f
---

# Convert Eagle wallpaper cp loops from hs.execute to async hs.task

## 任务目标与背景
将 v3/actions/eagle_action.lua 中 syncEagleWallpapers、ensureMinimumWallpapers、rotateDailyStandardWallpapers 的同步阻塞 hs.execute('cp ...') 改为异步串行 hs.task.new('/bin/cp', ...)，防止 NAS 拷贝慢时阻塞 Hammerspoon 主线程导致 hs.alert 冻结与快捷键卡顿。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量验证**：
  - `luajit -bl /Users/kael/Library/Services/hammerspoon/v3/actions/eagle_action.lua > /dev/null` → `EAGLE_SYNTAX_OK`
  - `luajit` mock 单元测试（验证 `syncEagleWallpapers`、`ensureMinimumWallpapers`、`rotateDailyStandardWallpapers` 全部走异步串行 `hs.task.new("/bin/cp", ...)`、绝不触发同步 `hs.execute("cp ...")`、保留特殊引号文件名参数安全、拷贝全失败时 `copy_failed` 不淘汰不写日期、`task:start()` 返回 `false` 不卡死队列、通知时长保持 `4` 秒）→ `ALL_ASYNC_EAGLE_TESTS_PASSED`
- **交付轨迹**：
  - 已修改 `/Users/kael/Library/Services/hammerspoon/v3/actions/eagle_action.lua`，新增 `activeCopyTasks` 防 GC 句柄池与 `copyFileAsync`，将 3 处同步 NAS `cp` 循环全部改造为异步串行回调。
  - 按需按 `ctrl+cmd+r` 重载 Hammerspoon 生效。
