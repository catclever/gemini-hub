---
id: design_to_3d_and_uv_unwrapper_010
title: Stage 3：打通图纸驱动的 3D 模型组装/生成与正背可读 UV 展平管线
status: backlog
priority: high
tags:
- roadmap
- stage-3
- image-to-3d
- uv-unwrap
session: null
---

# Stage 3：打通图纸驱动的 3D 模型组装/生成与正背可读 UV 展平管线

## 任务目标与背景
路线图 Stage 3（图纸驱动 3D 生成与画纸展平管线）：支持从任意 2D 角色/单品图纸自动生成或组装带标准骨骼的新 3D 模型与可涂鸦画纸。

### 核心目标与交付
1. **双轨路由机制**：
   - **常规廓形路由（快路径）**：匹配 Stage 1/2 已有基模与部件廓形，将 2D 原画自动展平投影至规范 `1024×1024` `Sheet`（Albedo）并生成半分辨率无损 `Surface Map`（`Material_ID`、`Color_Slot`、`Ink_Protect`、`Soul_Glow`）；
   - **全新异形部件路由（3D 生成路径）**：针对库里没有的独特发型、大帽子、不对称披风或专属单品，通过开源单图 3D 生成（如 `Hunyuan3D` / `TRELLIS`）生成 3D 网格 → 自动对齐并绑定至 Stage 1 对应骨骼挂点（`UniRig` / 挂点吸附）→ 避免整身单网格导致裙腿粘连。
2. **人眼可读 UV 重烘焙器**：将单图 3D 默认的碎片化三角 UV 重投影烘焙为整齐直观的「正面 / 背面双平面画纸（`1024×1024`）」及伴生 `Surface Map`，保证右侧画纸依然可供手绘涂鸦与 Oklab 实时换色。
3. **验收标准**：输入 1 张特征鲜明的 2D 角色/配饰原画，端到端产出可直接驱动的标准绑骨 `.glb` + 整齐正背面画纸贴图 + `Surface Map`。

前置依赖：`base_body_parametric_mannequins`、`modular_3d_part_library`。起源对话：`conversation://dcaf8740-0d87-4a14-a6a7-a41d87b40c30`。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1
