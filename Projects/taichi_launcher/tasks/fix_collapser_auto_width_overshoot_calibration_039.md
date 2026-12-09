---
id: fix_collapser_auto_width_overshoot_calibration_039
title: 修复菜单栏自动隔离宽度超界被系统丢弃的问题并增加右边缘校准
status: completed
priority: high
tags:
- menubar
- macos27
- collapser
- bugfix
session: 1bd62f7b-6920-4281-92a4-42d24fcc45ca
---

## 问题原因
`defaults read` 确认 `menuBarCollapserIsCollapsed = 1`，收起器状态本身处于收起态；失效原因在于上一版 `effectiveCollapsedWidth()` 仅预估右侧图标占 `300pt`（`screenWidth - leadingWidth - 300`）。
实际上在用户的 `1920pt` 屏幕右侧包含 `150pt` 歌词、控制中心、时钟、Wi-Fi、电量与收起按钮共约 `540–560pt`，导致计算出的 `980–1280pt` 隔离宽度超出了实际可用空隙（`~730–1030pt`），再次触发了 macOS 27 `MenuBarAgent` 的 `RemoveOptionalTrailingItemsPass` 把 `spacerItem` 自身淘汰，使左侧图标全部露了出来。

## 修复内容
修改 `Sources/TaiChi/Island/MenuBarCollapserManager.swift`：
1. 新增持久化校准字段 `lastKnownToggleRightOffset`（键 `collapserToggleRightOffset`，安全初值 `560.0`）；
2. 在用户直接左键点击 `•` / `›`（`handleToggleClick -> toggleCollapsedState(calibrateFromClick: true)`）时，根据点击瞬间的 `screen.frame.maxX - loc.x + 16` 自动校准并持久化右侧实际占宽；
3. 更新 `effectiveCollapsedWidth()`：测得前景应用 `AXMenuBar` 宽度后按 `floor(screenWidth - leadingWidth - lastKnownToggleRightOffset - 28.0)` 计算安全宽度（上限 `65%` 屏宽）；AX 未就绪时回退至经过验证的 `39%`（`1920pt` 下约 `748pt`，`450...750pt`）。

## 验证结论
- **质量与签名验证**：
  - `bash build_app.sh` 编译打包成功：`Build complete! (2.55秒)`，退出码 `0`；
  - `MenuBarCollapserManager.swift` 零警告零错误，`codesign --verify --deep --strict TaiChi.app` 校验通过；
  - 遵循 Playbook 未自动重启应用，待用户重启并点一下外接屏 `•` 完成精确校准后实机确认。
- **交付跟踪**：
  - 修改文件：`Sources/TaiChi/Island/MenuBarCollapserManager.swift`
