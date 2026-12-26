---
id: restore_split_screen_default_layout_075
title: 恢复默认并排二分屏布局，仅追加衣物与导入动作使用独立浮层面板
status: completed
priority: medium
tags:
- ui-polish
- split-screen
- layout
session: conversation://38cb688f-3a20-4694-90f0-fc79d0dd7280
---

# 恢复默认并排二分屏布局，仅追加衣物与导入动作使用独立浮层面板

## 变更概述
按用户实测反馈恢复默认并排二分屏布局（inspectorOpen=true，右侧 .inspector-panel 为真实 grid 第二列，不再默认收起为单屏），仅保留追加衣物/传画纸/传饰品/AI 提姿态/导入动作 5 个工坊为独立右侧浮层面板；切 Dock 工具保留当前分屏态不强行收起右侧；同步更新 #073 断言。
## 验证结论
- 运行 Tests.test_focus_stage_and_stroke_073 与 Tests.test_workbench_overhaul_059 全部通过。

## 验证结论
- [x] 核心逻辑已实现并通过验证
