---
id: leviosa_env_panel_ui_135
title: 实现 Leviosa 侧边栏底部服务管理按钮与极简毛玻璃面板
status: in_review
priority: high
tags:
- ui
- frontend
- leviosa
session: conversation://41f5e0d6-5517-4fcd-8131-f43c09c8fa8b
---

# 实现 Leviosa 侧边栏底部服务管理按钮与极简毛玻璃面板

## 任务目标与背景
在实装目录 `/Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/env_panel.js` 与 `web/main.js` 实现左侧边栏底部 `[data-testid="settings-button"]` 同行右对齐服务按钮及极简毛玻璃面板：默认仅展示运行中与已固定服务（按 `project` 分组），支持 `已注册服务 (N)` 折叠展开与搜索、`📌` 固定、`▶`/`↻`/`⏹` 启停、`🐱` Kitty Attach（纯远端项目 `cwd: '~'` 兜底）及 `✎ 配置` 打开 `services.json`。严格遵循 `kb/dom-manipulation.md` 与防永动机死循环规范。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
1. **质量与功能验证**：
   - `dev` 语法与单测：`node --check web/env_panel_task_135.js web/main_task_135.js web/project_dots_task_135.js web/kitty_companion_task_135.js` 全部通过；`node --test web/test_env_panel_task_135.js` `8 passed, 0 failed`。
   - 合并后静态校验：`cd /Users/kael/Library/Services/taichi/apps/com.google.antigravity && node --check web/main.js && node --check web/env_panel.js && node --check web/project_dots.js && node --check web/kitty_companion.js` 退出码 `0`。
   - CDP 实机验收（`node debug_probe.js --reload` + `--eval`）：`#leviosa-env-button`（28×28）与 `settings-button`（207×32）完美同行右对齐；展开面板（324×149）同步全景壁纸 `.lep-bg-layer`；切换「全部」视图实时渲染 PVE 运行中服务 `[psy_garden] env` 并同步绿点角标 `1`，且 `#lep-batch-row` 与 `#lep-registered-drawer` 默认保持折叠隐藏。
2. **交付与环境流向**：
   - 已合入实装目录 `/Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/`（`env_panel.js`, `main.js`, `project_dots.js`, `kitty_companion.js` 及对应 `.bak.js` 备份），Git 仓库 `/Users/kael/Projects/antigravity-leviosa` 暂未同步（待验收）。
