---
id: leviosa_env_panel_configs_and_footer_switcher_147
title: 实现服务面板右下角服务/配置切换区域及配置文件直达编辑
status: completed
priority: high
tags:
- ui
- worker
- configs
session: conversation://41f5e0d6-5517-4fcd-8131-f43c09c8fa8b
---

# 实现服务面板右下角服务/配置切换区域及配置文件直达编辑

## 任务目标与背景
在 `worker/service_manager_api.js` 与 `web/env_panel.js` 实现配置文件展示与管理：面板右下角改为 `服务 | 配置` 切换区域，右上角新增纯图标按钮打开 `services.json`；配置项支持置顶与全局折叠搜索，本地配置点击直接唤起 `openFileInEditor` 原位编辑，PVE 配置通过 KitiGravity SSH 打开。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
1. **质量与功能验证**：
   - `dev` 单测：`node --check web/env_panel_task_147.js && node --test web/test_env_panel_task_147.js` -> `12 passed, 0 failed, 0 skipped`。
   - 合并后静态校验：`node --check web/env_panel.js` 退出码 `0`。
   - 实机 TaiChi Worker 校验：`curl .../worker/service_manager_api?action=list&includePve=0&nocache=1` 返回 `success: True, has_configs: True, counts: {'running': ..., 'total': ..., 'configs': ...}`。
   - CDP 实机校验：顶栏右上角 `#lep-config-btn` 为纯 SVG 图标（`headerCfgText: ""`）；右下角切换器渲染为 `服务 | 配置`；切到 `配置` 时底部抽屉切为 `▸ 已注册配置 (0)`，Tab 数字红绿角标与服务批量行自动隐藏。
2. **交付与环境流向**：
   - 已合入 `/Users/kael/Library/Services/taichi/apps/com.google.antigravity/worker/service_manager_api.js` 与 `/Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/env_panel.js`（备份 `web/env_panel.bak.js`）。
