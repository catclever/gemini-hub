---
title: Zoetrope 通用下装褪至脚踝多褶堆叠物理机制与 Live 2.0 向下骨骼重锚定规范 (#043)
description: '#043 universal topology-driven lower-body ankle-drop fold physics (knee_pass
  + knee_ankle), temporary floor COLLISION plane, COLOR_0.b ankle fold AO blending,
  and Live 2.0 u_lowerAnchorMats[4] downward bone re-anchoring across all 6 bottom
  garments on xiaoan_full and kaelina_curvy.'
date: '2026-12-22'
---

# Zoetrope 通用下装褪至脚踝多褶堆叠物理机制与 Live 2.0 向下骨骼重锚定规范 (#043)

## 1. 核心架构
- **拓扑自适配（非逐件硬编码）**：[cloth_sim.py](file:///Users/kael/Projects/zoetrope/garments/cloth_sim.py) 通过纯 Python 几何分类器 `classify_lower_garment_topology(basis, lm, part_id=None)` 自动识别双裤管（`is_bifurcated`：长裤/短裤）vs 单筒/浅裆（裙装/底裤），并按衣长自动计算堆叠折数 `fold_count = clamp(round(z_span_m / 0.16), 2, 4)`。
- **跨体型骨架地标**：`extract_body_cloth_landmarks`（别名 `compute_body_landmarks`）自动暴露 `knee_z_m`、`ankle_z_m`、`floor_z_m` 与左右膝/踝坐标，自动适配 `xiaoan_full`（1.604m）与 `kaelina_curvy`（1.723m）等任意体型。

## 2. 多段地板碰撞 `CLOTH` 轨迹（`ANKLE_DROP_TRAJECTORY_TOKEN`）
- 单次 46 帧二段解算（`guide_mid_frame=22 -> state_knee_pass`，`guide_end_frame=42`，`settle_end_frame=46 -> state_knee_ankle`），解算期间临时挂载地板 `COLLISION` 平面（`Z = floor_z_m + 0.012`）并在 `finally:` 清理，配合完整双腿/脚踝碰撞体，彻底根治长裙穿地板与腰→脚踝直线弦切割穿膝盖问题。
- 下褪态使用高可压缩软布参数（`tension_stiffness=12.0`, `compression_stiffness=1.4`, `shear_stiffness=3.8`, `bending_stiffness=0.22`, `pin_stiffness=10.0`）：
  - 双裤管按左右腿轴线分别压折堆积于脚踝，裤裆低垂避让鞋面；
  - 单筒裙/底裤围绕双脚踝包络生成多层交替波浪褶并让腰头上 18% 轻微外翻。
- 已统一覆盖全部 6 件下装（`bottom_trousers`, `bottom_shorts`, `bottom_skirt_pencil`, `bottom_skirt_a_line`, `bottom_skirt_pleated_long`, `underwear_brief`）并达成双角色 `all_uv_ok=True | all_zero_clip=True | all_posed_idle_zero_clip=True`。

## 3. Live 2.0 折痕 AO、向下骨骼重锚定与插值链
- **深褶 AO 融合**：[export_live_assets.py](file:///Users/kael/Projects/zoetrope/garments/export_live_assets.py) 的 `blend_halfoff_ankle_ao` 将 `state_knee_ankle` 自遮挡折痕按 `np.minimum` 融入 `COLOR_0.b`（`ao_halfoff`），同时导出 `state_knee_pass` 与 `state_knee_ankle`。
- **向下骨骼重锚定（`u_lowerAnchorMats[4]`）**：[live_gbuffer.js](file:///Users/kael/Projects/zoetrope/web/live_gbuffer.js) 与 [live_cloth_xpbd.js](file:///Users/kael/Projects/zoetrope/web/live_cloth_xpbd.js) 新增 `[LeftLeg, RightLeg, LeftFoot, RightFoot]` 重锚定，当顶点大幅下移（`dyNorm < -0.10` 且 `yMorphedNorm < 0.36`）时平滑将蒙皮锁向左右小腿/脚踝，防止堆叠在脚踝的衣物随骨盆飘移；保留 `u_torsoAnchorMats[3]` 与 `<= 8` WebGL2 采样器不变。
- **XPBD 地板限位与分段链**：XPBD 强制 `y >= 0.012m` 地板限位与 `halfOff > 0.70` 脚踝稳定阻尼；`resolveHalfOffChain` 自动串入 `mid_thigh -> knee_pass -> knee_ankle`；[state_engine.py](file:///Users/kael/Projects/zoetrope/garments/state_engine.py) 与 [wardrobe_state.js](file:///Users/kael/Projects/zoetrope/web/wardrobe_state.js) 保留兼容 ID `knee_ankle` 并将显示文案统一为「褪至脚踝」。

## 4. 验收记录
- 小安 6×4 物理对比图：`assets/parts/cloth_ankle_fold_comparison_sheet.jpg`
- 双角色 Live 2.0 部件导出：`xiaoan_full` & `kaelina_curvy` 各 6 件下装均为 `cloth=True`
- 联合单测（含专项 [test_universal_ankle_fold_043.py](file:///Users/kael/Projects/zoetrope/Tests/test_universal_ankle_fold_043.py)）：`106/106 tests OK (7.608s)`
