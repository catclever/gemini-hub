---
id: add_paper_swap_command_029
title: Add paper.swap() unified command alias in paper_client.lua
status: completed
priority: low
tags:
- wallpaper
- api
- taichi
session: conversation://79cfa02a-d63d-4eb9-b9df-b4f38d70762f
---

# Add paper.swap() unified command alias in paper_client.lua

## 任务目标与背景
在 paper_client.lua（及 TaiChi 托管模板）新增 _G.paper.swap(arg1, arg2) 统一入口，委托调用 v3.actions.wallpaper_action.swapWallpapers，与 paper.change() / paper.previous() / paper.save() 保持一致。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量验证**：
  - `luajit -bl /Users/kael/Library/Services/hammerspoon/v3/core/taichi_client/paper_client.lua > /dev/null` → `PAPER_CLIENT_SYNTAX_OK`
  - `luajit -bl /Users/kael/Projects/taichi_launcher/Sources/TaiChi/Resources/Hammerspoon/core/taichi_client/paper_client.lua > /dev/null` → `TEMPLATE_PAPER_CLIENT_OK`
  - `luajit` 模拟 `v3/init.lua` 加载顺序测试（先加载 `wallpaper_action.lua` 再加载 `paper_client.lua`，验证 `paper.swap()` 与 `paper.swap(screenA, screenB)` 正常可用且与 `paper.change` 等共存）→ `PAPER_SWAP_TEST_PASSED`
  - `cd /Users/kael/Projects/taichi_launcher && ./build_app.sh` → `Build complete! (4.29秒)`，`TaiChi Self-Signed` 签名与 `codesign --verify --deep --strict` 通过。
- **交付轨迹**：
  - 已更新 `/Users/kael/Library/Services/hammerspoon/v3/core/taichi_client/paper_client.lua` 与 `/Users/kael/Projects/taichi_launcher/Sources/TaiChi/Resources/Hammerspoon/core/taichi_client/paper_client.lua`，新增 `_G.paper.swap(arg1, arg2)`，并重新打包 `/Users/kael/Projects/taichi_launcher/TaiChi.app`。
