---
id: godot_video_360_turntable_atlas_lab_043
title: 基于 Gemini Omni 1.2 Flash 360° 旋转视频切片构建 36 帧雪碧图集原型
status: completed
priority: high
tags: []
session: conversation://5d790e93-04e6-43ef-b03b-bd7f64dac343
---

# 基于 Gemini Omni 1.2 Flash 360° 旋转视频切片构建 36 帧雪碧图集原型

## 任务目标与背景
以孔雀竹芋(plant_0000)全8向参考图调用 gemini-omni-1.2-flash 生成首尾帧闭环的 360° 纯白底匀速旋转视频，经边缘泛洪抠白与逐帧茎基对齐打成 6x6 WebP 图集，在 Godot 庭院新增 Video 36F Lab（Legacy 1-View / 8-Way 3A / 36-Frame Video 同屏对比）。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论 (Dual-Track)
- **质量验证 (Quality Verification)**:
  - **AI 视频生成 & 视觉门控**: 通过 `v1beta` 调用 `gemini-omni-1.2-flash` 传入 `plant_0000`（孔雀竹芋）全部 8 角度 6 槽位参考图生成 4s 720p 24fps 360° 闭环视频（耗时 `66.05s`，96 帧 `1280x720`，`2,334,394B`，Interaction ID `v1_ChdoODBCYS1HQ0NZdnd6N3NQOE95dW1BVRIXaDgwQmEtR0NDWXZ3ejdzUDhPeXVtQVU`）；在 `raw_video_36frames_preview.jpg` 与深鼠尾草绿 `#6f664b` 的 `video_36_contact_sheet.jpg` 上通过双阶段视觉门控（内部枝叶夹角纯白空洞传播抠图清理完成，叶片乳白斑纹零误穿孔，36 帧根锚点锁定 `(110, 212)`、冠高锁定 `188.0px`）；`atlas_36.webp` (`1320x1320` RGBA, `568,750B`) 生成完成。
  - **自动化回归测试 (Single-Run Unit Tests on PVE)**: 执行 `tools/.venv/bin/python -m unittest -v Tests/test_godot_video_turntable_043.py Tests/test_godot_turntable_lab_042.py Tests/test_godot_courtyard_camera_038.py Tests/test_godot_perspective_depth_037.py`，**`Ran 10 tests in 6.103s — OK`**（校验 `.gd`/`.gdshader` 纯 ASCII、`src/styles.css` 未修改、`1320x1320` RGBA WebP 图集与元数据、默认 383 物种/36 植株启动不退化、进入视频转盘对比舱生成 4 株对照植株、0°~350° 遍历全部 36 帧且 `sprite_green.frame == sun_shadow.frame`、`uv_y_range` 与行偏移对齐、`yaw=180` 背面帧保持 `18` 帧差、固定深度高度抖动 `< 0.05px`、退出对比舱恢复 36 株）。
  - **Web 构建与 HTTP 探活**: `GODOT_SILENCE_ROOT_WARNING=1 /usr/local/bin/godot4 --headless --path godot --export-pack Web ../src/godot_web/index.pck` 打包 `870,160B` 并同步更新 `src/godot_web/index.html` 中 `"index.pck":870160` 体积索引与 `src/light_demo.html` (`v=043`)；PVE `http://127.0.0.1:18088/` 实测 `light_demo.html` (`200`, `3093B`)、`godot_web/index.pck` (`200`, `870160B`)、`assets/turntable_lab/plant_0000_video36/atlas_36.webp` (`200`, `568750B`)、`assets/turntable_lab/plant_0000_video36/metadata.json` (`200`, `877B`)。
- **交付链路 (Delivery Trace)**:
  - PVE Canonical `main` 提交 SHA：`b5edc83`（commit: `feat(godot): add 36-frame 360-deg video turntable atlas prototype`，暂未推送 GitHub `origin/main`）；Mutagen 双向同步已 flush 回 Mac；实机预览入口：`http://172.16.51.19:18088/light_demo.html?lab=video36`。
