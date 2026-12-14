---
title: Zoetrope 跨角色「无颈头模（下颌切口）」× 3D 连续脖颈规范 (V1.0)
description: 'Cross-character Head-Only / Jawline-Cut 2D art spec & 3D continuous
  neck WebGL2 contract (Plan A): zero dual-neck corner/Adam''s apple, character-agnostic
  u_head2dSkinBaseRgb uniform, partId==1/3 neck-cap cut, chin-hinge ratio-invariant
  scaling, zero Blender re-bake, <=8 samplers.'
date: '2026-12-14'
---

# Zoetrope 跨角色「无颈头模（Head-Only / 下颌切口）」× 3D 连续脖颈规范 (V1.0)

> **适用范围**：所有接入 Zoetrope 360° 伪连续转盘与 640p 多动作灯筒的 2D 精绘头模角色（小安、公主及未来任意体型/肤色新角色）。
> **解决痛点**：彻底根治 2D 手绘脖颈与 3D `body_base` 脖颈在脖子中段（喉结处）硬拼接导致的斜率折角（`<` 突出角）、一图多角（`45°` vs `67.5°` vs `90°`）失配、2D 描边收尾断层与跨体型人工调参问题。

---

## 一、2D 手绘 / AI 生图硬性出图规范（Art Spec）

后续为任何新角色制作多视角 2D 头模资产（`1024×1024` Straight-Alpha，`premultiplied_alpha: false`）时，必须遵守以下 4 条规范：

1. **正面 / 3/4 侧颜 / 正侧 90°（`face_head`）只画头颅与闭口下颌线（Jawline）**
   - 严禁绘制脖颈、喉部轮廓、锁骨分叉与肩部皮肤；
   - 保持清晰完整的闭口下颌线（暖棕色细描边），下颌线下方仅允许留一条 **8–24px 的半透明柔和下颌投射阴影羽化带**（暖桃红阴影色约 `skin_base_rgb * [0.854, 0.655, 0.679]`，峰值 alpha `<= 110`，水平范围严格限定在颈宽 X 内、不得溢出到头侧透明空气中）。
2. **背面 180°（`hair_back_head_only`）只画后脑勺发冠与发尾**
   - 严禁绘制后颈皮肤；发尾底部直接透明收口，落于 3D 连续后颈之上。
3. **跨视角统一比例与下颌基准线**
   - 四个视角（`0° / +60° 3/4 / 90° 正侧 / 180° 正背`）在 `1024×1024` 画布内共享统一的头冠-下颌高度与统一 `chin_hinge_anchor`（下巴尖端纵坐标对齐 `front` 的 `chin_y`，颈轴中心横坐标与正面偏差 `<= 0.008`）。
4. **旧含颈原画自动无损转换**
   - 若存量角色原画已包含脖颈，可通过 `contracts/build_2d_head_pack.py` 中的 `extract_head_only_jawline_cutout()` 自动检测闭口下颌线、裁除下段脖颈、生成下颌柔影，并对背面分离冷色头发与暖色后颈，生成合规的无颈头模资产（同时保留旧版 `face_base.png` / `neck_base.png` 向下兼容）。

---

## 二、`head_2d_spec.json` 跨角色 Schema 契约

在保留原有顶层字段 100% 向后兼容的前提下，启用无颈头模模式需声明：
- `"neck_ownership": "3d_body"`（引擎据此自动切换至 Head-Only 3D 脖颈管线；未声明或 `"2d_head"` 时自动回退旧管线）；
- `"skin_base_rgb": [R, G, B]`（0–255 或 0–1，角色基准肤色，直接驱动 Pass 1 3D 脖颈肤色桥接，无需修改着色器源码）；
- `"view_transition_deg": 0.0`（离散视角边界瞬间赛璐璐切换，彻底避免双曝光三眼四耳重影）；
- 各视角分层与锚点：
  - `views.front.layers.face_head`
  - `views.three_quarter.layers.face_head`
  - `views.side_90.layers.face_head`
  - `views.back.layers.hair_back_head_only`
  - 全视角 `anchors.chin_hinge_anchor: [neck_x_norm, chin_y_norm]`

---

## 三、WebGL2 着色器与下颌铰链运行契约（零重烘焙、零额外采样器）

1. **严格守住硬件采样器与兼容红线**
   - Pass 1（`FRAGMENT_SHADER_SRC`）保持 `<= 8` `sampler2D`（`TEXTURE0..7`，严禁 `TEXTURE8`），保持 `uniform vec3 u_head2dCutParams;` 签名不变；
   - 新增 3 个零采样器开销 uniform：
     - `uniform float u_head2dNeckMode;`（`1.0` = Head-Only / 3D 脖颈模式，`0.0` = 旧版兼容模式）
     - `uniform float u_head2dHeadScale;`（当前帧 `baseHeadScale`，保证 `full_body` `~0.216` 与 `bust_closeup` `~0.574` 自适应缩放）
     - `uniform vec3 u_head2dSkinBaseRgb;`（由 `head_2d_spec.json` 的 `skin_base_rgb` 注入，替代写死的 `#FDE8D7`）
2. **3D `body_base` 精准去头留颈规则（`web/shaders.js`）**
   - 在头部包围盒内（`dxNeck < headCutXHalf && v_cellUv.y < neckY + hScale * 0.22`）：
     - `partId == 1`（3D 头部/下巴）：仅保留藏于 2D 发尾/下颌后方的极小上颈圆柱帽 `inNeckCap = (v_cellUv.y >= neckY - hScale * 0.064) && (dxNeck <= hScale * 0.112)`（彻底封死短发 `90°/112.5°/270°` 后颈发缝，同时 100% 切除前凸的 3D 下巴与颅骨）；
     - `partId == 3`（完整光滑 3D 脖颈）：仅裁除极高位耳后乳突尖刺（`v_cellUv.y < neckY - hScale * 0.068`），其余从下颌正下方一直到锁骨与胸口 100% 原样保留。
   - **肤色零阶跃桥接**：`inNeckCap` 内残存的 `partId == 1` 像素直接使用与 `partId == 3` 颈顶完全一致的 `srgbToLinear(u_head2dSkinBaseRgb)` 透亮瓷肤着色；`partId == 3` 沿 `[neckY + hScale * 0.05, neckY + hScale * 0.26]` 从纯净基准肤色（`0.94` 混合）平滑过渡到锁骨以下的真实立体胸型着色（`u_realisticSkinVolume`）。
3. **下颌铰链等比缩放与无损迁移（`web/head2d.js` + `web/player.js`）**
   - `computeHead2DTransform(..., { headOnly3DNeck: true })` 将缩放枢轴从脖子中段切换至 `chin_hinge_anchor`，落点锚定 `[neckX, neckY + baseHeadScale * 0.0058]`，且 `face_base` / `hair_back` 采用 `neckRigMode = 0.0`（取消下颈橡皮筋拉伸）。
   - 头身比滑块在 `5.5 ~ 7.5` 任意滑动时，2D 下颌底缘世界纵坐标漂移 `< 0.0001`，始终稳坐于 3D 上颈顶端；**新角色（无论女体/男体/娇小/高挑或任何肤色）接入后完全无需手工标定 `neck_profile_knots`！**
