---
title: Zoetrope Phase 2.1 规范：窄肩体态微调、多款式立体服装重塑与 16-bit 深度交互管线
description: 'Phase 2.1 spec: feminine narrow-shoulder xiaoan_full (natural ~6.2-head
  ratio), waist-tucked pleated garments with 16-frame harmonic sway, multi-style layer.variants
  + 9 hand-drawn cel sheets, 16-bit Reverse-Z hole-piercing per-layer damage, direct
  on-stage brush drawing, 2D compressed ears/witch hat, and Pass 5 gl.depthMask(true)
  invariant.'
date: '2026-12-13'
---

# Zoetrope Phase 2.1 规范：窄肩体态微调、多款式立体服装重塑与 16-bit 深度交互管线

> **状态**: Active（已在小安 `xiaoan_full_body_idle_breathe` 与 `xiaoan_bust_closeup_idle_breathe` 640p 全量实装并通过 86/86 自动化单测与实机 WebGL2 四场景核验）。

---

## 1. 素体比例与自然头身比定标（`mannequins/build_mannequins.py`, `garments/export_head_anchors.py`）
- **自然 ~6.1–6.4 头身比例铁律**：不放大 2D 头模做大头娃娃比例（`full_body` 保持 `head_scale ∈ [0.265, 0.278]`，`bust_closeup ∈ [0.687, 0.720]`），而是通过精修 3D 躯干比例消除欧美写实平肩感：
  - `xiaoan_full` 经 `compute_feminine_tailoring_coords`（同步作用于 `body` 网格与 MPFB2 `joint-*` 骨骼定位辅助体，严守 `13,380` 顶点与 `uv_sha256` 100% 比特一致）实现窄肩溜肩（`-4mm` 肩峰下斜）、纤细上胸腔（下胸围 `67.3cm`）、收腰（`64.7cm`），完整保留 `+14.9cm` C-cup 前突与 `99.5cm` 丰润圆臀（`WHR = 0.650`）。
  - `actions/library.py` 的 `idle_breathe` 采用优雅松弛 A-pose（双臂自然外展留出细腰负空间，48 帧无缝循环）。

## 2. 服装立体剪裁、16 帧呼吸微摆与多款式 `variants` 契约
- **收腰束衫与 18 折百褶裙（`parts/build_parts.py`, `garments/state_engine.py`）**：
  - `top_puff_sleeve` 与 `top_fitted` 下摆收束至 `z_norm=0.616`（`+4.8–5.4mm`），由高腰裙/短裤腰头（`z_norm=0.628, +9.4mm`）通过 16-bit Reverse-Z 深度自然束腰包裹；`_enforce_tucked_top_clearance` 严禁跳过 `sd < 0` 的体内深层顶点，确保 100% `zero_clip=True`。
  - `top_puff_sleeve` 改水滴灯笼袖，且 `state_compressed` 强化至 `sleek_r + 0.03 * excess`（袖宽可见收缩 `>= 25%`）；`outerwear_cloak` 重塑为正面可见的包肩森林短斗篷。
  - `bottom_skirt_a_line` 与 `bottom_skirt_pleated_long` 拥有 18 折放射立体百褶（`compute_fluted_box_pleat_wave`）；烘焙阶段注入 16 帧周期无缝的 `compute_harmonic_cloth_sway_deltas` 呼吸微摆 + 逐帧 `body_bvh` 零穿模钳制。
- **手绘赛璐璐全套高清画纸（`contracts/build_cel_wardrobe_sheets.py`）**：
  - 全套 9 张 1024px 手绘赛璐璐贴图 + 512px 材质贴图（44px 暖底色外扩）：`top`、`top_compressed`、`top_fitted`、`bottom`、`bottom_pleated_long`、`bottom_shorts`、`outerwear`、`legwear`、`footwear`；以及直通 Straight-Alpha 2D 压扁飞机狐耳 `ears_2d_compressed.png` 与 2D 森林女巫帽 `headwear_witch_hat_2d.png`（注册于 `head_2d_spec.json`）。
- **多款式清单结构（`layer.variants`）**：向后兼容 v2.4/v3.0 顶层 `states/sheet`，额外声明 `variants[]` 供工作台热切款式（小安上衣 2 款、下装 3 款），并隔离每款式独立的涂鸦与战损画布（`key = ${layerId}:${variantId}`）。

## 3. WebGL2 深度交互、着色与状态铁律（`web/player.js`, `web/shaders.js`, `web/head2d.js`）
1. **16-bit Reverse-Z 真实深度拾取 & 破口穿透**：
   - 加载图层状态时同步提取 CPU `depthImageData`，点击/画笔拾取时解码 16-bit Reverse-Z 取相机最近可见图层（彻底杜绝背部披风劫持正面点击）；并检测该图层局部破损图 `dmgR > 128`，实现二次点击破口自动穿透至下层内衣/皮肤。
2. **逐层独立破损贴图（彻底杜绝局部 UV 串层克隆）**：
   - `this.wardrobeLayerDamages` 为每件衣服/款式分配独立 `mipmap: false` Straight-Alpha 破损纹理，点上衣绝不再向同局部 UV `[0.04..0.48]` 的短裙克隆破洞；着色器新增焦墨破口边缘与投影毛边以增强浅色衣物可读性。
3. **舞台 60fps 直绘画笔（`#stage-tool-bar`）与衣橱 UV 参考线**：
   - 主舞台下方提供互斥三模式栏（`互动观览 / 舞台画笔 / 指哪打哪划痕`），拖拽衣服/皮肤即通过 16-bit 深度拾取实时绘制圆头连续笔迹（含 `0.14` UV 跨岛防拉丝保护），并恢复衣橱模式下的动态 `#uv-guide-overlay`。
4. **洁净赛璐璐仅限皮肤 + Pass 5 深度写掩码铁律**：
   - `u_celCleanMode` 的 AO 提亮（`mix(0.92, 1.0, rawAo)`）严格限定于 `isSkinMat`（`matId == 16`），非皮肤衣物保留完整 3D AO 折痕与方向光赛璐璐明暗带。
   - **WebGL2 防坑铁律**：凡在 FBO 内执行过 `gl.depthMask(false)`（如 Hybrid 2D 头模 Pass 3 / Pass 5 `headwear_2d`），在 Pass 结束及每帧 `gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT)` 之前**必须显式恢复 `gl.depthMask(true)`**，否则下一帧深度缓存清零静默失效导致 3D 躯干全屏被旧深度遮挡消失。
