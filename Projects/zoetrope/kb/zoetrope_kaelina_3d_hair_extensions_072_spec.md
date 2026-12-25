---
title: Zoetrope Kaelina 3D 模块化头发拓展与 Hunyuan3D-2mv T4 实测规范 (#072)
description: '#072 Kaelina modular Hunyuan3D-2mv hair extensions (`hair_extensions`
  worn/waist_long + side locks), pure-Python skeletal/Taubin assembly, Live 2.0 3d_anime
  dual-hair toggle, and Colab T4 transformers/diffusers compatibility notes.'
date: '2026-12-25'
---

# Hunyuan3D-2mv Colab T4 发型拓展实测规范 (#072)

## 1. 架构决策：保留高清 `anime_head_3d.glb` + 外挂纯头发 GLB (`hair_extensions`)
- 对已有高清精模头（含 `dynamic_face_expr`、`eye_scale` 与颈圈焊接）的角色（如 Kaelina），**不要**把及腰长发整头重跑 Hunyuan3D（否则 `[-1, 1]^3` 归一化会导致脸部像素/顶点密度腰斩，且破坏 `graft_hunyuan_head_3d.py` 的硬编码颈部/下颌/五官坐标）。
- 改为在 `anime_head_3d` 下声明 `hair_extensions: { worn, waist_long }`，由 `garments/assemble_kaelina_hair_3d.py`（纯 Python，无 `bpy` 依赖）复用 `hair_high_ponytail.glb` 的 52 骨骨架与 `inverseBindMatrices`，直接叠加渲染并共享 `MATERIAL_IDS.HAIR (17)` 光环与彩色锁墨。
- `web/live_stage_controller.js` 已接线 `state_part_override` 与 `hairExtensions` 渲染；`web/wardrobe_controller.js` 在检测到 `hairExtensions` 时自动在 `3d_anime` 下解锁双发型切换按钮。

## 2. Colab Standard T4（12.7 GB Host RAM）实测兼容性备忘
- **`hunyuan3d-dit-v2-mv` Shape 生成（已验证 `0.61 CU` 产出 3 套）**：
  - 需额外安装 `onnxruntime`（供 `rembg` 使用）；
  - 新版 `transformers 5.24.1` 重命名了 `Dinov2Model` 权重键，需在 `hy3dgen/shapegen/pipelines.py` 做 `attention.attention.{query,key,value}` → `q/k/v_proj`、`attention.output.dense` → `o_proj`、`mlp.weights_in` → `gate_proj`/`up_proj`、`mlp.weights_out` → `down_proj` 映射。
- **`hunyuan3d-paint-v2-0` Paint 阶段**：
  - `diffusers 0.43.0` 需显式传 `trust_remote_code=True`；
  - Standard T4 的 **12.7 GB 主机内存** 在同时加载 `delight_model` + `multiview_model` 时会触发 Linux OOM (`rc=-9`)。若后续确需 AI 重绘贴图，应使用 **High-RAM** GPU 运行时或顺序卸载；对于清透赛璐璐发色，直接用本地 2D 原画投影 + 颜色对齐 `anime_head_sheet.png`（零额外 CU、零白边 RGB 扩张）更清晰锐利。

## 3. 网格后处理经验
- 原始 Hunyuan3D Marching-Cubes 网格在赛璐璐高光环下易显竖向颗粒，需经 **零收缩 Taubin 平滑（8–10 轮）** + **65% 柱状动漫法线球混合**（后发朝 `-Z`，前侧鬓角朝 `+Z`）消除颗粒感。
