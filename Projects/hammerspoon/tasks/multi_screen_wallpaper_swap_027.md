---
id: multi_screen_wallpaper_swap_027
title: Add multi-screen wallpaper swap and rotation support
status: completed
priority: medium
tags:
- wallpaper
- multi-screen
- taichi
session: conversation://79cfa02a-d63d-4eb9-b9df-b4f38d70762f
---

# Add multi-screen wallpaper swap and rotation support

## 任务目标与背景
新增多屏幕壁纸交换/轮换能力：默认过滤虚拟屏，按物理排布（x -> y -> id）稳定排序；2屏直接互换，≥3屏默认循环顺移，同时支持方向参数（next/prev/整数偏移）与指定双屏互换（screenA, screenB）。原子更新 desiredByScreen 以配合 spaces watcher，暴露主入口 _G.swapWallpapers 及预留 HTTP Bus 动作 swapWallpapers，并同步 TaiChi Launcher 托管模板 wallpaper_action.lua。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量验证**：
  - `luajit -bl /Users/kael/Library/Services/hammerspoon/v3/actions/wallpaper_action.lua > /dev/null` → `LOCAL_SYNTAX_OK`
  - `luajit -bl /Users/kael/Projects/taichi_launcher/Sources/TaiChi/Resources/Hammerspoon/actions/wallpaper_action.lua > /dev/null` → `TAICHI_TEMPLATE_SYNTAX_OK`
  - `luajit` mock 单元测试（13 项：3屏默认顺移与物理排序、虚拟屏排除/包含、`spaceWatcher` 不回滚已交换壁纸、`prev`/`-1`/`step=3` no-op、指定双屏互换、写入失败回滚、空 URL 原子中止、同屏拒绝、HTTP Bus 200/400、2屏返回 `swap`、1屏优雅报错）→ `ALL_13_TESTS_PASSED`
- **交付轨迹**：
  - 已修改 `/Users/kael/Library/Services/hammerspoon/v3/actions/wallpaper_action.lua`（新增 `_G.swapWallpapers`、`M.swapWallpapers`、`M.getOrderedScreens`、HTTP Bus 动作 `swapWallpapers`；该路径被仓库 `.gitignore` 忽略）。
  - 已同步新增块至 `/Users/kael/Projects/taichi_launcher/Sources/TaiChi/Resources/Hammerspoon/actions/wallpaper_action.lua`（保留既有 `fix_wallpaper_target_screen_mapping_003` 与 `defaultWallpaperDir` 差异，未重启 TaiChi 进程）。
  - 未自动重载 Hammerspoon，按需使用 `ctrl+cmd+r` 重载生效。
