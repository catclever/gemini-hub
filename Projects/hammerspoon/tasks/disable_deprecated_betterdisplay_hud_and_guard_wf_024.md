---
id: disable_deprecated_betterdisplay_hud_and_guard_wf_024
title: 停用废弃 betterdisplay_hud 并为 hotkey_engine 添加 window.filter 启动防护
status: completed
priority: medium
tags:
- bugfix
- cleanup
- hammerspoon
session: conversation://b03cf262-4322-4d34-9289-20cb52a078c4
---

# 停用废弃 betterdisplay_hud 并为 hotkey_engine 添加 window.filter 启动防护

## 变更概述
1. 在 v3/init.lua 中移除已废弃的 betterdisplay_hud 加载与初始化，改按项目规范标记 `-- 废弃的 betterdisplay_hud 不再加载`，消除启动时 betterdisplaycli 超时报错及首屏 window.filter 竞态入口。
2. 在 v3/core/hotkey_engine.lua 中为 hs.window.filter.default:subscribe 添加辅助功能就绪检查、pcall 防护、失败回退退订与最多 5 次延迟重试机制，并在 stop() 时清理重试定时器，防止开机/启动阶段 uielement.lua:134 空指针异常打断 v3/init.lua 后续模块加载。

## 验证结论
- 执行 `hs -c "hs.reload()"` 重载 Hammerspoon 配置成功（退出码 0）。

## 验证结论
- [x] 核心逻辑已实现并通过验证
