---
title: Zoetrope 2D 头模头颈拆层蒙皮与 2.5D 视差微转头规范 (V1.0)
description: Live2D-grade universal 2D head-neck split (`neck_base` + `face_head`),
  cyclic anchor smoothing/roll damping, root-welded cervical spine vertex skinning,
  and 2.5D multi-layer head yaw/pitch parallax spec (1 sampler2D, zero 3D re-bake).
date: '2026-12-14'
---

# Zoetrope 2D 头模头颈拆层蒙皮与 2.5D 视差微转头规范 (V1.0)

## 1. 背景与核心痛点
在 Hybrid 3D-Body × 2D-Art-Head 管线中，若将头部与 2D 脖颈/锁骨斜方肌底座合在同一张刚体贴图（`face_base.png`）并绕脖子中段（`neck_join`）刚体旋转，则每当头部歪斜（`roll_rad`），枢轴以下的脖颈根部与斜方肌会反向翘起并横向滑过静止的 3D 锁骨，同时半透明羽化边缘扫过底层 3D 颈窝 AO 会引起肉眼可见的发暗或“疑似穿模”感。

## 2. 通用标准架构（对全角色/全服装生效，零 Blender 重烘）

### 2.1 自动弧形下颌线拆层 (`contracts/build_cel_wardrobe_sheets.py`)
- 入口：`split_head_and_neck_layers(head_pack_dir, *, output_dir=None)`（CLI `--split-head-neck --heads-dir <dir>`）。
- 保留原 `face_base.png` 不动以维持 100% 向后兼容，额外生成两张 `1024×1024` 非预乘（`premultiplied_alpha: false`）直通 Alpha 图层：
  1. **`face_head.png`**：沿实际赛璐璐下颌轮廓曲线 `y_jaw(x)` 精确保留下颌线及以上头部区域（`1.5px` 抗锯齿羽化），彻底清空下脖颈与斜方肌区域像素。
  2. **`neck_base.png`**：保留下脖颈与斜方肌羽化底座与原图逐像素一致，并将颈柱向上延伸约 `44px` 藏于下颌后方（无下颌描边残留，附带自然凹弧下颌投影），确保 `±5°` 歪头与 2.5D 位移下颌与脖子之间永远零裂隙。
- `head_2d_spec.json` 增补可选契约字段：
  - `layers.neck_base`、`layers.face_head`
  - `anchors.skull_pivot`（解剖学颅底 `C1/C2` 旋转枢轴，默认为 `[neck_join[0], chin_y - 0.020]`）
  - `qa_metrics.head_neck_split = true`

### 2.2 16 帧循环锚点平滑与 2.5D 姿态提取 (`garments/export_head_anchors.py`)
- 入口：`smooth_and_extract_head_pose_2d(raw_frames, *, roll_damping=0.38, max_roll_rad=0.036, yaw_scale=0.22, max_yaw=0.65, max_pitch=0.35)`。
- 使用 2-pass 环形 3-tap `[0.25, 0.5, 0.25]` 滤波确保 `frame 15 <-> frame 0` 循环收尾绝对连续；保留原始倾角于 `raw_roll_rad`，将 `roll_rad` 阻尼收敛并限幅至 `±0.036 rad`（约 `±2.06°`），同时从 `(mid_eye_x - neck_join_x)` 与呼吸纵向位移提取归一化 `head_yaw` 与 `head_pitch`。

### 2.3 WebGL2 颈椎根部焊死蒙皮与 2.5D 视差 (`web/shaders.js`, `web/head2d.js`, `web/player.js`)
- 严守 **`HEAD_2D_SPRITE_FRAG_SRC` 仅 1 个 `sampler2D` (`TEXTURE0`)**，零新增 FBO/MRT 采样开销。
- 顶点着色器新增 `u_neckRigParams (chinY, neckBottomY, neckRigMode, skullPivotY)` 与 `u_parallaxParams (yawShiftX, pitchShiftY, yawPersp, unused)`：
  - **`neckRigMode == 1.0` (`neck_base` Pass 2a)**：以 `cervicalW = 1.0 - smoothstep(chinY - 0.012, neckBottomY - 0.020, a_uv.y)` 控制变形，锁骨/斜方肌底端 `cervicalW == 0` 绝对焊死于 3D 躯干（零滑移、零边缘扫过发暗），颈柱顶端柔和随动 `35%` 倾角 + `25%` 横向微跟。
  - **`neckRigMode == 0.0` (头部各层)**：绕 `skull_pivot` 转动并按层施加反向 2.5D 深度视差与水平透视缩放（前刘海/帽前 `+` 视差，五官 Canvas2D 同步微移及左右眼近大远小，后发/兽耳/帽后 `-` 反向视差）。
  - **`neckRigMode == 2.0` (未拆层旧包回退)**：按 `headW` 平滑衰减下脖颈运动，旧资产亦可无缝受益。
