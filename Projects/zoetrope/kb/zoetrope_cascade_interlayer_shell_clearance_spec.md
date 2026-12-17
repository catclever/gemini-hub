---
title: Zoetrope 全服装层级联壳层防穿模治理规范 (#030)
description: '#030 Full-wardrobe cascade inter-layer shell clearance spec: unified
  Basis clearances, static base layer clamping, two-chain upper/lower BVH cascade
  with 80mm ray standoff & silhouette lift caps, strengthened sailor/puff state_compressed,
  and 38/38 dual-body 0-clip audit (reusable by #028).'
date: '2026-12-17'
---

# Zoetrope 全服装层级联壳层防穿模治理规范 (#030)

> **状态**: Active（已合入 `garments/state_engine.py` 与 `garments/bake_layered_reels.py`，双体型 `xiaoan_full` + `kaelina_curvy` 全 38/38 相邻服装对通过 3D 零穿透 + 4 视角 Reverse-Z WebGL2 内表面零穿模与 `65/65` 回归测试，可供 `#028` Live Zoetrope 实时骨骼引擎直接调用）。

---

## 1. 单一事实源：分级基底壳层余量表（`garments/state_engine.py`）
- 统一由 `get_basis_clearance_for_layer(layer_id, part_id)` 与 `PART_AFFORDANCE_SPECS` / `GARMENT_STATE_SPECS` 同步维护：
  - `underwear_*`: `0.0028 m`
  - `legwear` / `footwear` / `neckwear` / `gloves_wrist` / fallback: `0.0032 m`
  - `inner_top*`: `0.0048 m`
  - `bottom*`: `0.0068 m`（`bottom_skirt_*` 动态态 `0.0072 m`）
  - `top*` / `dress*`: `0.0095 m`（收腰束衫 `TUCKED_TOP_PART_IDS` 在 `z_norm < 0.644` 保持 `+4.8 mm`，严格维护 Phase 2.1 高腰束衫契约）
  - `outerwear*`: `0.0145 m`
- **无条件静态基础层防穿模**：`clamp_object_basis_outside_body_bvh` 移出 `if shape_states:`，凡不属于 `NON_BODY_CONFORMING_LAYER_IDS` 的所有贴身层（含 `underwear_top`、`underwear_bottom`、`legwear`、`footwear`、`neckwear`、`gloves_wrist`）均在 Pass A 强制执行基底防穿模并在 Pass C 纳入 `zero_clip_passed` 校验。

## 2. 双链分离级联层间 BVH 壳层外推（`apply_cascade_interlayer_shell_clamps`）
为避免破坏 Phase 2.1 高腰束衫契约（绝不把 `top` 外推到 `bottom` 之外），级联图严格拆为两条独立链，按内到外执行 `Pass A (Body-BVH) → Pass B (Cascade + Shape Keys) → Pass C (UV/Zero-Clip Verification)`：
1. **上身链**：`body → underwear_top → inner_top → top/dress → outerwear`
   - Stage 1 (`inner_top`)：先对 `inner_top_tube_top` 执行一次性异常臂捕点回收（消除小安 `51.30 mm` 腋下极坐标凸刺），再级联外推于 `underwear_top` 之外（`min_gap=2.2mm`, `max_total_lift=13mm`）。
   - Stage 4 (`top`/`dress`)：级联外推于 `underwear_top + inner_top`（全部变体）之外（`min_gap=2.8mm`, `tuck_min_gap=1.6mm` below `z_norm=0.644`, `max_total_lift=17.5mm`），随后立即挂接 Shape Keys 使 `top_puff_sleeve` / `top_sailor_blouse` 携带 `state_compressed`。
   - Stage 5 (`outerwear`)：以 `top_fitted(worn)` + `top_puff_sleeve(compressed)` + `top_sailor_blouse(compressed)` + `inner_top` 为内壳，共享初始参考基准 `ref_world_coords` 执行级联外推（`min_gap=3.6mm`, 累计 `max_total_lift=18.5mm`）。
2. **下身链**：`body → underwear_bottom + legwear → bottom`（`min_gap=2.2mm`, `max_total_lift=10mm`）与 `legwear → footwear`（`min_gap=2.8mm`, `z_max_norm=0.14`, `max_total_lift=12mm`）。
3. **增量模式安全**：`expand_cascade_build_layer_ids(target_layer_ids, available_layer_ids)` 自动补建所需内层参考网格，`--only-layers` 永不报 `KeyError`。

## 3. 核心算法与防坑铁律（供 `#028` 直接继承）
- **远距体外起点反向射线（`ray_standoff = 0.080m`）**：Pass 2 反向射线必须从 `iv + 80mm * ibnorm` 向内扫描 `-ibnorm`（绝不能从 `iv + 3.6mm` 起射，否则会落入宽松外衣壳层内部漏扫真正外壁并打穿背面造成假性鼓胀）。
- **抗凹角骨骼轴向 Pass 3 + 版型保真上限**：`BVHTree.overlap` 三角面交叉外推采用 `ctx.bone_segments` 骨骼轴向方向（避免腋窝/肩颈凹角 `body_bvh` 最近点跨肢体翻法线），并强制逐顶点累计形变上限 `max_total_lift_m` + 结束体表保底 `clamp_object_basis_outside_body_bvh`（禁止对鞋口套袜执行无上限 Pass 3）。
- **压缩态全域压平与耦合组合键**：`_deform_puff_sleeve_compressed` 在 `dist <= 0.30..0.35m` 全域压平泡泡袖肩褶与水手服前后方领/蝴蝶结至 `0.0094m` 贴体，并生成经体表钳制的耦合键 `state_collar_loose_compressed`，消除线性和穿胸。
- **动态态零穿模**：`state_mid_thigh` / `state_knee_ankle` 4-pass 钳制与 `state_strapless_drop` 弦长护栏 `(0.35, 0.70)`，实现双体型全状态 `uv_invariant_passed=True` 且 `zero_clip_passed=True`。
