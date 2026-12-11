---
title: Zoetrope Stage 2 模块化 3D 部件库规范 (V1.0)
description: 归档 Zoetrope Stage 2 (#009) 7 大槽位契约、14 件参数化 3D 发型服饰库、双 UV 轨、防穿模遮挡掩码与层间
  BVH 碰撞门禁规范及 Blender 5.0 UV 层避坑铁律。
date: '2026-12-11'
---

# Zoetrope Stage 2 模块化 3D 部件库规范 (V1.0)

- **生效日期**：2026-12-11
- **适用模块**：`parts/{__init__.py,part_spec.py,build_parts.py,assemble.py}`、`assets/parts/`、`Tests/test_parts_library.py`
- **前置依赖**：Stage 1 (`#008`) `hm08` 同拓扑 13,380 顶点素体与 52 骨 Mixamo 骨架 + 7 大标准挂点。
- **下游服务对象**：`#014`（衣着半褪/受压形态键与分层灯筒）、`#010`（图纸驱动投影与重展 UV）、`#011/#012`（动作库与走马灯烘焙）。

---

## 1. 7 大标准槽位与非重叠 UV 契约 (`parts/part_spec.py`)

- **7 槽位与 Stage 1 `STANDARD_SOCKET_NAMES` 1:1 对齐**：`hair_slot`、`headwear_slot`、`top_slot`、`bottom_slot`、`outerwear_slot`、`prop_slot`、`tail_slot`（`z_order`: body=0, bottom=10, top=20, outerwear=30, hair=40, tail=45, headwear=50, prop=60）。
- **双 UV 轨**：
  - `UVMap`：每件部件独立 `[0, 1]^2` **左正（`-Y`）右背（`+Y`）** 人眼可读画纸 UV，供 `#014`/`#012` 分层独立画纸与 `#010` 展平投影使用；
  - `UVMap_Composite`：映射到 `1024×1024` 非重叠合图区（`SLOT_UV_ATLAS_BOXES`），实测最小安全边距 `33 px`（硬约束 `≥ 16 px`），跨槽位重叠 `0 px`。

## 2. 首批 14 件参数化部件资产

| 槽位 | 部件 ID | 物理 / 权重特性 |
| :--- | :--- | :--- |
| `hair_slot` | `hair_long_straight`、`hair_high_ponytail`、`hair_twintails`、`hair_short_bob_flick` | `hair_pin` / `hair_swing` 弹簧权重 + 真实颅腔 BVH 贴合发帽（零秃头） |
| `headwear_slot` / `tail_slot` | `headwear_fox_ears`、`tail_fox_fluffy` | 挂点自适应缩放；狐尾含 `tail_pin` / `tail_swing` |
| `top_slot` | `top_fitted`、`top_puff_sleeve` | `pin_group` + `CLOTH` 模板 + 5 射线贴肤肩带 + 52 骨权重 (`≤4` 骨) + `body_occlusion_mask` |
| `bottom_slot` | `bottom_skirt_a_line`、`bottom_skirt_pleated_long`、`bottom_shorts`、`bottom_trousers` | `pin_group` + `CLOTH` 模板 + 52 骨权重 + `body_occlusion_mask` |
| `outerwear_slot` | `outerwear_cloak` | 锁骨内侧立领金扣 + 绕避蓬蓬袖胶囊包络的背部褶皱斗篷 + 躯干骨骼权重 |
| `prop_slot` | `prop_teacup` | 绑定 `mixamorig:RightHand` 掌心标定道具 |

## 3. 遮挡掩码、层间碰撞与 Blender 5.0 避坑要点

- **防皮肤穿模遮挡掩码（含 `#014` 状态钩子）**：通过无损 `MASK` 修饰器（`body_occluded` 顶点组反转）隐藏被覆盖皮肤面片，保持 `13,380` 素体拓扑完整；`compute_body_occlusion_vertex_indices` 已内置 `worn / half_off / removed` 状态覆盖钩子（实测 `770v → 436v → 0v`）。
- **双维度穿模硬门禁（`parts/assemble.py`）**：`_check_frame_penetration` 在 Rest 与 Swing 姿态下同时检测 ① 未遮挡素体皮肤 vs 服饰表面穿透，② 三角化 `BVHTree.overlap` 外衣 vs 内搭衣服层间相交。全 6 组双体型（`kaelina_curvy` × `xiaoan_full`）矩阵实测 `0/0` 穿模、`0 px` UV 重叠。
- **Blender 5.0 CustomData 铁律**：在 `bpy 5.0.1` 中调用 `mesh.uv_layers.new()` 会重分配底层属性数组并使之前持有的 `uv_layer` 引用失效（触发 `foreach_get sequence length mismatch`）。**必须先读取旧 `UVMap` 或先创建完所有 UV 层再按名称重新索引访问**。

## 4. 复现命令
```bash
/Users/kael/Projects/zoetrope/.venv/bin/python parts/build_parts.py
/Users/kael/Projects/zoetrope/.venv/bin/python parts/assemble.py --verify-matrix --render-review --samples 28 --panel-size 512
/Users/kael/Projects/zoetrope/.venv/bin/python -m unittest Tests.test_parts_library -v
```
