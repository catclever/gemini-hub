---
id: universal_ankle_drop_fold_physics_043
title: 通用下装褪至脚踝多褶堆叠物理机制与 Live 2.0 向下骨骼重锚定
status: completed
priority: high
tags:
- cloth-sim
- live-2.0
- ankle-fold
- universal-mechanism
session: conversation://9e92b546-bfb3-4871-bd91-3d1c44ac016b
---

# 通用下装褪至脚踝多褶堆叠物理机制与 Live 2.0 向下骨骼重锚定

## 任务目标与背景
建立版型/拓扑驱动的「通用下装褪至脚踝与多褶堆叠物理机制」，同步覆盖全部 6 件下装（`bottom_trousers`, `bottom_skirt_pencil`, `bottom_skirt_a_line`, `bottom_skirt_pleated_long`, `bottom_shorts`, `underwear_brief`）及未来任意新增下装，并双角色（`xiaoan_full` + `kaelina_curvy`）落地至 Live Zoetrope 2.0：
1. `garments/cloth_sim.py`：实现通用 `_apply_universal_ankle_fold_slide`（自动识别单筒裙/底裤 vs 双裤管长短裤，按身体关键点自适应身高），内置临时地板碰撞面（`Z >= 0.012m`）与双腿/脚踝碰撞体，单次 46 帧二段 `CLOTH` 解算同时采样 `state_knee_pass`（绕膝过渡）+ `state_knee_ankle`（100% 脚踝多褶堆叠，根治长裙穿地板 `-10cm`），并为 6 件下装全部生成双体型 `.npz` 物理缓存与 QA 对比图。
2. `garments/state_engine.py` & `garments/export_live_assets.py`：接入 `state_knee_pass` / `state_knee_ankle` Cloth Morphs、升级纯 Python 回退至脚踝手风琴折痕、更新文案为「褪至脚踝」，并将 `state_knee_ankle` 深褶自遮挡融合进 `COLOR_0.b` 动态折痕 AO。
3. `web/live_gbuffer.js` & `web/live_cloth_xpbd.js` & `web/wardrobe_state.js`：补齐向下褪落（`dyNorm < -0.12`）的通用 GPU/CPU 小腿+脚踝骨骼重锚定（`u_lowerAnchorMats[4]`：`LeftLeg/RightLeg/LeftFoot/RightFoot`）、XPBD 地板限位与高褪下态阻尼、以及 `resolveHalfOffChain` 分段插值链（`mid_thigh -> knee_pass -> knee_ankle`）。
4. 双角色增量重导出 6 件下装 Live 2.0 GLB，全量单元测试与预览验证。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论 (通用下装褪至脚踝多褶堆叠机制 · 双角色 Live 2.0 实装)

1. **通用拓扑分类与 Blender `CLOTH` 地板/双腿碰撞模拟 (`garments/cloth_sim.py`)**：
   - 新增纯 Python 通用下装拓扑分类器 `classify_lower_garment_topology`（自动判别双裤管 vs 单筒裙/底裤及折数 `clamp(round(z_span/0.16), 2, 4)`）与 `extract_body_cloth_landmarks`（自动读取 `knee_z_m`, `ankle_z_m`, `floor_z_m`）。
   - 新增 `ANKLE_DROP_TRAJECTORY_TOKEN`（46 帧单次解算，内置临时地板 `COLLISION` 平面 `Z = floor_z_m + 0.012`，捕获 `state_knee_pass` @ f22 绕膝过渡 + `state_knee_ankle` @ f46 脚踝多层手风琴堆叠），统一覆盖 6 件下装（`bottom_trousers`, `bottom_shorts`, `bottom_skirt_pencil`, `bottom_skirt_a_line`, `bottom_skirt_pleated_long`, `underwear_brief`）并支持未来新增任意下装自动复用。
   - 实测双角色运行（`--preserve-lifts`）：
     - `xiaoan_full`（149.21s，含 6×4 对比图 [cloth_ankle_fold_comparison_sheet.jpg](file:///Users/kael/Projects/zoetrope/assets/parts/cloth_ankle_fold_comparison_sheet.jpg)）：全部 14 件布料部件 `all_uv_ok=True | all_zero_clip=True | all_posed_idle_zero_clip=True`；百褶长裙原 `Y=-0.10m` 穿地板问题根治，6 件末档高度全部落在脚踝堆叠区间（`z_min >= 0.013m`, `z_max <= 0.213m`）。
     - `kaelina_curvy`（全 6 件下装同步模拟）：`all_uv_ok=True | all_zero_clip=True | all_posed_idle_zero_clip=True`。
2. **双角色 Live 2.0 GLB 导出与折痕 AO 融合 (`garments/export_live_assets.py`)**：
   - `export_live_assets.py --preset all --parts bottom_trousers,bottom_shorts,bottom_skirt_pencil,bottom_skirt_a_line,bottom_skirt_pleated_long,underwear_brief`（`xiaoan_full` 25.35s / `kaelina_curvy` 24.68s）：6 件下装全部 `cloth=True`、导出 `state_knee_pass` + `state_knee_ankle` 并经 `blend_halfoff_ankle_ao` 将脚踝深褶自遮挡融合入 `COLOR_0.b`。
3. **Live 2.0 向下骨骼重锚定、XPBD 地板阻尼与分段链 (`web/live_gbuffer.js`, `web/live_cloth_xpbd.js`, `web/wardrobe_state.js`, `garments/state_engine.py`)**：
   - 新增 `u_lowerAnchorMats[4]`（`LeftLeg/RightLeg/LeftFoot/RightFoot`）GPU/CPU 向下重锚定（`dyNorm < -0.10` 且 `yMorphedNorm < 0.36` 平滑锁向左右小腿/脚踝，保持 `u_torsoAnchorMats[3]` 与 `<= 8` 采样器不变）；XPBD 强制 `y >= 0.012m` 地板限位与高下褪态稳定阻尼；`resolveHalfOffChain` 串入 `mid_thigh -> knee_pass -> knee_ankle`；文案统一更新为 `褪至脚踝`。
4. **最终全量联合回归与服务状态**：
   - 已合并推广 8 份正式文件，清理全部 `_task_ankle` 残留与 `.bak` 备份；并修复低腰回退边界兼容 `#034`。
   - 单次全量联合回归 `.venv/bin/python -m unittest -v Tests/test_universal_ankle_fold_043.py Tests/test_cloth_morphs.py Tests/test_affordance_axes.py Tests/test_wardrobe_expansion.py Tests/test_live_assets_exporter.py Tests/test_live_dual_lift_ui_034.py Tests/test_live_zoetrope_032.py Tests/test_live_xpbd_cloth_037.py Tests/test_organic_cloth_drape_034.py && node --check web/wardrobe_state.js && node --check web/live_cloth_xpbd.js && node --check web/live_gbuffer.js`：**106/106 tests OK (7.608s)**。
   - `env-manager` 确认本地预览服务 `stage` 持续在线（`http://127.0.0.1:18090/`，`running: true`）。
