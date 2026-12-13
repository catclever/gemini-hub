---
title: Zoetrope Phase 2.2 规范：真人比例回归、真实立体胸型 A+B+C、三层帽发夹心与 MRT 层间接触阴影
description: 'Phase 2.2 spec: Stage 1 V1.2 realistic body restoration, realistic volumetric
  bust Plan A+B+C (nude/lingerie/garments), 3-layer hat-hair sandwich with crown hair
  tuck, MRT COLOR_ATTACHMENT1 Reverse-Z inter-layer contact shadows, and streamlined
  pure Point-and-Shoot scratch UI.'
date: '2026-12-13'
---

# Zoetrope Phase 2.2 规范：Stage 1 真人比例回归、真实立体胸型 A+B+C、三层帽发夹心与 MRT 层间接触阴影

> **状态**: Active（已在小安 `xiaoan_full_body_idle_breathe` 与 `xiaoan_bust_closeup_idle_breathe` 640p 全量实装并通过 101/101 自动化单测与 120 FPS 实机 WebGL2 验收）。

---

## 1. Stage 1 V1.2 真人比例回归（`mannequins/body_presets.json`, `mannequins/build_mannequins.py`）
- `xiaoan_full` 完整恢复 Stage 1 V1.2 真实体态定标：`H=1.6044m`、`Bust=87.1cm`、`UB=71.1cm (+16.0cm)`、`W=68.2cm`、`Hip=99.1cm`、`Calf=11.29cm`，`13,380` 顶点、`face_topology_sha256` 与 `uv_sha256` 100% 比特一致；保留优雅松弛 A-pose `idle_breathe` 与自然 ~6.2 头身 2D 头部锚点缩放（`scale=0.2650 / 0.6875`）。

## 2. 真实立体胸型三管齐下方案（A + B + C，贯通纯素体 / 内衣 / 外衣 / 半褪 / 战损湿水）
- **方案 A — Shader 皮肤分区真实体积光影（`web/shaders.js`, `u_realisticSkinVolume`, 默认 ON）**：
  - 严格按 `Part_ID`（`aux.a`）分治：
    - `partId == 1`（`HEAD_FACE` 脸颈）：保持洁净赛璐璐平涂（`mix(0.92, 1.0, rawAo)`），与 2D 精绘头模 `#FDE8D7` 零接缝衔接；
    - `partId == 3`（躯干/胸部）与 `partId == 4/5`（四肢）：恢复真实 Cycles 3D 乳沟/下胸缘 AO（`mix(0.50, 1.0, rawAo)`，配暖桃红暗部 `vec3(0.87, 0.67, 0.63)`，绝不发灰）、平滑解剖缠绕漫反射 `clamp((N·L + 0.45)/1.45, 0, 1)`、明暗交界暖桃红 3S 次表面散射带、以及受 `surface_map.b` 与 `1.0 - roughness` 调制的柔和肤质高光；**严守皮肤零 Sobel 铁律**与 Pass 1 严格 `<= 8` 纹理单元上限。
- **方案 B — 3D 网格投影 2048px 精绘解剖肤质（`garments/hd_sheets.py`）**：
  - 纯 Python/NumPy 解析 `.glb` 三角面并直接投影至 `2048×2048` `hm08` UV 空间，精准绘制锁骨窝、暖桃红胸谷阴影、下胸重力圆弧柔影与上斜坡柔光，同步生成精确对齐的 `512×512` `body_base_surface_hd.png`（`R=roughness, G=warm_sss, B=spec_sheen`），同时保持眼眶零暗色渗漏（`min RGB >= 220`）。支持 `--only-skin-and-underwear` 独立更新而不覆盖手绘赛璐璐外衣贴图。
- **方案 C — 服装覆胸剪裁与 16 帧呼吸重力微动（`parts/build_parts.py`, `garments/bake_layered_reels.py`, `contracts/build_cel_wardrobe_sheets.py`）**：
  - `compute_bust_contour_radial_delta` 为 `underwear_bralette`、`inner_top_camisole`、`top_fitted`、`top_puff_sleeve` 塑造贴合下胸缘托举线与温和胸谷起伏（双 BVH `0/0` 穿模）；`outerwear_cloak` 加宽柔化前领 V 口消除颈根贴边；`compute_bust_breath_micro_motion_deltas` 在 16 帧呼吸中对前胸顶点施加循环无缝的 `~2.0mm` 滞后微动（同步覆盖素体与各层上装）。

## 3. 三层帽发夹心 + 发冠压服 & MRT 深度差层间接触阴影
- **三层帽发夹心（`assets/heads_2d/xiaoan/headwear_witch_hat_{back,shadow,front}_2d.png`, `web/head2d.js`, `web/player.js`）**：
  - 8-Pass 黄金合成顺序：`headwear_2d_back`（后帽檐在 `hair_back` 后）→ `hair_back` → 3D MRT 躯干/衣橱 → `face_composite_2d` → `ears_2d_compressed` → `hair_front`（开启 `u_hatCrownCompress` 顶点发冠压服，在 `uv.y ∈ [0.13, 0.34]` 向内收 `~3.2%`、下压 `~1.2%`）→ `headwear_2d_shadow`（帽檐曲面柔影落在刘海与额头）→ `headwear_2d`（前冠与饰带），每帧 FBO `clear` 前及 Pass 5 后强制恢复 `gl.depthMask(true)`。
- **MRT 屏幕空间层间接触阴影（`web/shaders.js`, `web/player.js`, `#contact-shadow-toggle`, 默认 ON）**：
  - `this.layerFbo` 增挂 `gl.COLOR_ATTACHMENT1`（`layerMetaTex`, `RGBA8`, `gl.NEAREST`），Pass 1 输出 `fragMeta = vec4(revZ_hi, revZ_lo, u_layerGroupId, 1.0)`（仍为严格 **8 纹理单元**）；非 MRT Pass 切回 `[COLOR_ATTACHMENT0]`；最终合成 Pass（严格 **2 纹理单元**）执行 8 方向光偏邻域采样（`2.0..4.5px`），仅当 `abs(nLayerId - myLayerId) > 0.015` 且邻居更近（`dz > 0.0012`）时施加暖色层间接触阴影，彻底杜绝单表面自阴影噪点。

## 4. 统一纯净「指哪打哪」划痕工作流
- 抽屉 03 收拢隐藏旧版手动目标层下拉与按区域添加按钮（`#vs-legacy-manual-controls`），全站统一使用 16-bit Reverse-Z 深度拾取 + 破口穿透 + 逐层独立破损纹理的 **`⚔️ 指哪打哪划痕`**。
