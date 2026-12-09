---
id: action_library_and_realtime_3d_preview_011
title: Stage 4A：接入通用动作库与免烘焙实时 3D 水彩预览出口
status: backlog
priority: medium
tags:
- roadmap
- stage-4a
- animation
- realtime-3d
session: null
---

# Stage 4A：接入通用动作库与免烘焙实时 3D 水彩预览出口

## 任务目标与背景
路线图 Stage 4A（通用动作库与免烘焙实时 3D 预览出口）：利用 Stage 1–3 产出的标准绑骨 3D 资产，直接实时驱动无上限动作库，无需预先烘焙动作即可交互预览。

### 核心目标与交付
1. **角色无关的标准骨架动作库接入**：支持导入与重定向 `Mixamo`（`.fbx`/`.bvh`）、`VRoid`（`.vrma`）/ `MMD` 日常小动作（走路、挥手、转圈、托腮、喝茶、坐下）及单目视频提取动作，统一归一化至 Stage 1 标准骨架。
2. **跨体型防穿模修正（Anti-Penetration IK）**：针对抱臂、叉腰、托腮等接触类动作，按当前基模体型表面自动做轻量 IK 外推，避免胖瘦切换时手腕陷入躯干。
3. **免烘焙实时 3D 预览台**：在浏览器/本地工具中直接加载 Stage 3 产出的绑骨 `.glb` + 实时水彩 NPR 着色器，随时切换无限动作与视角，作为“不烘焙动作”的实时互动出口与烘焙前快速试衣验模台。

前置依赖：`base_body_parametric_mannequins`、`design_to_3d_and_uv_unwrapper`（可先基于 Stage 1 基模提前启动）。起源对话：`conversation://dcaf8740-0d87-4a14-a6a7-a41d87b40c30`。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1
