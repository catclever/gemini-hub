---
title: Zoetrope 版型原型驱动双方向有机布料撩起/多向褪下与 Live 2.0 换装连续滑块规范 (#034)
description: '#034 Archetype-driven dual-direction (front+back) lift & multi-direction
  (center/left/right) undress cloth engine (22/22 posed arm 0-clip), #030 Live cascade
  + spatial COLOR_0.g fold-AO, Live worn-sheet preservation, 10-ellipsoid forearm
  GPU pushout, and Wardrobe card continuous sliders.'
date: '2026-12-17'
---

# Zoetrope 版型原型驱动双方向有机布料撩起/多向褪下与 Live 2.0 换装连续滑块规范 (#034)

## 1. 背景与解决的核心问题
在 `#028` / `#030` / `#031` / `#032` 建立 Live 2.0 实时骨骼 G-Buffer 与逐角色物理布料的基础上，本规范彻底解决：
1. **360° 均匀提拉“救生圈”与“飞碟领”**、以及公主 `kaelina_curvy` 上衣撩起越过脖根的问题；
2. **双方向撩起（前撩 + 后撩）与多向褪下（默认对称平褪/双肩 + 左斜 + 右斜）**；
3. **Live 2.0 裙子褪至中段样式突变**：取消 Live 3D 模式下触发老 `#017` `state_sheet_override` 换贴图，全程锁定所穿变体原版画纸并由 `#032` 实时 3D 背面内衬着色与动态折痕 AO 渲染翻面；
4. **褪下态手臂/小臂穿模**：后端全 22/22 服装×预设 `idle_breathe` 摆臂零穿模校正 + GPU 10 椭球（补齐左右小臂 + 真实骨骼段轴对齐）双重兜底。

## 2. 零硬编码版型原型引擎（`garments/cloth_sim.py`）
按 `get_garment_cloth_archetype(part_id)` 驱动 5 大版型原型（`separates_bottom`、`pullover_top`、`strapless_band`、`one_piece`、`front_open_top`），结合人体与网格地标，未来加新衣服无需新增物理代码；并支持 `--preserve-lifts` 增量重算褪下态而不改动已验收的前/后撩起形态。

### 2.1 双方向前/后撩起（`direction = "front" | "back"`）
- **锁骨 / 后颈安全红线（`compute_below_collarbone_ceiling_z`）**：上衣/抹胸/连衣裙前后撩最高点统一限制在 `neck_z - 0.042 * scale_h` 以下（`xiaoan_full <= 1.319m`，`kaelina_curvy <= 1.422m`），肩带保持原位。
- **方案 A：双手捏角翻掀**：前撩（`state_hem_lift_1..5`）向 `-Y` 外翻露里衬、后摆低垂；后撩（`state_back_hem_lift_1..5`）向 `+Y` 外翻露里衬（裙装中后微拱兼顾狐尾根部避让）、前摆低垂。

### 2.2 多方向褪下与 22/22 摆臂 0 穿模
- **裙装（`bottom_skirt_a_line` / `pleated_long` / `pencil`）**：默认 `state_half_off` / `state_mid_thigh` 为水平对称 **平褪**（`tilt_dir="center"`），镜像新增 `state_waist_tilted_left/right`、`state_mid_thigh_left/right`（`左斜 / 右斜`），并保留向后兼容的 `state_waist_tilted_hem_peek`。
- **抹胸（`inner_top_tube_top`）**：默认 `state_strapless_drop` 对称平落，镜像新增 `state_strapless_drop_left/right`。
- **上衣 / 连衣裙 / 开衫**：默认 `state_half_off` / `state_arm_crook` 对称 **双肩** 滑落（无袖/细肩带版型通过 `_fold_strap_compact` 内折收纳无飞须，有袖版型沿臂轴内收蓬松度），与 `state_left_shoulder` / `state_one_shoulder`（右斜）清晰分轨。
- **全 22/22 摆臂 0 穿模校正（`_enforce_posed_idle_clearance_for_undress_state`）**：在 `idle_breathe` 摆臂姿态下使用 `use_deform=True` 精确逆 LBS + 多尺度 15 向双壁联合逃逸（7.2–45mm）与 `+0.6mm` 静息余量缓冲，全部 11 件服装 × 双体型达成 `all_posed_idle_zero_clip=True`。

## 3. Live 2.0 级联防穿模、前后分区折痕 AO 与 10 椭球 GPU 外推
- `garments/state_engine.py` & `garments/export_live_assets.py`：接入 `#030` 级联防穿模（Pass A + Pass B，保持 `body_base` 最后导出），自动挂载/导出 `state_back_hem_lift_1..5` 与所有左/右斜褪 Morph Target，并将前后撩折痕 AO 按静息 `y` 空间分区打包进现有 `COLOR_0.g` 通道（`ao_worn_lifted_halfoff_yrest_v2` 零布局改动）。
- `web/live_gbuffer.js`：
  - `LIVE_MAX_GARMENT_ELLIPSOIDS` 从 8 扩至 **10**，补齐 `left_forearm` 与 `right_forearm`，全部 6 个四肢椭球通过 `computeSegmentAlignedLocalQuat` 将局部 `+Y` 精确对齐真实骨骼段方向，臂部外推余量 `+5.0mm`（自 `u_morphActivity > 0.01` 平滑介入）；
  - `resolveHalfOffChain(morphTargetNames, undressDir)` 按 `center | left | right` 动态选择连续褪下插值链，`computeMorphAoBlendFactors` 将 `back_hem_lift_*` 同等并入 `liftAoFactor`。
- `web/player.js` / `web/index.html` / `web/styles.css`：
  - Live 2.0 模式始终渲染当前服装变体的 `worn` 原版画纸（不触发老 `#017` `state_sheet_override` 贴图替换，避免褪到中段样式突变；老 2D 灯筒模式不变）；
  - Live 控制面板与右侧换装面板各衣层卡片均内置极简 **`[前撩 | 后撩]` + 撩起滑块** 以及 **`[双肩/平褪 | 左斜 | 右斜]` + 褪下滑块**，双向实时同步并支持 Pose JSON 导出导入，严格零触碰 `#033` 3D/2D 头部模块。
