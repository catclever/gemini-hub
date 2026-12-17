---
id: hidden_projects_active_breakout_and_tolerance_125
title: 隐藏项目支持活跃对话脱出、12h容差与刷新后重收集
status: completed
priority: medium
tags:
- sidebar
- ux
- redux
session: conversation://0c71208d-30ee-42a4-a845-b12e787a22ed
---

# 隐藏项目支持活跃对话脱出、12h容差与刷新后重收集

## 任务目标与背景
为侧边栏隐藏项目 (hiddenProjects) 增加“当前活跃/近期容差脱出（Breakout）”机制：
1. 固定 12h 时间容差（12 * 3600 * 1000 ms，无需额外配置项）：lastModMs 在 12h 内的隐藏项目对话不收纳进折叠块，直接保留在原生列表；
2. 活跃脱出与会话级锁定（sessionBreakoutIds 纯内存 Set，不落盘，页面刷新/重启自动清空）：当前正在运行（isRunning / waitingSteps / hasRunningSubagents）或当前打开查看（currentUrlUuid）的隐藏项目对话立即脱出并锁入 sessionBreakoutIds，直到下次刷新才重新评估收纳；
3. 折叠块自动重算：仅未脱出的对话进入 hiddenConvosByProject，折叠摘要条自动锚定于首条仍折叠的对话位置（若全部脱出则不显示空摘要条）；
4. 补挂轻量 Redux store.subscribe（复用 rAF 防抖），确保后台运行状态变化即时触发同步，完成后附带单测与 CDP 活体验证（本轮先不落盘 git，待完成后统一下沉提交）。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量验证**：`13/13` 单元测试通过（`node test_breakout_125.mjs`），合并后 `node --check web/sidebar_project_filter.js` 通过；CDP 热重载实机验证：`reduxAvailable: true`（`240` 条），`overlapCount: 0`，运行中的 `catclever/LoopForge` 会话自动脱出至原生列表并写入 `sessionBreakoutIds`，其余 7 条 >12h 会话折叠为 `7 条对话` 摘要条。
- **交付轨迹**：已同步至 `antigravity-leviosa`，Commit `1863e27`（`main` 推送至 `origin/main`：`731203d..1863e27`）。
