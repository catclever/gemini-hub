---
id: remove_invalid_fullhide_collapser_mode_and_auto_width_035
title: 移除 macOS 27 无效的 5000pt 收起模式并默认按屏幕自适应隔离宽度
status: completed
priority: medium
tags:
- menubar
- macos27
- collapser
- cleanup
session: 1bd62f7b-6920-4281-92a4-42d24fcc45ca
---

## 背景
实测确认 macOS 27 `MenuBarAgent` 的 `RemoveOptionalTrailingItemsPass` 会跳过 `5000pt` 超宽隔离条（导致只有隔离条自己隐藏，左侧图标不收起），而第二个模式（屏幕可容纳的虚拟刘海宽度）可以干净收起左侧图标。

## 修改内容
1. `Sources/TaiChi/Models.swift`：移除无效的 `collapserMode`（`fullHide`），新增 `collapserAutoWidth: Bool`（默认 `true`），保留 `collapserVirtualNotchWidth`（默认 `750.0`）用于手动微调；
2. `Sources/TaiChi/Island/MenuBarCollapserManager.swift`：
   - 移除 `5000pt` 全宽模式代码与菜单项；
   - 新增 `effectiveCollapsedWidth()`：开启自动适配时按非刘海屏宽度 `40%` 自动计算（钳位 `500...1200pt`，`1920` 屏下为 `768pt`）；关闭时使用用户滑块值（`300...1400pt`）；
   - 右键菜单简化为勾选式「自动适配隔离宽度」。
3. `Sources/TaiChi/SettingsView.swift`：将模式选择器替换为「自动适配屏幕隔离宽度」开关 + 手动滑块。

## 验证结论
- **质量与签名验证**：
  - `grep -rn "collapserMode\|fullHide" Sources/` 确认零残留；
  - `bash build_app.sh` 编译打包成功：`Build complete! (5.63秒)`，退出码 `0`；
  - `MenuBarCollapserManager.swift`、`Models.swift`、`SettingsView.swift` 零警告零错误，`codesign --verify --deep --strict TaiChi.app` 校验通过。
  - 遵循 Playbook 未强行重启应用，待用户重启验证。
- **交付跟踪**：
  - 修改：`Sources/TaiChi/Models.swift`、`Sources/TaiChi/Island/MenuBarCollapserManager.swift`、`Sources/TaiChi/SettingsView.swift`
  - 公墓记录：`graveyard/macos27_menubar_5000pt_spacer_dropped.md`
