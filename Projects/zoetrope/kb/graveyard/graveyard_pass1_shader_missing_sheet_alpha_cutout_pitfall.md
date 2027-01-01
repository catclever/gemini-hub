---
title: 'Pass 1 主舞台着色器遗漏 sheetBase.a 导致 #051 镂空贴图显灰块 (#111)'
description: 'web/shaders.js Pass 1 ignored sheetBase.a, rendering #051 cutout_alpha=true
  dilated bleed RGB as opaque patches instead of discarding to show 3D skin (#111).'
date: '2027-01-01'
domain: wardrobe_stacking_ui_physics
---

在主舞台 Pass 1 片元着色器 `web/shaders.js:evaluateZoetropeForeground` 中，此前 `res.alpha` 仅乘以 `smoothCov * wetAlpha * headCutAlpha` 而遗漏了 `sheetBase.a`（尽管缩略图 `web/garment_thumb_renderer.js:87` 已实现 `base.a < 0.05` 丢弃）。导致 `#051` 生成的 `cutout_alpha=true` 服装（如镂空水滴洞、交叉带间露肤三角、蕾丝洞）在主舞台上会把扩张出来的边缘 RGB 当成 100% 不透明布料（灰褐色色块）渲染而非透出底层 3D 皮肤。修复：对 `!isBodyBase` 计算 `sheetAlpha = clamp(sheetBase.a, 0.0, 1.0)`，`< 0.04` 置 `res.torn = true` 丢弃，并乘入 `res.alpha`（不增采样器，对全不透明内置画纸零影响）。
