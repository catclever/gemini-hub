---
title: Zoetrope × Xiaoan 服装版型、操作轴与覆盖映射规范 (V1.1)
description: 'Updated #021 V1.1 taxonomy & Plan A Blender CLOTH simulation spec covering
  25th part outerwear_cardigan, 0-100% continuous hem_lift trajectory (neck/waist
  limits), idle_breathe posed-arm collision clearance, and verified dual 640p reel
  metrics.'
date: '2026-12-15'
---

# Zoetrope × Xiaoan 服装版型、操作轴与覆盖映射规范 (V1.1 · 已验收落地)

完整设计文档见：`~/.gemini/Projects/zoetrope/design/2026-12-11_garment_affordance_and_taxonomy_spec.md`（关联 `#021`）。

## 1. 核心架构原则
- **版型能力驱动（Affordance-Driven）**：状态档位绑定在单品物理版型（`archetype`）与动作轴（`state_axes`），而非槽位硬编码；前端依据 `layered_reel.json` 中的 `state_axes` 动态渲染控件。
- **星型互斥主轴 + 少量白名单组合（`allowed_combos`）**：物理互斥轴（如短裙的 `hem_lift` 与 `waist_slide`）围绕 `worn` 形成星型互斥树（加法收敛，不跑笛卡尔积）；仅对高表现力双轴组合（如开衫 `slightly_open+right_shoulder`、`wide_open+arm_crook`、短裙 `waist_tilted+hem_lift_1`）显式声明 `allowed_combos`，通过 Blender Shape Key 叠加或物理组合解算增量烘焙，单件总状态稳控在 6~10 个以内。
- **连续轨迹与单 Shape Key 分级采样**：连续撩起形变（`hem_lift_1..5` 对应 `20/40/60/80/100%`）由单次 50 帧 Blender `CLOTH` 碰撞模拟轨迹在 `f10/f16/f28` 或 `f10/f20/f30/f40/f50` 直接抽帧固化，彻底消除线性弦切割穿模；前端通过 `0%–100%` 连续滑条映射交互。

## 2. 九大服装物理版型 + 配饰类
1. `front_open_top`（前开襟上装/外套：针织开衫 `outerwear_cardigan` 等）→ `front_opening` + `shoulder_slip` + `soft_compress`
2. `clasp_cloak`（领扣披风/斗篷）→ `clasp_drape`
3. `pullover_top`（套头上装：`top_puff_sleeve` / `top_fitted`）→ `hem_lift (20/40/60/80/100%)` ∥ `shoulder_slip` + `soft_compress`
4. `strapless_band`（无肩带抹胸）→ `strapless_drop`
5. `strapped_lingerie`（有肩带内衣/吊带：`inner_top_camisole` / `underwear_bralette`）→ `shoulder_slip` ∥ `hem_lift (20–100%)` / `front_unclasp_drop`
6. `one_piece`（连衣裙/连体衣/死库水/睡裙，占 `top+bottom` 双壳）→ `hem_lift` ∥ `shoulder_slip` ∥ `upper_peel_waist`
7. `separates_bottom`（半身裙/短裤/长裤）→ 裙装 `hem_lift (20–100%)` ∥ `waist_slide`；裤装 `waist_unbutton` → `waist_slide`
8. `underwear_bottom`（底裤/安全裤/丁字裤）→ `waist_slide`
9. `paired_limb`（成对袜/手套/鞋）→ `paired_side (仅左/仅右/双侧)` × `tube_slide`
10. `accessory_unit`（发饰、狐耳、帽、眼镜、项圈、狐尾）→ `soft_compress` / `tilt_shift`

## 3. 与 `xiaoan-tamagotchi` 双向桥接契约
- 对齐 `xiaoan-tamagotchi` 的 18 种 `#类型-`、`global_excludes` 与 `shared/body_topology.json` 三级部位网格。
- 每个 Zoetrope 细粒度状态声明 `xiaoan_status`（`worn / half_off / removed / misused`）与 `exposed_grids`，并在工作台实时计算 `exposed_grids` 遥测。

## 4. #021 Plan A Blender CLOTH 物理规范与实测落地约束
- **独立物理管线**：[cloth_sim.py](file:///Users/kael/Projects/zoetrope/garments/cloth_sim.py) 离线生成 7 件部件的 `.npz` 形变包（`assets/parts/cloth_morphs/*.npz`，总计 `1.03 MB`），经 UV SHA-256 严格绑定后由 [state_engine.py](file:///Users/kael/Projects/zoetrope/garments/state_engine.py) (`v2.1.0`) 按 `is_combo` / `hem_lift_*` 加载（不满足 UV 校验时安全回退程序化形变）。
- **上装/吊带二段绕胸升至脖子根**：使用 `_guide_mid` 绕过 C-cup 胸峰 + `_guide_target` 贴合锁骨/脖子根（`z ~ 1.385–1.399m`，严格低于下巴 `1.4175m`），且保持肩带锚点不起翘。
- **半身裙垂臂碰撞 + 各向异性贴胯收褶**：模拟 `bottom_skirt_*` 撩起时仅将双臂/手掌摆入 `idle_breathe` 第 0 帧垂手位参与 Blender `CLOTH` 碰撞，并通过横向收缩（`scale_x = 0.54` / `0.48`）+ 手风琴纵褶收拢至腰间（`|x| <= 0.194m`, `posed_idle_zero_clip=True`），防止左右裙翼撑起及手部穿模。
- **实测验收**：全身与特写 640p `Manifest v3.1` 图集全部达成 `uv_ok=True, zero_clip=True`，全量联合回归 `70/70 tests OK`。
