---
id: godot_courtyard_pitch_xray_and_orbit_038
title: 升级 Godot 2.5D 高俯角枯山水地面、前景遮挡半透明消隐与庭院环绕旋转视角
status: completed
priority: high
tags:
- godot
- camera
- 2.5d
- xray
- orbit
session: conversation://5d790e93-04e6-43ef-b03b-bd7f64dac343
---

# 升级 Godot 2.5D 高俯角枯山水地面、前景遮挡半透明消隐与庭院环绕旋转视角

## 任务目标与背景
实现 A+C+D 视角升级：(A) 默认俯角比提升至 0.76 (~50°) 并提供 Camera Pitch 滑块与透视联动的枯山水砂纹/石框地面；(C) plant_foliage.gdshader 上冠渐隐 xray_alpha，前排高树遮挡后排或提灯靠近时自动平滑半透明；(D) 保存庭院世界坐标 (wx, wy)，支持 Q/E 键、右键拖拽、45° 快捷步进与滑块 360° 旋转庭院，实时重算透视缩放、YSort 遮挡与太阳树影方位。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

- **质量与功能验收 (Quality & Functional Verification)**:
  - 核心功能 (`A + C + D`):
    - **A（高俯角 + 透视枯山水地面）**：`godot/Garden.gd` 将默认庭院纵深压缩比 `DEFAULT_PITCH_RATIO` 从 `0.55` 提升至 `0.76`（约 `50°` 斜俯视），新增 `Camera Pitch` 滑块 (`0.50~0.88`) 联动全部植物 `GroundShadowPlane.scale.y` 与地面椭圆足环；并在 `z_index = -80` 处构建 `ZenGround` (`_draw_zen_ground`)，用统一投影公式绘制同心枯山水砂纹（6 圈）、透视庭院网格与边框，适应昼/夜/暗光亮度。
    - **C（动态前景 X-Ray 透视消隐）**：`godot/plant_foliage.gdshader` 新增 `xray_alpha` 并在 `fragment()` 通过 `smoothstep(0.08, 0.36, h_norm)` 保持茎基落地不透明、渐变半透明上冠；`godot/Garden.gd` 每帧检测高树前景遮挡（默认 `0.48`，提灯距离后排 `< 160px` 时平滑降至 `0.34`）并提供 `X-Ray Peek: ON/OFF` 按钮。
    - **D（360° 庭院环绕旋转）**：`godot/Plant.gd` 保存庭院坐标 `courtyard_pos` (`has_courtyard_pos`)，`godot/Garden.gd` 通过 `project_courtyard_point` / `screen_to_courtyard` 实时重算旋转后的位置、`YSort` 遮挡顺序、纵深 `perspective_scale` 与太阳方位角（`sun_angle_deg + orbit_angle_deg`），支持 `Q`/`E` 键盘、鼠标右键拖拽、`<< Q 45` / `Reset 0` / `45 E >>` 按钮及 `-180°~180°` 滑块。
  - 测试验证:
    - `Tests/test_godot_courtyard_camera_038.py`（PVE `dev` 对等草稿实测）: **2/2 passed** (`1.721s`) — 验证严格 ASCII、正逆投影往返误差 `< 0.01px`、`0.76` 高俯角与 `ZenGround`、`180°` 旋转前后交换与透视重算、动态前景 X-Ray 渐变淡化与开关恢复、及俯角滑块联动。
    - `Tests/test_godot_perspective_depth_037.py` (`2`) + `Tests/test_godot_manifest_integration_033.py` (`4`) + `Tests/test_stem_anchor_and_regen_ingest.py` (`8`)（合并至正式路径后一次性回归）: **14/14 passed** (`5.009s`)。
  - Web 打包与线上端点: `src/godot_web/index.pck` 导出成功（`827K`），PVE `http://127.0.0.1:18088/`、`18088/light_demo.html`、`18088/godot_web/index.pck` 均返回 HTTP `200`。
- **交付与环境流向 (Delivery & Environment Trace)**:
  - PVE `/root/Projects/psy_garden` `main` 分支提交 SHA: `bfca8b9`（`5 files changed`，领先 `origin/main` 2 个提交，未推远端）；Mutagen 已双向刷新。
