---
id: fix_collapser_divider_disappear_after_collapse_034
title: 修复菜单栏收起器收起后竖线分隔符不再出现的问题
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
通过系统日志与 `UserDefaults` 定位到收起后竖线 `|` 无法再出现的三个原因：
1. 混合双屏下刘海屏让位时将 `spacerItem.isVisible = false`，触发 `MenuBarAgent` 注销该状态项的全部 12 个 Scene（`Unregistering scene:`），再显示时槽位丢失/漂移；
2. 展开态（`isCollapsed == false`）也受 `isYieldingToNotch` 控制而隐藏 `spacerItem`，导致焦点或光标切到刘海屏时竖线被立即隐去且开关箭头状态错位；
3. `spacerBtn.isEnabled = false` 叠加 `0.35` 透明度文本 `"|"` 造成二次变暗几乎不可见。

## 修复内容
修改 `Sources/TaiChi/Island/MenuBarCollapserManager.swift`：
1. 新增模板矢量竖线图标 `makeDividerImage()`（`1.5pt × 13pt` 圆角竖条，`isTemplate = true`）替代 `isEnabled = false` 半透明字符 `"|"`；
2. 混合双屏让位时保持 `spacerItem.isVisible = true` 并改为设置 `spacerItem.length = 0`，避免 `MenuBarAgent` 注销 Scene；
3. 展开态（`!isCollapsed`）优先级高于让位逻辑，确保点击展开一定清晰显示 `|` 与 `›`；
4. 自动重新收起定时器增加拖拽防护（按住 `⌘` 或鼠标按键按下时延后 5 秒再收起）。

## 验证结论
- **质量与签名验证**：
  - 执行 `bash build_app.sh` 编译并打包完成：`Build complete! (2.58秒)`，退出码 `0`；
  - `MenuBarCollapserManager.swift` 零警告零错误，`build_app.sh` 内置 `codesign --verify --deep --strict TaiChi.app` 门禁校验通过；
  - 遵循 Playbook 未自动重启应用，待用户重启后实机确认。
- **交付跟踪**：
  - 修改文件：`Sources/TaiChi/Island/MenuBarCollapserManager.swift`
