---
id: dynamic_collapser_width_and_native_overflow_click_sync_038
title: 实现前景菜单自适应隔离宽度及点击系统原生 « 自动消隐空白
status: completed
priority: medium
tags:
- menubar
- macos27
- collapser
- ax
session: 1bd62f7b-6920-4281-92a4-42d24fcc45ca
---

## 需求与背景
解决非刘海屏使用收起器时的两个细节痛点：
1. 切换到菜单较短的前景应用（如 Finder）时，固定比例隔离条无法撑满剩余空隙，导致左侧仍露出几个图标；
2. 用户习惯性直接点击系统原生 `«` 折叠箭头展开时，隔离条未随之收缩而出现一大段空白。

## 实现内容
升级 `Sources/TaiChi/Island/MenuBarCollapserManager.swift`（需已授权的辅助功能 AX 权限）：
1. 新增 `measureFrontmostLeadingMenuWidth()`：应用切换/收起时以 50ms 超时读取前景应用 `AXMenuBar` 实际宽度，结合屏幕总宽动态计算安全隔离宽度（`max(650, min(screenWidth * 0.72, screenWidth - leadingWidth - 300))`），消除短菜单应用漏图标；
2. 拆分全局监听为轻量化 `globalClickMonitor` 与按需开启的 `globalHoverMonitor`，新增 `isNativeOverflowIndicator(atAppKitPoint:)`：当非刘海屏处于收起态且点击顶部 40pt 菜单栏区域命中 `MenuBarAgent` 的 `overflow-indicator` (`«`) 时，立即切换为展开态（隔离条缩为 `4pt`），点击原生 `«` 也不再出现空白，并在自动收起倒计时后重新归位。

## 验证结论
- **质量与签名验证**：
  - `bash build_app.sh` 编译打包成功：`Build complete! (3.71秒)`，退出码 `0`；
  - `MenuBarCollapserManager.swift` 零警告零错误，`codesign --verify --deep --strict TaiChi.app` 校验通过；
  - 遵循 Playbook 未自动重启应用，待用户重启验证原生 `«` 联动与短菜单应用自动填满效果。
- **交付跟踪**：
  - 修改文件：`Sources/TaiChi/Island/MenuBarCollapserManager.swift`
  - 知识库：`macos27_menubar_overflow_ax_sync.md`
