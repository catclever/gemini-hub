---
id: panel_switcher_search_and_new_chat_sync_156
title: Add search input to panel project switcher and sync host project selection
  on New Chat page
status: in_review
priority: medium
tags:
- panel
- project-switcher
- search
- new-chat
- ui
session: conversation://4282f618-0b6a-49c7-a16e-c9884bc4f2c4
---

# Add search input to panel project switcher and sync host project selection on New Chat page

## 任务目标与背景
在任务面板左上角项目切换器（`web/panel_inject.js`）中新增两项优化：
1. **输入搜索过滤**：在 `#leviosa-pm-switcher-dropdown` 顶部新增紧凑搜索输入框，展开后自动聚焦、忽略大小写实时过滤项目列表（保留主题色圆点与 `active/backlog` 计数），支持 `Enter` 选中第一条匹配项、`Escape` 先清空搜索词或收起切换器；不破坏 `max-height: 196px` 可滚动列表体验。
2. **新对话页同步切换宿主项目**：当不在 `/c/<uuid>` 对话页且页面存在 `[data-testid="project-selector-trigger"]` 时，切换面板项目会代理点击原生项目选择器及其匹配项（`[data-testid="project-selector-item"], [data-testid="project-selector-clone-local-item"]`，按 `data-project-name` 精确/大小写无关匹配），切换成功后清除顶栏预览锁，使关闭面板后保留新项目顶栏色；过程中以短暂 CSS 抑制原生弹窗闪屏并在找不到匹配项时安全降级为仅预览模式。普通对话页 `/c/<uuid>` 维持「仅预览 + 关闭面板还原当前会话色」。

涉及文件（Execution Workspace: `/Users/kael/Library/Services/taichi/apps/com.google.antigravity`）：
- `web/panel_inject.js`

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论（待用户实机界面验收）
- **质量与功能验证 (Quality & Functional Verification)**:
  - 复用 `dev` 沙盒验证证据：`node --check web/panel_inject_task_156.js` 通过（Exit Code `0`，`SYNTAX_OK`）；`node /Users/kael/.gemini/antigravity/brain/d07843d8-af62-4748-8d01-050fc23a608b/scratch/test_panel_switcher_156.mjs` 沙盒单测 **5/5 PASSED**（Exit Code `0`），覆盖默认收起微徽章、输入搜索过滤与焦点保留、`fetchProjectsList` 回填不丢焦点、`Enter`/`Escape` 键盘交互、新对话页代理切换宿主项目与成功解除预览锁、原生列表缺项降级提示及 `/c/<uuid>` 对话页严格隔离。
  - 合入后仅执行 `[POST_MERGE_TEST_REQUIRED]` 语法复验：`node --check /Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/panel_inject.js` -> `SYNTAX_OK`（Exit Code `0`）。
- **交付与环境流向 (Delivery & Environment Trace)**:
  - `merger` 已备份原文件至 `web/panel_inject.bak.js`（69063 bytes，SHA-256 `030dcd02...4b41`）并覆盖写入 `/Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/panel_inject.js`（89874 bytes，SHA-256 `0fb5efcd...3e96`），`cmp -s` 字节一致校验通过后已删除草稿。Git 版本库 `/Users/kael/Projects/antigravity-leviosa` 暂未同步。
