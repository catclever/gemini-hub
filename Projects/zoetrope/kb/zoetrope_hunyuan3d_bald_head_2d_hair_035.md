---
title: 'Zoetrope 实验 #035：Hunyuan3D 纯 3D 原画头 + 2D 精绘头发夹层方案'
description: Colab Hunyuan3D-2mv pure 3D anime bald head grafted onto hm08 body with
  2D illustrated hair sandwich (hair_mode=2d_overlay), neck-axis weld fix, and hairline
  underpaint rules.
date: '2026-12-17'
---

# Zoetrope 混合头部架构 #035：Hunyuan3D-2mv 纯 3D 原画头 + 2D 精绘头发夹层

## 1. 核心验证结论
相比 `#033` 的纯代码数学捏脸，**「从角色原画生成无发正/侧/背三视图 -> Colab GPU 跑 `Hunyuan3D-2mv` 生成纯 3D 光头精模 -> Blender 自动颈圈嫁接与发际线发底补色 -> 前端用 2D 原画 `hair_back` / `hair_front` / `ears_2d` 前后夹层」**在颜值还原度、颈部无缝衔接与 120 FPS 实时渲染上取得压倒性突破。

## 2. 关键管线与避坑要点
- **多视图输入规范 (`tencent/Hunyuan3D-2mv`)**：
  - `view2idx`: `{'front': 0, 'left': 1, 'back': 2, 'right': 3}`，其中 `left` 为角色鼻尖朝左（相机看角色左耳）。
  - 不可直接喂裁剪过额头的 `face_head.png`，必须先生成完整无发三视图（纯白底、同水平眼线/下巴线、透明抠图保留眼白不透明）。
- **Colab 环境兼容补丁（Python 3.13 / Torch 2.14 / `transformers 5.x` / `diffusers 0.43`）**：
  - 严格遵循 `colab-usage` SOP（GPU VM 内禁止运行 `rclone` 二进制，仅传小文件 via `colab_upload`/`colab_download`）。
  - 仅在 `hy3dgen/shapegen/pipelines.py` 对 DINOv2 conditioner 做 `transformers 5.x` key 重映射，在 `multiview_utils.py` 加 `trust_remote_code=True`，L4 24GB 峰值显存 `12.35 GB`、整次推理含贴图仅耗 `0.95 CU`。
- **Blender 嫁接三大关键几何/贴图规则 (`garments/graft_hunyuan_head_3d.py`)**：
  1. **真实颈柱中心测量**：测量 `hm08` `body_base` 颈圈时，**严禁按 `cranium_cy` 过滤**（否则会丢弃后颈导致中心前移 2cm 形成前喉水平台阶）；须取 `z in [z_neck_weld - 0.014, z_neck_weld + 0.004]` 且 `|x| < 0.060` 的完整圆柱均值（`xiaoan_full` 真实 `neck_cy ≈ -0.025`），并将底部轻微内收（`0.72~0.92×`）埋入 `body_base` 颈柱内。
  2. **双区 UV 贴图清理**：前额与五官（`z < 0.58, y < -0.18`）100% 保持原画暖肤色 `#FDE8D7`（确保碎刘海缝隙自然）；耳后太阳穴与后颅顶（`y > -0.10` / `|x| > 0.48, y > -0.22`）改涂角色同色发底（小安 `#ECEEF5`），既彻底抹掉 `hunyuan3d-paint-v2-0` 的脑后伪影，又让 2D 鬓角间隙无缝融合为发量。
  3. **前端 `hair_mode: "2d_overlay"` 夹层机制 (`web/live_gbuffer.js`, `web/player.js`)**：在 `live_parts_index.json` 的 `anime_head_3d` 中声明 `"hair_mode": "2d_overlay"` 后，Live 渲染器保留 Stage 0b（2D `hair_back` 在 3D 身体与 3D 头之后）与 Stage 3（2D `ears_2d` + `hair_front` + 背面 `backHairTex` 覆于 3D 头之上），仅跳过 Stage 3 的 2D `face_base` 与 `neck_base`，零回归不影响离线灯筒与 `kaelina` 原模式。
