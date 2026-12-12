---
title: Zoetrope 混合管线规范：3D 躯干 × 2D 精绘头模与洁净赛璐璐躯干
description: 'Hybrid 3D-Body × 2D-Art-Head architecture spec: 4-layer straight-alpha
  2D head pack contract, zero-rebake UV-decoded 16-frame bone anchors, Golden FBO
  Composite Order (<=8 samplers), Clean Anime Cel Body shader, and cel blouse texture
  pipeline.'
date: '2026-12-12'
---

# Zoetrope 混合管线规范：3D 躯干动作 × 2D 精绘头模与洁净赛璐璐躯干（Hybrid 3D-Body × 2D-Art-Head）

> **状态**: Active（已在小安 `xiaoan_bust_closeup_idle_breathe` 与 `xiaoan_full_body_idle_breathe` 640p 实装并通过端到端 WebGL2 验收；公主 `kaelina` 锚点已就绪，待 2D 头部图包接入）。
> **定位**: 回归 Zoetrope 原始设计哲学——「动作与立体换装由 3D 驱动，头/发/耳/五官等精细部位由 2D 精绘负责」，突破 `hm08` 写实小眼眶与 `bmesh` 积木发片的美术天花板。

---

## 1. 架构分层与黄金合成顺序（Golden FBO Composite Order）

在统一主舞台（`/`，`web/player.js` + `web/shaders.js` + `web/head2d.js`）中，当当前灯筒同时具备 `head_anchors_2d` 与 `head_2d_pack` 且 `#hybrid-head2d-toggle` 开启时，主舞台按以下严格层级与纹理单元预算合成（每 Pass 严格 `<= 8` 纹理单元，**严禁 `TEXTURE8`**）：

1. **Pass 0 — 2D 后发层 (`hair_back.png`, 1 sampler)**
   - 渲染在 3D 躯干与衣橱之后（最底层），由 8×8 软网格（`buildSoftMeshGrid`）驱动自然发尾呼吸摆动与灯笼暖光。
2. **Pass 1 — 3D 躯干 + 多层衣橱 + `#013/#020` 战损/印记/涂鸦（8 samplers）**
   - 启用 **3D 写实头颅裁剪**（`u_head2dCutActive=1.0`, `u_head2dCutParams=(neckCutY, headCutY, centerX, halfW)`）：在片段着色器中干净裁除 `hm08` 眼/口岛与 `headCutY` 以上的 3D 写实头模，仅保留颈根以下与 2D 脖颈自然衔接。
   - 跳过 3D `hair` 与 `ear_acc` 图层（保留 3D `neckwear` / `top` / `bottom` / `outerwear` / `underwear` / `legwear` / `footwear` / `gloves_wrist` / `prop`），100% 兼容 18 层多层换装、半褪、局部 UV 战损撕裂、浸湿透肉、吻痕咬痕印章与活页实时涂鸦。
   - 启用 **Clean Anime Cel Body（洁净赛璐璐躯干着色）**（`u_celCleanMode=1.0`）：将 3D 躯干皮肤 AO 从写实灰泥提亮至 `mix(0.92, 1.0, rawAo)`，并用与 2D 头模肤色 `#FDE8D7` 1:1 对齐的暖桃粉赛璐璐暗部替代灰黑阴影。
3. **Pass 2 — 2D 精绘面部 + 动态五官合成层（Canvas2D `face_composite_2d` -> WebGL2 1 sampler）**
   - `renderHybrid2DFaceCanvas` 将 `face_base.png`（1024×1024 精绘无五官底脸，颈底带 22px 柔和羽化）与精绘 `assets/expressions/<char>/` 透明组件（超大日系虹膜 `iris.png` + 瞳孔追鼠偏移 + 3 帧眨眼 + 左右镜像睫毛/眉毛/腮红 + 表情口型）合成到离屏画布，整体附着在颈部锚点上方并自然覆盖颈接缝。
   - 不绘制重复 Canvas2D 鼻点（保留 `face_base.png` 精绘鼻影）。
4. **Pass 3 — 2D 兽耳层 (`ears_2d.png`, 1 sampler)**
   - 基于 `ear_pivots.{right,left}` 左右枢轴独立旋转；当 3D `headwear`（如女巫帽）穿戴时自动平滑下压外折（`earFoldRad = 0.58` rad）防止穿帮。
5. **Pass 4 — 2D 前发与空气刘海层 (`hair_front.png`, 1 sampler)**
   - 叠加在五官与耳根之上，通过着色器空气刘海微透效果隐约透出眉眼线条，并用 8×8 软网格模拟侧鬓呼吸晃动。
6. **Pass 5 — 可选 3D 前置头饰/面饰层（`face_acc` / `hair_ornament` / `headwear`）**
   - 保持 3D 真实透视叠在 2D 前发之上（如女巫帽稳坐前发额头上方、不压眼眉，眼镜贴合眼眶），若开启 3D 传统模式（关闭混合 2D 头模）则无缝回退至 Phase 1 Quad-Tile Face-ROI 管线。

---

## 2. 2D 头部精绘资产包契约（`head_2d_spec.json`）

- **构建脚本**: `contracts/build_2d_head_pack.py`
- **目录与索引**: `assets/heads_2d/<character_id>/{hair_back,face_base,ears_2d,hair_front}.png` + `head_2d_spec.json`，统一登记于 `assets/heads_2d/heads_index.json`。
- **关键不变量**:
  - 统一 `1024×1024` **Straight-Alpha RGBA**（`premultiplied_alpha: false`，WebGL 端严守 `UNPACK_PREMULTIPLY_ALPHA_WEBGL = false`）。
  - 4 层透明部件通过亚像素相位相关对齐母稿（实测配准误差 `<= 0.07px`），无白边光晕，且 `hair_front` 脸部镂空区平均 alpha = `0.0`，`hair_back` 内部最小 alpha = `255`，`face_base` 颈底羽化 `22px`。
  - **字段结构**:
    - `layers`: `{hair_back, face_base, ears_2d, hair_front}`
    - `landmarks`: `right_eye / left_eye ({center, box, iris_size})`, `brow_y`, `nose_center`, `mouth_center`, `mouth_width`, `cheek_right`, `cheek_left`, `chin_y`
    - `anchors`: `neck_join_anchor`, `neck_bottom_y`, `neck_width_norm`, `face_width_norm`
    - `ear_pivots`: `{right, left}`
    - `skin_base_rgb`: `[253, 232, 215]`（与 `u_celCleanMode` 肤色基准同步）

---

## 3. 零重烘 16 帧 2D 骨骼锚点导出（`garments/export_head_anchors.py`）

- 无需重新在 Blender 重烘灯筒：直接从现有 640p `body_base_worn_{uv,aux,depth}.webp` 精确解码 12-bit UV 与 16-bit 深度（耗时 `< 1s` / 灯筒），为 16 帧写出 `head_anchors_2d` 到 `layered_reel.json` 与 `reel.json`：
  - 每帧包含：`neck_join_xy: [nx, ny]`, `head_center_xy: [hx, hy]`, `head_scale`, `roll_rad`, `head_cut_y`, `head_cut_x_half`, `neck_depth_rev_z`, `head_depth_rev_z`。
- **关键坑点记录**: `web/head2d.js` 的 `normalizeHeadAnchors2D` 必须同时兼容数组键（`neck_join_xy` / `head_center_xy`）与标量键（`neck_x` / `neck_y`），且 `headCutY` 需在裁剪处上提 `headScale * 0.025` 以确保 2D 羽化脖颈与 3D 项圈/锁骨零缝隙重叠。
- 目前全部 4 套 640p 灯筒（小安 + 公主 × 半身特写/全身）均已导出 `head_anchors_2d`；小安 2 套已绑定 `head_2d_pack: "/assets/heads_2d/xiaoan/head_2d_spec.json"`，公主仅需生成对应 2D 头部图包即可即插即用。

---

## 4. 手绘赛璐璐衣橱贴图升级规范

- 摒弃纯 PIL 几何填充上衣：使用精绘赛璐璐正面/展开图经自动背景去除 + 44px 暖底色外扩（dilation）注入 `assets/sheets_hd/<char>/top_sheet_hd.png`（小安已升级方领翠绿蕾丝泡泡袖衬衫 + 中央翡翠蝴蝶结 + 珍珠门襟）。
- 保留原有 2048px UV 布局与 `body_base_sheet_hd.png` 纯净肤色规范（零残留烘焙黑瞳 `min RGB >= 234`），确保与 3D 半褪、战损破口及湿润透肉完全无缝。
