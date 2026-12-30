---
title: Zoetrope 写实艺术素体全链路精雕、胸臀柔体动态与跨角色头身肤色对齐规范（#087/#088/#089/#097）
description: Full-body BJD sculpted L1 live mannequin (#087), 2048px full-anatomy
  skin & 1024px surface maps (#088), Pass 0 TEXTURE1 tangent-space skin normals +
  L1 proxy downsampling + restrained bust/glute soft-tissue jiggle & back-spine hole
  fix (#089), and universal head-to-body skin-tone alignment (#097).
date: '2026-12-30'
---

# Zoetrope 写实艺术素体全链路精雕、胸臀柔体动态与跨角色头身肤色对齐规范（#087 / #088 / #089 / #097）

- **生效日期**：2026-12-30
- **关联任务**：`#087`（实时 L1 细分精雕与 2048px 法线/1024px AO 烘焙）、`#088`（全身 2048px BJD 皮肤与 1024px Surface Map）、`#089`（WebGL2 Pass 0 法线着色、L1 代理降采样与胸臀克制柔体动态）、`#097`（跨角色头身肤色自动对齐机制）
- **核心模块**：`garments/body_anatomical_sculpt.py`、`garments/export_live_assets.py`、`garments/skin_tone_align.py`、`garments/hd_sheets.py`、`garments/character_profiles.py`、`web/live_gbuffer.js`、`web/shaders.js`、`web/gl_utils.js`、`web/reel_engine.js`、`web/live_stage_controller.js`

---

## 1. 离线保底与实时 `SUBSURF L1` 全身解剖精雕（#087）

- **零破坏双轨契约**：离线 `assets/mannequins/<preset>/<preset>.blend` 严格维持 13,380 顶点 / `uv_sha256` / 52 骨不变，现有 29 件服装与 28 份 `cloth_morphs/*.npz` 零重烘；实时 `assets/live_parts/<preset>/body_base.glb` 在所有服装切片完成后独立执行 `SUBSURF Level 1`（`53,514` 独特顶点 / `70,149` glTF 顶点，消除臀部 28–43mm 粗面折角）。
- **12 组全身自动地标 + 写实艺术人偶（BJD）微浮雕（`garments/body_anatomical_sculpt.py`）**：
  - 自动探测锁骨、肩胛骨、左右胸峰与法向、下胸缘、腰最窄处、肚脐、耻骨/裆部、腰窝、臀峰与下臀微笑线、肩三角肌、肘部、膝盖、小腿肚与脚踝；
  - 覆盖 3D 深凹肚脐、下胸缘折痕/乳沟/克制艺术胸点（`<= +1.05mm`）、锁骨脊与锁骨窝、肋骨弓、腹白线/马甲线、人鱼线与腹股沟折痕、上背肩胛骨、脊柱沟、维纳斯酒窝、臀沟与下臀微笑线、三角肌/肘部、膝盖髌骨/膝窝、小腿腓肠肌及脚踝内外踝/跟腱双凹沟。
- **硬安全门禁**：
  - **法向同向门控 Catmull-Clark 收缩补偿**：仅当 `dot(n_l1, n_l0_nearest) >= 0.72` 时恢复 90% 收缩（上限 `1.1mm`），杜绝胯部/臀沟/腋下对侧壁面误算外推尖峰；
  - **总外扩上限**：任意顶点合成位移严格 `<= +1.20mm`；
  - **头颈 0.000mm 焊接保护**：`y >= min(head_cut_y - 0.05, y_min + 0.855 * H)` 处位移严格 `0.000mm`、法线严格中性 `(128,128,255)`、AO `>= 0.965`。
- **2048px 切线空间 Normal Map 与 1024px Cavity-AO 冻结契约**：
  - 路径：`presets.<preset>.body_normal_map = "assets/live_parts/<preset>/normal/body_base_normal_hd.png"`（`2048×2048` RGB PNG，PIL 左上原点，中性 `(128,128,255)`，`8px` UV 扩边，`DEFAULT_NORMAL_DETAIL_GAIN = 1.35` + `tanh` 防翻转限幅）；
  - 物理极性不变量：`R+` 指向图右 `+u`，`G+` 指向图上 `-y_img / Blender +V`，`B+` 指向外法线 `+N`（肚脐凹坑上壁 `G<128` 暗、下壁 `G>128` 亮、左壁 `R>128`、右壁 `R<128`）；
  - `body_ao_map` 升级至 `1024×1024` Cavity-Fused AO。

---

## 2. 全身 `2048px` BJD 皮肤精绘与 `1024px` Surface Map（#088）

- `garments/hd_sheets.py` 将 3D 投影精绘从 `yn ∈ [0.515, 0.855]` 扩展至全身（含骨盆人鱼线/腹股沟、上背肩胛骨、腰窝/臀沟/下臀微笑线、羽化浅蜜桃艺术乳晕与胸点柔光、肩肘/膝盖髌骨与蜜桃红晕/小腿/脚踝跟腱与指尖微气色），共 52 项解剖掩码；
- `body_base_surface_hd.png` 升至 `1024×1024`（`R=roughness, G=warm_sss, B=spec_sheen, A=255`），保留 `--only-skin-and-underwear` 独立更新不覆写手绘外衣，严守眼眶 `min RGB >= 220` 与上颈平滑回归基底色。

---

## 3. WebGL2 Pass 0 皮肤法线、L1 代理降采样、雕塑光影与方案 C 柔体动态（#089）

- **L1 碰撞代理确定性降采样**：`web/live_gbuffer.js` `_buildBodySurfaceProxyCache()` 在面对 L1（`>5500` 候选点）时按 2.0 cm 体素分层均匀降采样至 `4,280` 点，守住 `4000 <= count <= 5500` 与 CPU XPBD 性能预算。
- **Pass 0 `TEXTURE1` 皮肤法线（0 新增 Pass 1 采样器、0 新增顶点属性）**：
  - `LIVE_GBUFFER_FRAG_SRC` 在 `TEXTURE1` 绑定 `u_normalTex`（缺失/加载中/非素体回退 1×1 中性纹理），采用缩放不变 Christian Schüler cotangent frame 并补偿 Pass 0 `clip.y = -clip.y` 翻转；默认 `bodyNormalStrength = 1.28`，锁骨与四肢（`partId 4/5`）满幅生效，`partId == 1` 与 `v_restY >= headCutY - 0.05` 归零；暴露 `window.ZoetropeBodyDetail`。
- **Pass 1 雕塑光影与背部脊柱修复（`web/shaders.js`）**：
  - 躯干/四肢（`u_isBodyBase > 0.5 && u_realisticSkinVolume > 0.5 && !isHeadNeck`）采用斜上方雕塑主光 `normalize(-0.46, 0.62, 0.64)` + `wrap = 0.34` + 克制侧逆丝缎轮廓光，解决旧正面强 wrap 吃平微法线的问题；
  - 将 `isEyeSocketUv` / `isInnerMouthUv` 严格门控于 `abs(refPid - 1.0) < 0.5`，根治 `hm08` 后背脊柱 60 个顶点与眼眶 UV 盒重叠导致的 180° 裸背三角形破洞。
- **方案 C：胸/臀自然克制柔体二次动态（`_stepSoftTissueJiggle`）**：
  - 在 `LiveRigController.evaluate(dt)` 紧邻 `_stepAplusArmSway(dt)` 处以零 GC 二阶弹簧阻尼求解左右独立胸点（`Spine2`）与臀峰（`Hips`），复用 `soft_tissue.zones.{bust, waist_hip}` 实现小安丰润柔和 / 公主紧致克制（高阻尼 `zeta ∈ [0.62, 0.70]`，硬限幅胸 `<= 7.5/5.5mm`、臀 `<= 4.5/3.0mm`，瞬移 `> 0.25m` 自动归零）；
  - 穿着未褪下 `underwear_bralette` 时自动施加 `0.48×` 文胸承托衰减；Pass 0 pre-DQS（`#067` 皮肤压凹之后、DQS 之前）通过 6 个 uniform 施加高斯柔动 + 解析法线偏转，并按 `1.0`（素体）/ `0.96`（`second_skin_elastic`）/ `0.85`（`fitted_knit`）/ `0.0`（宽松与刚性件）同频同相联动防穿模；暴露 `window.ZoetropeSoftTissueJiggle`。

---

## 4. 跨角色头身肤色自动对齐机制（#097）

- **自动头色标定与色板派生（`garments/skin_tone_align.py`）**：
  - `extract_head_skin_tone` 自动从 `anime_head_face_base.png` 脸颊/下颌 ROI（回退 `anime_head_sheet.png` / `character_profiles.py`）采样基准头色 `head_skin_rgb`，按色度冷暖计算连续 `coolness ∈ [0, 1]`（小安 `0.00` 保持暖蜜桃 0 漂移；公主 `0.86` 识别冷白瓷）；
  - `derive_harmonized_skin_palette` 自动将 15 项 BJD 皮肤基底、阴影、乳晕与关节红晕派生为清透冷白瓷樱花粉玫瑰体系（`skin_base` 锁定头色，`body_lift = 0.016 * coolness` 避免与贴图基底二次叠加过曝），通过 `--sync-skin-alignment` 写入 `live_parts_index.json` 的 `skin_tone_alignment` 字段。
- **Pass 1 实时色温与亮度对齐（`u_skinToneAlign`）**：
  - 0 新增采样器，按 `(coolness, bodyLift, shadowCoolShift, enabled)` 动态插值阴影、腔体 AO、3S 散射、主光暖黄权重、高光与边缘光色温，并同步 `head_skin_rgb` 至 `u_head2dSkinBaseRgb` 颈部过渡桥；实测公主脸 `[248,233,218]` vs 颈 `[249,234,220]` / 上胸 `[246,229,220]` / 腹 `[249,234,225]` 高度一致，小安零漂移；暴露 `window.ZoetropeSkinToneAlign`。

### 复现命令
```bash
# 1. 重导双角色 L1 精雕素体 + 2048px Normal + 1024px AO（macOS 需沙箱外运行 bpy）
/Users/kael/Projects/zoetrope/.venv/bin/python garments/export_live_assets.py --preset all --only-body --body-subsurf 1

# 2. 刷新双角色头身对齐 2048px BJD 皮肤 + 1024px Surface Map + 同步 live_parts_index.json
/Users/kael/Projects/zoetrope/.venv/bin/python garments/hd_sheets.py --character all --only-skin-and-underwear --sync-skin-alignment
```
