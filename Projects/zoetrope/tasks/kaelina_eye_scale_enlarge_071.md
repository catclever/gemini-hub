---
id: kaelina_eye_scale_enlarge_071
title: Kaelina 3D 精模头眼睛等比放大（保持眼型不变）
status: completed
priority: low
tags:
- kaelina
- expression
- head2d
session: conversation://d2ae1ce0-8de5-42cf-8a93-5759200ab8e0
---

# Kaelina 3D 精模头眼睛等比放大（保持眼型不变）

## 变更概述
为用户调整 Kaelina 默认 `3d_anime`（Hunyuan3D-2mv 3D 精模头）动态表情眼部尺寸：保留原有眼型、眼中心与眉形不变，仅按 `eye_scale: 1.1` 等比放大眼眶裁剪路径、眼白、虹膜、上下睫毛及眨眼帧与视线行程。

## 变更文件
- `web/head2d.js`：在 `normalizeHead2DSpec` 新增可选 `eye_scale`（范围 `[0.75, 1.35]`，默认 `1.0`），并在 `renderHybridEye` 中将其统一乘到 `ew`、`eh`、`irisW`、`irisH`，不改动眉毛尺寸与小安配置。
- `web/live_stage_controller.js`：将 `dyn.eye_scale` 纳入 `lastExprKey` 脏更新缓存键。
- `assets/live_parts/live_parts_index.json`：为 `presets.kaelina_curvy.parts.anime_head_3d.dynamic_face_expr` 添加 `"eye_scale": 1.1`。
- `garments/graft_hunyuan_head_3d.py`：同步为 `is_kaelina` 写入 `"eye_scale": 1.1` 以便后续重烘保留。

## 验证结论
- **质量验证**：
  - `.venv/bin/python -m unittest Tests/test_hybrid_2d_head_web.py Tests/test_anime_head_3d.py Tests/test_anime_head_3d_web_033.py Tests/test_neck_sway_rig_frontend.py -v` → **27/27 OK (2.006s)**。
  - Node ESM 等比数学核验：`sclera_ratio_x=1.1`, `sclera_ratio_y=1.1`, `sclera_center_drift=0`, `iris_ratio_w=1.1`, `iris_ratio_h=1.1`, `lash_ratio_w=1.1`, `lash_ratio_h=1.1`, `brow_unchanged=true`, `xiaoan_unchanged=true`。
  - Chrome 实测（`http://127.0.0.1:18090/`，Live 2.0 `3d_anime` + `bust_closeup` + `1.65×`）：平静/惊讶/冷冽女王/眨眼四态均无报错与裁切，眼眉/刘海/鬓角留白自然。
- **交付状态**：本地工作区已修改生效，未执行 `git commit/push`。

## 验证结论
- [x] 核心逻辑已实现并通过验证
