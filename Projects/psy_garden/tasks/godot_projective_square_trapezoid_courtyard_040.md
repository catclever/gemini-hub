---
id: godot_projective_square_trapezoid_courtyard_040
title: 修复 Godot 庭院旋转长短边互换，升级真三维针孔单应性对称梯形投影
status: completed
priority: medium
tags:
- godot
- 2.5d
- projection
- fix
session: conversation://5d790e93-04e6-43ef-b03b-bd7f64dac343
---

# 修复 Godot 庭院旋转长短边互换，升级真三维针孔单应性对称梯形投影

## 变更概述
解决旋转庭院时原 1040x720 矩形地面与随机散点范围长短边互换、且单轴 Y 线性投影导致梯形边轻微弯曲的问题：在 godot/Garden.gd 改用对称正方形庭院（COURTYARD_HALF_SIZE = 420.0 / 840x840 双重石框与 6x6 等距网格）配合真三维针孔单应性透视投影（project_courtyard_point / screen_to_courtyard），并令随机花园植物也在对称庭院坐标系内抽样。

## 验证结论
- [x] 核心逻辑已实现并通过验证

## 验证结论

- **质量与功能验收 (Quality & Functional Verification)**:
  - 核心升级: `godot/Garden.gd` 将原非对称矩形地面与散点区域重构为世界空间对称正方形庭院（`COURTYARD_HALF_SIZE = 420.0`，`840x840` 内外石框、`6x6` 均匀 `140px` 方格、枯山水砂环 `[85..375]` 与对称方位于 ±`390`），并将 `project_courtyard_point` / `screen_to_courtyard` 升级为真三维针孔单应性透视投影（$p_{\text{proj}} = p_0 / (1 - m \cdot \text{pitch} \cdot r_y)$ 同时作用于 $s_x$ 与 $s_y$），且令 `generate_random_garden()` 直接在对称世界正方形 `±385` 内采样，彻底消除 `90°` 旋转时的长短边互换与对角透视弯曲，所有任意旋转角均保持笔直真实的远窄近宽等腰梯形/透视菱形。
  - 无头回归验证:
    - `tools/.venv/bin/python -m unittest -v Tests/test_godot_courtyard_camera_038.py Tests/test_godot_perspective_depth_037.py Tests/test_godot_manifest_integration_033.py`: **8/8 passed** (`3.302s`) — 实测验证正逆单应性往返 `< 0.01px`、`w_bot / w_top > 1.45` 梯形张力、`0°` 与 `90°` 旋转后梯形上底/下底/高度误差 `< 0.01px`（零长短切换）、`35°` 旋转边共线直线性误差 `< 0.05px`，及全部 36 株植物生成无重叠。
  - Web 打包与线上端点: Godot 4.3 `--export-pack Web ../src/godot_web/index.pck` 导出成功（`828K`），PVE `http://127.0.0.1:18088/light_demo.html` 与 `http://127.0.0.1:18088/godot_web/index.pck` 均返回 HTTP `200`。
- **交付与环境流向 (Delivery & Environment Trace)**:
  - PVE `/root/Projects/psy_garden` `main` 分支提交 SHA: `e21ad83`（`3 files changed`，领先 `origin/main` 4 个提交，未推远端）；Mutagen 已双向刷新。
