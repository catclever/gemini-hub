---
title: 'Zoetrope 统一 640p 多角色工作台、Quad-Tile Face-ROI 动态五官与清透着色器规范 (#022 + #023)'
description: '归档 #023/#022 统一 640p 双角色双机位工作台、Quad-Tile Face-ROI 2D 精绘五官 Pass、彩色锁墨与发丝天使光环、640p
  按需懒加载及 window.ZoetropeStage 嵌入规范。'
date: '2026-12-12'
---

# Zoetrope 统一 640p 多角色工作台、Quad-Tile Face-ROI 动态五官与清透着色器规范 (#022 + #023)

- **生效日期**：2026-12-11
- **适用模块**：`garments/{character_profiles.py,bake_layered_reels.py,hd_sheets.py,state_engine.py}`、`contracts/build_expression_pack.py`、`baker/uv_encoding.py`、`web/{shaders.js,expressions.js,player.js,index.html,styles.css,layered.html,layered_player.js}`、`assets/{expressions/,sheets_hd/,layered_reels/}`

---

## 1. Quad-Tile Face-ROI 虚拟表情 Pass（彻底打破 `hm08` 10×7px 眼眶瓶颈且零 `TEXTURE7` 冲突）
- **背景**：`hm08` 全身 UV 上眼窝可见眼裂仅占 `Δu=0.0098 × Δv=0.0073`（1024px 全图 Canvas 上仅 `10×7 px`），且 `body_base` 主 Pass 的 `TEXTURE7` 需专属留给 `#013/#020` 皮肤伤痕（`marksTex`）。
- **四象限 `1024×1024` 映射契约 (`FACE_ROI_ATLAS_SPEC`)**（小安 `xiaoan_full` 与公主 `kaelina_curvy` 同拓扑同 `uv_sha256` 100% 通用）：
  - **Q1 左上 (`[0..512, 0..512]`) · 右眼微距**：`uv ∈ [0.0237, 0.0597] × [0.3927, 0.4287]`（可见眼裂从 `10×7px` 飙升至 **`~160×156px`**，像素面积增 350×）
  - **Q2 右上 (`[512..1024, 0..512]`) · 左眼微距**：`uv ∈ [0.1033, 0.1393] × [0.3927, 0.4287]`
  - **Q3 左下 (`[0..512, 512..1024]`) · 正脸眉/睫/鼻/颊/唇**：`uv ∈ [0.790, 0.930] × [0.440, 0.590]`，在 `FACE_EXPRESSION_PASS_FRAG_SRC` 中自动完成 90° 逆旋正立还原（`lx=(0.590-uv.y)/0.150, ly=(uv.x-0.790)/0.140`）
  - **Q4 右下 (`[512..1024, 512..1024]`) · 口腔内侧**：`uv ∈ [0.758, 0.924] × [0.864, 0.988]`
- **渲染管线不变量**：
  - 紧随 `body_base` 在 FBO 中执行 4-sampler 轻量 Pass（`u_reelUv @ TEXTURE0`, `u_reelAux @ TEXTURE1`, `u_faceExprTex @ TEXTURE2`, `u_reelDepth @ TEXTURE6`，`gl.depthFunc(gl.LEQUAL)`, `gl.depthMask(false)`, Reverse-Z 偏置 `-0.00008`），非面部像素立即 `discard`；
  - 对高亮度眼白与眼神光（`exprLum > 0.82`）执行亮白保护，不受皮肤 Warm 3S 染暗；
  - `assets/expressions/{xiaoan,kaelina}/*.png`（18 件/角）经外边界 flood-fill + 白底去色溢还原 `C=(C_obs-(1-a)*255)/a` 打包为直通透明 PNG，由 `web/expressions.js` 对单侧眉/睫/腮红自动左右镜像绘制；
  - `body_base_sheet_hd.png` (`2048×2048`) 严禁烤死静态暗色眼瞳或眉唇线（眼窝像素 `min RGB >= 234`），杜绝重影与黑瞳串色。

## 2. `#022` 清透手绘着色器升级 (`web/shaders.js`)
- **彩色锁墨线 (`computeColoredInkColor`, `u_coloredInk`)**：按 `albedoLin` 局部自适应调色（皮肤暖棕红、发丝紫灰/银灰、衣物色相微偏深色），保留连续皮肤 `Part_ID (1/3/4/5)` 归组防内缝与禁用原始法线/AO Sobel 铁律，并引入屏幕空间自适应描边尺度；
- **发丝天使光环 (`computeHairSpecularHalo`, `u_hairHaloStrength`)**：为 `MATERIAL_IDS["HAIR"] (17)` 叠加随光照方向动态流动的双层动漫高光带；
- **屏幕空间水彩纸纹 (`getScreenGrainUv`, `u_stageSize`)**：脱离 UV 缩放，特写机位/缩放下纸纹粗细恒定；
- **矢量线稿通道预留**：预留 `uniform float u_lineartStrength` 与 Manifest v3 `lineart_atlas` 扩展位。

## 3. 统一 640p 双角色 × 双机位衣橱烘焙与 Manifest v3 规范
- **双机位预设 (`garments/character_profiles.py`)**：
  - `full_body`：`ortho_scale = height * 1.24, z_center = height * 0.515`（全量 18 层小安 / 16 层公主含 `footwear/gloves_wrist/neckwear/face_acc/prop`）
  - `bust_closeup`：`ortho_scale = height * 0.455, z_center = height * 0.885`（保留狐耳尖/巫师帽/高马尾完整留白，双眼落于画面 `~0.39` 黄金分割线，跳过下身专用层提速 2×）
- **双角色配装与多态扩展**：
  - 支持 `state_part_override`（公主 `hair` 层实现 `worn`=`hair_high_ponytail` 与 `waist_long`=`hair_long_straight` 0ms 切换）；
  - 接入 `assets/actions/*.json` 真实 52 骨 IK 动画 + `SUBSURF L1` + `FaceNormalTransfer (0.82)` + `abs(z_cam)` Reverse-Z 锁定深度；
  - `baker/uv_encoding.py` 采用 `lossless=True, quality=70, method=3, exact=True`（100% 比特无损，编码提速 ~10×）。
- **前端可用性规范**：
  - 唯一主工作台 `/`（顶栏角色/机位/灯筒 + 4 组 `<details>` 折叠抽屉），`/layered.html` 收拢为兼容重定向，`web/layered_player.js` 退场为轻量重导出桩；
  - 640p 纹理按需懒加载（首屏仅加载活跃穿戴层状态）；
  - 规则应用先校验 `reel.layerRules`（尊重空数组 `[]`）及目标层 `availableStates.includes(to_state)`，防止无 `compressed` 态的紧身衣被误隐藏；
  - 暴露可嵌入舞台控制接口 `window.ZoetropeStage`（`setCharacter/setCamera/setReel/setExpression/triggerBlink/setLayerState/applyWardrobePreset/applyVisualState/getState`）。
