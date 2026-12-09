---
id: browser_top_queue_and_right_drawer_008
title: 顶部队列式标签条、MRU 关闭回退与右侧滑出标签面板
status: in_review
priority: high
tags:
- phase1
- browser
- ui
- ux
session: conversation://01ac71a0-1a29-45c6-be43-0e7725eea3e4
---

# 顶部队列式标签条、MRU 关闭回退与右侧滑出标签面板

## 变更概述
- 新增纯值类型状态机 `TabStripQueue`（`Sources/CurioCore/Browser/TabStripQueue.swift`），实现上限 8 个标签的队列式顶部标签条（新开或从右侧面板重新激活被顶出标签时入队并顶出最早项、不关闭标签，条内点击保持原位不跳动）与 MRU 访问历史栈（关闭当前标签精准回退至上一个访问过的标签并确保其可见于顶部标签条）。
- 重构 `BrowserSessionManager`、`CurioAppState`、`BrowserWorkspaceView` 与 `CurioRootScene`：
  - 彻底移除左侧固定栏与浮在网页上的遮挡按钮；
  - 顶部单行精简标签条（`38pt`）：最左侧放后退/前进/刷新按钮，中间受限总宽均分展示最多 8 个队列标签，最右侧放 `+`（弹出空地址输入框，提交先走全量已开标签去重复用逻辑）与右侧滑出面板按钮（带总标签数角标）；
  - 右侧滑出面板（`286pt`）：展示全部已开标签（保留 1688/淘宝厂家聚合与首页防误归组），每行提供一键复制地址按钮（`doc.on.doc` -> 鼠尾草绿 `checkmark` 反馈）；最底部固定单行纯图标无文字快速商城入口（1688 / 淘宝 / 天猫 / 京东）。
- 新增 `Tests/CurioCoreTests/TabStripQueueTests.swift` 6 项专项测试。

## 验证结论
- **质量与功能验证**（复用 `dev` 沙盒单测与构建，未重复重跑）：
  - `DEVELOPER_DIR="/Applications/Xcode.app/Contents/Developer" swift build`：`Build complete! (5.04秒)`，0 error / 0 warning。
  - `DEVELOPER_DIR="/Applications/Xcode.app/Contents/Developer" swift test`：`Test run with 44 tests in 5 suites passed after 0.192 seconds.`（44/44 通过，含 6 项新队列/MRU 测试）。
  - `bash scripts/build_app.sh`：Release 构建 `42.90秒`，`codesign --verify --verbose=2` 通过，`codesign -d --entitlements -` 确认 Non-App-Sandbox，`plutil` 确认 `CFBundleIdentifier == "dev.local.curio"`，`open /Users/kael/Projects/Curio/dist/Curio.app` 退出码 `0` 拉起成功。
- **交付与环境流向**：
  - 本地仓库 `/Users/kael/Projects/Curio`（`main` 分支）：Commit `e2063821d799fffc81a6ac2e8ceef80eb251d753`（6 files changed, 789 insertions(+), 405 deletions(-)，工作树干净）。
  - 应用产物：`/Users/kael/Projects/Curio/dist/Curio.app`。
