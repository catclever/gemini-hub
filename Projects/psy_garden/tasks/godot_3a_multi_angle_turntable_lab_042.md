---
id: godot_3a_multi_angle_turntable_lab_042
title: 实现 3A 多视角植物转盘立绘实验台（8向生图切片与同屏旋转对比）
status: completed
priority: high
tags: []
session: conversation://5d790e93-04e6-43ef-b03b-bd7f64dac343
---

# 实现 3A 多视角植物转盘立绘实验台（8向生图切片与同屏旋转对比）

## 任务目标与背景
为孔雀竹芋(plant_0000)与曼陀罗(plant_0177)生成垫图一致的8向纯白底转盘立绘并切分校准，在 Godot 2.5D 庭院新增 3A Turntable Lab 同屏对比模式（支持 8向/4向切换与硬切/叠化/微视差弹跳三种过渡手感）。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量与功能验证**：在 PVE 运行 `tools/.venv/bin/python -m unittest -v Tests/test_godot_turntable_lab_042.py Tests/test_godot_courtyard_camera_038.py Tests/test_godot_perspective_depth_037.py`，`Ran 7 tests in 4.511s — OK`（全部 7 项通过：含 `.gd`/`.gdshader` 纯 ASCII、零改动 `src/styles.css`、16 视角索引与茎基 `root_anchor`、8向/4向扇区切换及阴影联动、等深 8 向株高锁定 `< 1.0px` 误差、3 种过渡模式切换无报错）；在 PVE 执行 `/usr/local/bin/godot4 --headless --path godot --export-release Web ../src/godot_web/index.html` 与 `--export-pack Web ../src/godot_web/index.pck` 重新打包为 `867,184` 字节并校验 `src/godot_web/index.html` 体积对齐，验证 `http://127.0.0.1:18088/light_demo.html`、`http://127.0.0.1:18088/godot_web/index.pck`、`http://127.0.0.1:18088/assets/turntable_lab/index.json` 均返回 `HTTP/1.0 200 OK`；并目视核验 `src/assets/turntable_lab/turntable_contact_sheet.jpg` 全部 16 视角根部对齐效果。
- **交付与环境流向**：已在 PVE `main` 分支提交 `c14c314`（`84 files changed`，含 [tools/build_turntable_lab_assets.py](file:///Users/kael/Projects/psy_garden/tools/build_turntable_lab_assets.py)、[godot/Garden.gd](file:///Users/kael/Projects/psy_garden/godot/Garden.gd)、[godot/Plant.gd](file:///Users/kael/Projects/psy_garden/godot/Plant.gd)、[godot/plant_foliage.gdshader](file:///Users/kael/Projects/psy_garden/godot/plant_foliage.gdshader)、[src/light_demo.html](file:///Users/kael/Projects/psy_garden/src/light_demo.html) 及 [Tests/test_godot_turntable_lab_042.py](file:///Users/kael/Projects/psy_garden/Tests/test_godot_turntable_lab_042.py)），当前 `main...origin/main [ahead 1]`，未推送 GitHub；Mutagen 已同步至 Mac，[git_status.md](file:///Users/kael/.gemini/Projects/psy_garden/git_status.md) 与看板 `#042` 已同步闭环。
