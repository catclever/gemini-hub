---
id: video36_main_garden_and_studio_workbench_047
title: 完成主庭院 36F 集成、PsyGardenBridge 协议及 Botanist Studio 360° 工坊
status: completed
priority: high
tags:
- godot4
- video36
- bridge
- botanist-studio
session: 5d790e93-04e6-43ef-b03b-bd7f64dac343
---

# 完成主庭院 36F 集成、PsyGardenBridge 协议及 Botanist Studio 360° 工坊

## 变更概述
- **路线 1（主庭院 36F + 图鉴手植 + 详情卡 + `window.PsyGardenBridge`）**:
  - `godot/Garden.gd` & `godot/Plant.gd`：自动装载 `video36_index.json`，常规 36 株混编庭院优先播撒已发布 36F 物种并保持 `atlas_root_w` 换算与 2.5D 非重叠碰撞；支持点击/长按拾取与金色高亮、手植地面椭圆实时预览、`LAB_ASSET_VER = "047"` 与 Strict ASCII；实现 `handle_bridge_command()` / `_emit_js_event()`（UTF-8 Base64 `Marshalls.utf8_to_base64`）。
  - `src/light_demo.html`：新增 `<dialog id="catalogDrawer" popover="manual">`、`<dialog id="plantInspector" popover="manual">`、`#plantingBanner` 与 `window.PsyGardenBridge` API（`spawnPlant`, `setPlantingMode`, `clearGarden`, `randomGarden`, `setOrbit`, `setWeather`, `getState`, `on`, `send`），保留 `033` 跨页导航断言与 `src/styles.css` 零修改。
- **路线 3（Botanist Studio 360° 立体转盘工坊）**:
  - `tools/botanist_studio.py` & `tools/plant_video36_pipeline.py`：升级 `ThreadingStudioServer`，新增 `/api/video36/list`、`/api/video36/jobs`、`/api/video36/jobs/<job_id>`、`/api/video36/file/<plant_id>/<filename>`、`/api/video36/run`（并发 `409` 锁）、`/api/video36/publish`（非破坏性 `published` 切换）以及 `<dialog id="video36Dialog" closedby="any">` 36 帧 Canvas 预演与阶段调度 UI。
- **测试覆盖**：更新 `Tests/test_godot_video_gallery_045.py`（`047`），新增 `Tests/test_godot_video36_main_garden_047.py` 与 `Tests/test_botanist_studio_video36_048.py`。

## 验证结论
1. **质量验证（Web 编译打包 + 9 套件 23 项单测 + HTTP 检查）**：
   - PVE Godot 4 Web `--export-pack` 打包完成：`src/godot_web/index.pck` 与 `src/godot_web/index.html` 字节映射已更新。
   - PVE 单次全量执行：`tools/.venv/bin/python -m unittest -v Tests/test_godot_video36_main_garden_047.py Tests/test_botanist_studio_video36_048.py Tests/test_godot_video_gallery_045.py Tests/test_godot_video_turntable_043.py Tests/test_godot_turntable_lab_042.py Tests/test_godot_courtyard_camera_038.py Tests/test_godot_perspective_depth_037.py Tests/test_godot_manifest_integration_033.py Tests/test_asset_soft_disable_032.py` -> **`Ran 23 tests in 10.008s` · `OK`**。
   - HTTP 状态校验：`http://127.0.0.1:18088/light_demo.html` (`200`)、`godot_web/index.pck` (`200`)、`assets/turntable_lab/video36_index.json?v=047` (`200`)；`git diff --name-only src/styles.css src/assets/plants/manifest.json tools/root_anchor_calibrator.py` 输出为空。
2. **交付追踪（Git + Mutagen + 元数据同步）**：
   - PVE `main` 提交：`f09a799`（`feat(route1,route3): integrate 36F main courtyard, PsyGardenBridge, and Studio 360 workbench`，10 files changed）并成功推送 `origin/main`（`e21ad83..f09a799`）。
   - Mutagen 双向同步 PVE -> Mac 已完成；知识库卡片 `kb/video36_main_courtyard_bridge_and_studio_workbench.md` 与 `git_status.md` 已同步。
   - PVE `18087`（Botanist Studio）遵循 `dev-server` 按需启停规范未自动重启，待用户确认后重启生效。
