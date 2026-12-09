---
id: godot_perspective_depth_scaling_037
title: 为 Godot 4.3 动态光照页增加纵深近大远小透视缩放与实时调节滑块
status: completed
priority: medium
tags:
- godot
- 2.5d
- perspective
- lighting
session: conversation://5d790e93-04e6-43ef-b03b-bd7f64dac343
---

# 为 Godot 4.3 动态光照页增加纵深近大远小透视缩放与实时调节滑块

## 任务目标与背景
在 Godot 4.3 光照试验田 (Plant.gd / Garden.gd) 实现基于屏幕纵深 Y 的近大远小透视缩放（默认 y=140..840 对应 0.75x..1.25x，y=490 为 1.0x），同步缩放植物图层、地面足环、接触阴影、统一投射树影与树冠遮挡走廊，并在左侧 HUD 增加实时 Perspective Depth (0.0~1.5x) 调节滑块，重新导出 Web index.pck。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

- **质量与功能验收 (Quality & Functional Verification)**:
  - 核心功能: 在 `godot/Plant.gd` 中新增 `perspective_scale`、`_cached_base_scale`、`_cached_raw_w/_cached_raw_h/_cached_base_rw`、`set_perspective_scale(p_scale)` 与 `_apply_effective_scale()`，在不改变 7 参 `setup_with_textures` 签名且保留 `offset = -root_anchor` 的前提下同步缩放植物三色图层、地面足环 (`fp_w`/`fp_h`)、接触阴影、统一投射树影与树冠遮挡走廊尺寸；在 `godot/Garden.gd` 中新增 `get_depth_scale(y_pos, strength)`（默认 `1.00x` 强度下 `y=140..840` 线性映射至 `0.75x..1.25x`，中心 `y=490` 为 `1.00x`）、全场景实时更新 `_refresh_all_plants_perspective()`、安全防重叠占地检查，以及左侧 HUD 实时调节滑块 `PerspectiveSlider` (`0.00x ~ 1.50x`)。
  - 测试验证（合并前由 PVE `dev` 跑通新用例，合并至正式路径后一次性跑通全量关联回归）:
    - `tools/.venv/bin/python -m unittest -v Tests/test_godot_perspective_depth_037.py`（PVE `dev` 汇报实测）: **2/2 passed** (1.708s) — 含严格 ASCII `< 128` 校验与 Godot 4.3 无头实机测试（远近缩放比、滑块 `0.00x`/`1.25x` 动态切换、12 株 Demo 与 36 株随机无重叠分布）。
    - `tools/.venv/bin/python -m unittest -v Tests/test_godot_manifest_integration_033.py Tests/test_stem_anchor_and_regen_ingest.py`（合入后一次性回归）: **12/12 passed** (3.539s) — 含 383 清单集成、6 参向后兼容与茎基锚点全套校验。
  - Web 打包与线上端点: Godot 4.3 `--export-pack Web ../src/godot_web/index.pck` 成功导出（`816K`），PVE `http://127.0.0.1:18088/`、`18088/light_demo.html`、`18088/godot_web/index.pck` 均返回 HTTP `200`。
- **交付与环境流向 (Delivery & Environment Trace)**:
  - PVE `/root/Projects/psy_garden` `main` 分支提交 SHA: `a170890`（`4 files changed`，领先 `origin/main` 1 个提交，未推远端）；Mutagen 已双向刷新对齐。
