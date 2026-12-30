---
id: fix_thumb_renderer_inverted_winding_purple_tint_093
title: 修复衣橱 3D 缩略图反绕序网格误判背面发紫问题
status: completed
priority: medium
tags:
- wardrobe
- thumbnail
- shader
- bugfix
session: conversation://ffdf8c26-ef7a-4429-8cf3-ff69658ac786
---

# 修复衣橱 3D 缩略图反绕序网格误判背面发紫问题

## 变更概述
修复衣橱 3D 缩略图渲染器中 `top_puff_sleeve.glb` 等绕序反向网格被误判为背面导致衣身发紫的问题（Type 1 Quick Fix）：

### 根因
- 实测 `assets/live_parts/xiaoan_full/top_puff_sleeve.glb` 衣身正面顶点法线正常朝前（`+Z = +0.845`），但三角面绕序为反向（92.1% 面法线朝 `-Z`）；
- `web/garment_thumb_renderer.js` 的 `THUMB_FRAG_SRC` 此前使用 `bool isBack = !gl_FrontFacing;`，导致衣身正面被反转为背面，触发 `shadowTint = vec3(0.76, 0.72, 0.84)`（薰衣草紫）+ `0.82×` 压暗，于是小安奶白泡泡袖在衣橱缩略图里看起来像公主紫色衣身配奶白袖。

### 修复
- 将 `web/garment_thumb_renderer.js` 改用与 Live 2.0 Pass 0 1:1 对齐的视图法线判定：`bool isBack = (Vn.z < 0.0);`。

## 验证结论
- **质量验证**：`node --check web/garment_thumb_renderer.js && uv run python -m unittest Tests/test_workbench_overhaul_059.py -v` -> **10/10 OK** (`1.759s`)。
- **交付追踪**：直接修改 `web/garment_thumb_renderer.js`（Type 1 单行修复）。

## 验证结论
- [x] 核心逻辑已实现并通过验证
