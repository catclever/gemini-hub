---
id: env_panel_move_config_btn_next_to_registered_149
title: 将配置图标按钮移至已注册服务/配置按钮旁
status: completed
priority: low
tags:
- ui
- polish
- leviosa
session: conversation://41f5e0d6-5517-4fcd-8131-f43c09c8fa8b
---

# 将配置图标按钮移至已注册服务/配置按钮旁

## 变更概述
将编辑当前项目 `services.json` 的纯图标按钮 `#lep-config-btn` 从顶栏右上角移至底栏左侧 `.lep-footer-left`，紧邻 `▸ 已注册服务 / 已注册配置` 折叠按钮右侧。

## 验证结论
- [x] 核心逻辑已实现并通过验证

## 验证结论
1. **质量与功能验证**：
   - `node --check web/env_panel.js` 退出码 `0`。
   - CDP 实机校验：`inFooterLeft: true`, `adjacentToToggle: true`, `inHeader: false`, `#lep-config-btn` 尺寸 `22×22` 紧邻 `#lep-registered-toggle` 右侧。
2. **交付与环境流向**：
   - 已直接修改实装文件 `/Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/env_panel.js`（未修改 Git 仓库）。
