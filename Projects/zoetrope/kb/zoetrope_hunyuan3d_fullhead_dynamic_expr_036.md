---
title: 'Zoetrope 方案 #036：Hunyuan3D 完整 3D 精模头 + 3D 脸部动态表情系统'
description: Hunyuan3D-2mv complete sculpted 3D anime head (with hair and fox ears)
  grafted onto hm08 with hair-safe neck weld, 2-region 2048x1024 dynamic face UV atlas,
  and WebGL2 texSubImage2D real-time hand-painted expressions.
date: '2026-12-17'
---

# Zoetrope 生产级 3D 头部方案 #036：Hunyuan3D-2mv 完整精模头（含发+耳）+ 3D 脸部动态表情 UV 系统

## 1. 架构范式（终极融合）
针对 `#035` 中「3D 光头 + 2D 头发」存在的 2D 发片离头悬浮感与静态贴图表情僵硬两大痛点，`#036` 跑通了 **「Hunyuan3D-2mv 多视图完整精模头（含立体发丝与兽耳） + Blender 护发式颈圈嫁接 + 2048×1024 双区 UV 图集 + WebGL2 `gl.texSubImage2D` 实时原画表情合成」** 闭环。

## 2. 关键工程规范
- **Colab Tesla T4（16 GB VRAM / 13.6 GB RAM）稳定跑通要点**：
  - 动态读取 `torch.cuda.get_device_capability()` 设置 `TORCH_CUDA_ARCH_LIST=7.5` 编译 `custom_rasterizer`；
  - 将 Shape（`hunyuan3d-dit-v2-mv`，`num_chunks=10000`）、Delight 与 Paint（`hunyuan3d-paint-v2-0`，direct fp16 + `meta`-device `assign=True` 降低主机内存峰值）分进程隔离，峰值显存仅 `7.80 GB`，单次生成含 2048 贴图仅消耗 **`0.84 CU`**。
- **护发式颈圈嫁接（`garments/graft_hunyuan_head_3d.py --hair-mode 3d_full`）**：
  - 仅筛选严格位于颈柱内的肤色顶点（`z_hy < -0.73, |x_hy| < 0.25, y_hy < 0.245`）平滑过渡到 `hm08` 真实颈柱中心（`neck_cy ≈ -0.025`），100% 保护下垂的后发与鬓角发梢不被拉扯变形。
  - 骨骼蒙皮：仅下颈柱按高度平滑过渡 `mixamorig:Neck` / `mixamorig:Head`，全部发丝、脸部与狐耳 100% 绑定 `mixamorig:Head`。
- **零额外采样器的 3D 动态表情 UV 系统（`<= 8 samplers` 红线安全）**：
  - `anime_head_sheet.png`（`2048×1024`）分为左半区 `[0.0, 0.5]`（原始 `xatlas` 立体发丝、狐耳与颈部，`anime_head_surf.png` 标 `R=17` HAIR 获得二次元赛璐璐头发高光环与冷灰锁墨）和右半区 `[0.5, 1.0]`（正交投影人脸区，`R=16` SKIN 保持眼瞳通透）。
  - 筛选人脸区三角面时严格排除冷色银白发丝/刘海尖，确保 3D 立体刘海在硬件深度上自然遮挡动态眉毛/眼眶。
  - 离线烘焙无静态眉眼残影的 `anime_head_face_base.png`（保留 Hunyuan 原画腮红与微鼻影，仅平滑擦除静态眼/眉/嘴，外圈用 `#FDE8D7` 扩张防止双线性采样黑边），前端在 `web/player.js` 通过 `renderHybrid2DFaceCanvas` 复用现成手绘五官 PNG 合成后 `gl.texSubImage2D` 脏更新右半区纹理，支持 `平静 / 微笑 / 惊讶 / 微醺害羞 / 冷冽女王`、3 帧自动眨眼与实时鼠标凝视。
  - `live_parts_index.json` 标记 `"hair_mode": "3d_full"` + `"includes_ears": true` 后，前端自动跳过遗留 3D `hair`/`ear_acc` 及 2D 头发夹层，120 FPS 无重影运行。
