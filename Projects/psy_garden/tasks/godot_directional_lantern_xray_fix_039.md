---
id: godot_directional_lantern_xray_fix_039
title: 修复 Godot X-Ray 透视为严格方向性（仅淡化灯光前挡树、灯光后方与远处保持实色）
status: completed
priority: medium
tags:
- godot
- xray
- lighting
- fix
session: conversation://5d790e93-04e6-43ef-b03b-bd7f64dac343
---

# 修复 Godot X-Ray 透视为严格方向性（仅淡化灯光前挡树、灯光后方与远处保持实色）

## 变更概述
将 Godot 光照页 X-Ray 透视由“全局树冠重叠淡化 + 灯光周围全消隐”改为“严格以鼠标灯光为界的方向性局部透视”：仅挡在镜头与灯光之间（y > light.y + 6）且树冠实际覆盖灯光区域的植物渐变至 0.32，处于或位于灯光后方（y <= light.y + 6）及远离灯光的植物保持 1.0 实色。

## 验证结论
- [x] 核心逻辑已实现并通过验证

## 验证结论

- **质量与功能验收 (Quality & Functional Verification)**:
  - 代码改造: 在 `godot/Garden.gd` 新增 `_test_mouse_override` 与纯函数 `compute_lantern_xray_alpha(p, light_pos)`，替换 `_process(delta)` 中的 X-Ray Pass：`p.global_position.y <= light_pos.y + 6.0`（位于灯光处及灯光更远后方）或水平/树冠不遮挡灯光的植物恒返回 `1.0`；仅挡在镜头与灯光之间（`p.global_position.y > light_pos.y + 6.0` 且上层树冠覆盖灯光位置）平滑渐变至 `0.32`，关闭全局非灯光区 X-Ray。
  - 无头回归验证:
    - `tools/.venv/bin/python -m unittest -v Tests/test_godot_courtyard_camera_038.py Tests/test_godot_perspective_depth_037.py`: **4/4 passed** (`2.544s`) — 实测验证挡在灯前的 `p_front` 淡化至 `<= 0.40`，位于灯后 `p_behind`、灯处 `p_at`、远离灯区 `p_far_away` 全数保持 `>= 0.99`，灯光移至 `p_front` 前方后立即恢复实色 `>= 0.99`，`X-Ray Peek: OFF` 正常关闭。
  - Web 打包与线上端点: Godot 4.3 `--export-pack Web ../src/godot_web/index.pck` 导出成功（`828K`），PVE `http://127.0.0.1:18088/light_demo.html` 与 `http://127.0.0.1:18088/godot_web/index.pck` 均返回 HTTP `200`。
- **交付与环境流向 (Delivery & Environment Trace)**:
  - PVE `/root/Projects/psy_garden` `main` 分支提交 SHA: `c0781e4`（`3 files changed`，领先 `origin/main` 3 个提交，未推远端）；Mutagen 已双向刷新。
