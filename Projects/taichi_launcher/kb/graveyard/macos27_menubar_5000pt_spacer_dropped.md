---
title: macOS 27 MenuBarAgent 下禁止使用 5000pt/10000pt 超宽菜单栏隔离条
description: 记录 macOS 27 MenuBarAgent 会淘汰 5000pt 超宽 NSStatusItem 隔离条本身而保留左侧图标的防坑经验与屏幕自适应宽度规范。
date: '2026-11-24'
---

# macOS 27 `MenuBarAgent` 下禁止使用 `5000pt/10000pt` 超宽菜单栏隔离条

## 1. 试图解决什么问题
在非刘海屏幕（如外接显示器）上，通过设置一个宽的透明 `NSStatusItem` 隔离条把左侧菜单栏图标推离屏幕或折叠隐藏。

---

## 2. 失败的方案是什么
- **做法**：沿用 macOS 11–15（Hidden Bar 等经典方案）的做法，将隔离条 `spacerItem.length` 设为 `5000.0`（或 `10000.0`）。
- **现象**：在 macOS 27.2.1 (`MenuBarAgent`) 下，点击收起后**只有隔离条自己从菜单栏上消失，而原本位于隔离条左侧的其他 App 图标纹丝不动、完全没有被收起**。

---

## 3. 为什么失败
- `MenuBarAgent` 的 `MenuBarOverflowComponent` 布局管线包含 `RemoveOptionalTrailingItemsPass`：
  - 当单个状态栏项宽度超过整个屏幕可用菜单栏空间（例如 `5000pt > 1920pt`）时，`MenuBarAgent` 判定该超大项根本放不下，**直接将该隔离条自身淘汰/跳过渲染**，并继续保留它左侧体积较小的图标；
  - 同时，也不得通过 `spacerItem.isVisible = false` 来对刘海屏让位，否则 `MenuBarAgent` 会注销该项的全部 12 个 Scene（`Unregistering scene:`），导致再显示时槽位丢失或被推入溢出区。

---

## 4. 正确做法
1. **将隔离条宽度限制在屏幕可容纳的虚拟刘海范围内**：
   - 启用自适应宽度 `collapserAutoWidth`：取目标非刘海屏总宽度的约 `40%` 并钳位在 `500...1200pt`（例如 `1920pt` 屏上为 `768pt`），同时保留 `300...1400pt` 手动微调滑块；
   - 该宽度能稳稳留在 `MenuBarAgent` 布局内，迫使左侧剩余空间不足从而干净收起左侧图标。
2. **混合双屏下对刘海屏让位时使用 `length = 0`**，保持 `isVisible = true` 以保留 `MenuBarAgent` 的 Scene 槽位。
