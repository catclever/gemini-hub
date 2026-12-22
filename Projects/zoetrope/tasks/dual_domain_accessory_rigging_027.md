---
id: dual_domain_accessory_rigging_027
title: 双域饰品挂点体系：头面颈 2D 语义挂点与躯干四肢 3D 外壳贴合
status: backlog
priority: high
tags:
- accessories
- dual-domain
- 2d-head
- rigging
session: null
---

# 双域饰品挂点体系（Live 2.0 重定位版）：3D 精模头/颈躯外壳主域 + 2D 头模兼容挂点

## 任务目标与背景（架构演进重定位）
原 `#023` 时期设计假设舞台仅有 2D 头模，曾计划移除全部 3D 头面饰品并将项圈也划入 2D 贴片。经过 `#036/#038`（双角色 Hunyuan3D-2mv 完整 3D 精模头）、`#040`（Live 2.0 + `3d_anime` 升格为唯一主舞台默认模式，`2d_multiview` 为次选模式）及 `#045`（DQS 双四元数蒙皮 + 权重隔离）演进后，本任务正式重定位为：**以 `3d_anime` 精模头及 3D 连续脖颈/躯干四肢外壳为第一公民，同时为 `2d_multiview` 模式提供 2D 语义挂点兼容**，彻底根治历史遗留 `hm08` 写实小头坐标导致的饰品错位与穿模。

## 核心方案（三大域职责边界）

### 1. 头/面域饰品（`face_acc` 眼镜/眼罩、`hair_ornament` 发卡/蝴蝶结、`headwear` 帽饰）→ 3D 精模头主挂点 + 2D 头模兼容分支
- **默认 `3d_anime` 模式（第一公民 · 360° 立体贴合）**：
  - 废除早期按欧美写实 `hm08` 小头构建的错位基准，在 `parts/build_parts.py` / `garments/export_live_assets.py` 中直接采样双角色 `anime_head.glb`（`xiaoan_full` 与 `kaelina_curvy`）的真实 3D 表面地标（鼻梁鞍点与耳根镜腿槽、左右鬓角立体发面、头顶冠部）；
  - 100% 单骨刚性绑定 `mixamorig:Head`，确保在 Live 2.0 `[-45°, +65°]` 大俯仰、360° 环绕及呼吸歪头下具备真实透视与硬件深度前后遮挡；
  - *注：双角色 `anime_head.glb` 已声明 `includes_ears: true`（自带立体狐耳/人耳），`3d_anime` 下保持跳过独立 `ear_acc` 避免重影。*
- **次选 `2d_multiview` 模式（按需兼容层）**：
  - 当切换至 `2D 精绘头` 时，`web/live_stage_controller.js` 自动隐藏头面域 3D 饰品网格，转由 `head_2d_spec.json` 语义挂点（`eye_bridge`、`temple_left/right`、`crown_opening`）驱动 Straight-Alpha 2D 精绘饰品层；
  - 接入 `web/head2d.js` 现有 3D 椭球深度壳包裹（`evalHeadEllipsoidShellZ`，保持 `HEAD_2D_SPRITE_FRAG_SRC` 严格 1 个采样器不变，并在任何 `gl.depthMask(false)` 绘制后显式恢复 `gl.depthMask(true)`）。

### 2. 颈部域饰品（`neckwear` 丝带项圈/颈环/锁骨链）→ 全面划归 3D 连续脖颈外壳域（双头模通用）
- 依据 `kb/zoetrope_head_only_2d_art_and_3d_neck_spec.md`（下颌切口无颈 2D 头 × 3D 连续脖颈规范），无论处于 `3d_anime` 还是 `2d_multiview` 模式，脖子始终为同一 3D 连续骨骼网格（`mixamorig:Neck`）。
- **严禁将 `neckwear` 做成 2D 贴片**：统一构建为贴合双角色真实 3D 颈柱截面的 3D 薄壳部件，纳入 `#030` 领口层间 BVH 壳层防穿模体系，一套 3D 项圈资产在双头部模式下天然 100% 严丝合缝。

### 3. 躯干/四肢/手持域饰品（`gloves_wrist`、`tail`、`prop` 等）→ Mixamo 52 骨 + `#030` BVH 外壳 + `#045` DQS 蒙皮
- **贴身四肢/躯干饰品（`gloves_wrist` 手套/腕饰、袜圈、腰带）**：按当前角色素体与外衣最外层 BVH 径向壳层余量动态贴合；k-NN 权重传递严格执行 `#045` **手臂 vs 躯干权重隔离**，并在 Live 2.0 顶点着色器走 **DQS 双四元数蒙皮**，杜绝拧腕/弯肘截面塌陷与胸腹串权。
- **独立挂件与手持道具（`tail` 狐尾、`prop` 茶杯/法杖）**：`tail` 绑定 `Hips`/`Spine` 根部挂点；手持 `prop` 严格 100% 单骨刚性绑定 `mixamorig:RightHand`（或 `LeftHand`）掌心挂点，零柔性多骨串权变形，并配合 MRT 层间接触阴影消除浮空感。

## 前置依赖、派发顺序与参考规范
- **前置依赖**：`#030`、`#036`、`#038`、`#040`、`#045`（均已完成）
- **并发与环境注意**：
  1. 本任务需运行 `parts/build_parts.py` 与 `garments/export_live_assets.py` 重导饰品 GLB 并更新 `assets/live_parts/<preset>/live_parts_index.json`（macOS Blender 5.0 必须设置 `CYCLES_METAL_DISABLE_BINARY_ARCHIVES=1`）；**若 `#047`（小安双腿比例校准与 Live 2.0 资产重建）仍在运行，请待 `#047` 落盘后再执行本任务的资产导出**，避免索引写冲突。
  2. 前端代码改动落入模块化后的 `web/live_stage_controller.js`、`web/head2d.js`、`web/wardrobe_state.js`（勿堆入薄壳 `web/player.js`）。
- **参考规范**：
  - `kb/zoetrope_stage_consolidation_and_modular_architecture.md`
  - `kb/zoetrope_hunyuan3d_fullhead_dynamic_expr_036.md`
  - `kb/zoetrope_head_only_2d_art_and_3d_neck_spec.md`
  - `kb/zoetrope_cascade_interlayer_shell_clearance_spec.md`
  - `kb/zoetrope_live_gbuffer_and_per_preset_cloth_morphs_spec.md`

## 交付验收清单
- [ ] 基于双角色 `anime_head.glb` 真实 3D 表面地标重校准 `face_acc`（眼镜）、`hair_ornament`（发饰）与 `headwear` 3D 挂点（单骨绑定 `mixamorig:Head`），消除旧 `hm08` 坐标错位
- [ ] 将 `neckwear`（项圈）校准至双角色 3D 连续脖颈外壳（兼容 `#030` 领口防穿模，在 `3d_anime` 与 `2d_multiview` 双模式下通用贴合）
- [ ] 校准 3D 躯干/四肢/手持饰品（`gloves_wrist`、`tail`、`prop`）贴合度，接入 `#045` 权重隔离与 DQS 蒙皮（手持道具严格单骨刚性绑定）
- [ ] 在 `web/live_stage_controller.js` 与 `web/head2d.js` 完成 `3d_anime`（3D 头面饰品）与 `2d_multiview`（`head_2d_spec.json` 2D 语义挂点）平滑互斥切换，补齐单测并在 Live 2.0 舞台实机双角色验收
