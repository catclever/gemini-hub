---
id: tighten_menubar_collapser_divider_spacing_036
title: 收窄菜单栏收起器展开态竖线与箭头间距
status: completed
priority: low
tags:
- menubar
- collapser
- ui
session: 1bd62f7b-6920-4281-92a4-42d24fcc45ca
---

## 修改内容
微调 `Sources/TaiChi/Island/MenuBarCollapserManager.swift`，大幅收窄展开态下竖线分隔符 `|` 与箭头 `›` 之间的距离：
- `expandedDividerWidth` 从 `14.0` 收窄至 `4.0`；
- `toggleItemWidth` 从 `22.0` 收窄至 `14.0`（叠加 macOS 27 原生左右 `6pt` 内边距后仍有 `26pt` 点击热区）；
- `makeDividerImage()` 将画布收窄为 `4×18`，竖线贴近右侧（`x = 2.5`）紧挨箭头。

## 验证结论
- **质量与签名验证**：
  - `bash build_app.sh` 编译打包成功：`Build complete! (2.74秒)`，退出码 `0`；
  - `MenuBarCollapserManager.swift` 零警告零错误，`codesign --verify --deep --strict TaiChi.app` 校验通过；
  - 遵循 Playbook 未自动重启应用，待用户重启验证视觉间距。
- **交付跟踪**：
  - 修改文件：`Sources/TaiChi/Island/MenuBarCollapserManager.swift`
