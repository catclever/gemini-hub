---
id: update_collapser_collapsed_icon_to_dot_037
title: 将菜单栏收起器收起态图标替换为极简圆点避免与系统箭头撞脸
status: completed
priority: low
tags:
- menubar
- collapser
- ui
session: 1bd62f7b-6920-4281-92a4-42d24fcc45ca
---

## 修改内容
在 `Sources/TaiChi/Island/MenuBarCollapserManager.swift` 中将菜单栏收起器收起态的按钮图标从 `chevron.left` (`‹`) 替换为极简模板圆点图标 `makeCollapsedDotImage()`（`10×18` 画布内 `5.5pt` 圆形，`isTemplate = true`），避免与 macOS 27 原生折叠箭头 `«` 视觉撞脸（呈现为清爽的 `« •`）。展开态继续保持 `| ›`。

## 验证结论
- **质量与签名验证**：
  - `bash build_app.sh` 编译打包成功：`Build complete! (2.94秒)`，退出码 `0`；
  - `MenuBarCollapserManager.swift` 零警告零错误，`codesign --verify --deep --strict TaiChi.app` 校验通过；
  - 遵循 Playbook 未自动重启应用，待用户重启验证视觉效果。
- **交付跟踪**：
  - 修改文件：`Sources/TaiChi/Island/MenuBarCollapserManager.swift`
