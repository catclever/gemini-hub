---
title: Psy Garden 通用多材质 Surface Map 与双层着色架构规范 (V2.1)
description: 定义 Psy Garden 通用多材质 Surface Map（440px Albedo + 半分辨率 220px 无损 RGBA8 Surface
  Map：R=256 Material_ID, G=256 Color_Slot, B=锁墨护线水彩透光, A=灵魂微光）、256x2 Material LUT、Oklab
  双层着色器及插件化 36F 离线材质提取管线规范。
date: '2026-12-06'
---

# Psy Garden 通用多材质 Surface Map 与双层着色架构规范 (V2.1)

- **生效日期**: 2026-12-06
- **适用范围**: `tools/surface_material_pipeline.py`, `tools/plant_video36_pipeline.py`, `godot/plant_foliage.gdshader`, `godot/Plant.gd`, `godot/Garden.gd`, `src/assets/turntable_lab/`
- **架构目标**: 彻底取代 V1/V3 遗留的 RGB 像素色相硬切三图层方案（解决银杏黄叶/红花与木质枝干混入红通道及 36F 转盘无法分部位着色的问题），构建一套从植物无缝延展至人物、复杂着装、首饰与庭院器物的通用 2D/2.5D 表面材质与双层着色体系。

---

## 1. 静态资产双贴图载体与显存契约

每个支持材质着色的 36F 转盘实体（或单帧静态实体）由两张同源贴图配对组成：

| 贴图角色 | 36F 转盘标准文件名 | 单帧标准文件名 | 尺寸规格 | 存储格式 | GPU 采样滤波 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **真彩基底图 (Albedo)** | `atlas_36.webp` | `albedo.png` | `6×6` 格，默认 `440×440/格`（`2640×2640`） | RGBA WebP（`quality=90`, 有损） | `filter_linear`（保留水彩抗锯齿外轮廓与高频描边） |
| **伴生表面编码图 (Surface Map)** | `atlas_36_surf.webp` | `surface.png` | **半分辨率** `220×220/格`（`1320×1320`） | **无损 RGBA8 WebP (`lossless=True`)** 或 PNG | **`filter_nearest`**（Shader 内 4-tap 查表后亚像素混合） |

### 强制工程约束
1. **严禁对 Surface Map 使用有损压缩**：`R`、`G` 通道存储离散整数 ID，有损 WebP/YUV 色度子采样会破坏 ID 边界导致材质错号。无损 WebP 对大片平坦整数区块压缩率极高，单张 `1320×1320` 仅约 `15–40 KB` 且 **0 比特误差**。
2. **半分辨率省显存策略（440px 高清护航）**：`2640×2640` RGBA8 解压占约 `27.9 MB` 显存；伴生材质图减半为 `1320×1320` 仅占 `~7.0 MB`（省 75% 显存），避免多物种同屏触发移动端 WebGL2 / iOS Safari OOM。
3. **单格内 `2px` 形态学外扩（Per-Cell Dilation）**：生成 `atlas_36_surf.webp` 时，必须对每一格内的前景材质像素向外膨胀 `2px`（**严格钳制在各自格子内部，严禁越界污染相邻帧**），保证 `440px` Albedo 半透明边缘采样材质图时绝不踩空到 `ID=0`。
4. **100% 向后兼容**：未配备 `surface_atlas_file` 的旧 383 种静态三层植物与旧 36F 植物，`has_surface_map = false` 自动走原有渲染分支，**禁止修改** `tools/root_anchor_calibrator.py`、`src/styles.css`、`src/assets/plants/manifest.json`。

### `metadata.json` 与 `video36_index.json` 字段契约
- `metadata.json` 新增可选字段：
  - `"surface_atlas_file": "atlas_36_surf.webp"`
  - `"surface_cell_w": 220`, `"surface_cell_h": 220`
  - `"surface_version": 1`
  - `"surface_backend": "gemini_flow" | "sam2_video"`
  - `"surface_slots_present": [0, 1, 2, ...]`
  - `"surface_materials_present": [1, 3, 4, ...]`
- `tools/plant_video36_pipeline.py::rebuild_video36_index()` 在扫描各物种目录时，若存在 `surface_atlas_file` 且对应文件存在，则将其与 `surface_cell_w`/`surface_cell_h` 透传写入 `video36_index.json`。

---

## 2. 四字节 Surface Map 通用编码字典 (`RGBA8`)

### `R` 通道：`Material_ID`（物理材质原型 ID，`uint8 0..255`，驱动实时光影质感与染色保护）
- **`0`**: `EMPTY`（背景）
- **植物系 (`1..15`)**：
  - `1`: `WOOD_BARK` — 木质树干/老枝（哑光、不透光、`sss=0.0`, `spec=0.04`, `tint_resist=0.90`, `glow_mult=0.0`）
  - `2`: `TENDER_STEM` — 草本嫩茎/叶柄（`sss=0.28`, `spec=0.10`, `tint_resist=0.55`, `glow_mult=0.10`）
  - `3`: `FOLIAGE_LEAF` — 叶片/针叶/秋叶（不论绿/黄/红/紫叶！`sss=0.72`, `spec=0.14`, `tint_resist=0.10`, `glow_mult=0.25`）
  - `4`: `PETAL_VELVET` — 花瓣/柔嫩花冠（`sss=0.85`, `spec=0.10`, `tint_resist=0.0`, `glow_mult=1.00`）
  - `5`: `FRUIT_WAX` — 蜡质果实/多肉厚叶表皮/金刺（`sss=0.45`, `spec=0.55`, `tint_resist=0.10`, `glow_mult=0.65`）
  - `6`: `SPORE_BIOLUM` — 荧光孢子/菌盖/发光花蕊（`sss=0.60`, `spec=0.20`, `tint_resist=0.0`, `glow_mult=1.40`）
- **人物身体系（预留 `16..47`）**：
  - `16`: `HUMAN_SKIN` (`sss=0.55`, `spec=0.12`, `tint_resist=0.95`, `glow_mult=0.0`)
  - `17`: `HAIR_STRAND` (`sss=0.20`, `spec=0.48`, `tint_resist=0.05`, `glow_mult=0.15`)
  - `18`: `EYE_IRIS` (`sss=0.30`, `spec=0.85`, `tint_resist=0.0`, `glow_mult=0.80`)
  - `19`: `EYE_SCLERA` (`sss=0.10`, `spec=0.35`, `tint_resist=1.0`, `glow_mult=0.0`)
- **着装与配饰系（预留 `48..95`）**：
  - `48`: `FABRIC_COTTON`（棉麻哑光布，`sss=0.15`, `spec=0.05`, `tint_resist=0.05`, `glow_mult=0.10`）
  - `49`: `FABRIC_SILK`（丝绸缎面，`sss=0.35`, `spec=0.52`, `tint_resist=0.0`, `glow_mult=0.25`）
  - `50`: `FABRIC_SHEER`（半透薄纱/披帛，`sss=0.92`, `spec=0.25`, `tint_resist=0.0`, `glow_mult=0.45`）
  - `51`: `LEATHER`（皮革靴带，`sss=0.05`, `spec=0.32`, `tint_resist=0.20`, `glow_mult=0.0`）
  - `52`: `METAL_GOLD_SILVER`（金银发簪/甲片/饰扣，`sss=0.0`, `spec=0.95`, `metallic=1.0`, `tint_resist=0.15`, `glow_mult=0.60`）
  - `53`: `JADE_GEM`（温润玉佩/宝石，`sss=0.78`, `spec=0.82`, `tint_resist=0.0`, `glow_mult=1.25`）
- **庭院器物系（预留 `96..127`）**：`96=STONE`, `97=MOSS`, `98=PAPER_LANTERN`, `99=CERAMIC`。

### `G` 通道：`Color_Slot`（语义换色槽位 ID，`uint8 0..255`，与物理材质解耦）
- `0`: `SLOT_LOCKED` — 锁定原生底色（木质枝干、眼白、结构骨相），绝不参与情绪/换装主染色。
- `1`: `SLOT_PRIMARY_FOLIAGE`（植物叶冠槽 / 人物肤色槽）
- `2`: `SLOT_PRIMARY_BLOSSOM`（植物主花瓣槽 / 人物发色槽）
- `3`: `SLOT_SECONDARY_ACCENT`（植物花蕊/果实/红爪尖/金刺槽 / 人物眼瞳槽）
- `4..7`: 预留人物服饰槽（`4=OUTFIT_MAIN`, `5=OUTFIT_SUB`, `6=OUTFIT_TRIM`, `7=ACCESSORY_METAL_GEM`）

### `B` 通道：`Translucency_&_Ink_Protect`（`0.0..1.0`，纯标量光学权重）
- **锁墨护线**：对原图暗色手绘黑线描边区域强制压低至 `0.0..0.12`，在 Shader 中保护墨线暗度不被染色或提灯冲灰发白。
- **宣纸水彩透光**：在叶片、花瓣、薄纱内部淡染区赋高值（`0.55..1.0`），驱动提灯/夕阳照射时的柔光透射与质感高光调制。
- **反模式红线**：严格保持标量光学权重，**严禁**将 `B` 通道做成墓地已废弃的 2D 充气 SDF 枕状假 3D 法线。

### `A` 通道：`Soul_Glow`（`0.0..1.0`，灵魂共鸣微光遮罩）
- 标记花冠中心、花蕊、熊童子红爪尖、玉佩、服饰暗纹等高光焦点；平时静默，在夜晚、心流状态或长按唤醒金句时按 `soul_glow_intensity` 呼吸点亮。

---

## 3. 全局 `Material LUT` 与 Godot 双层着色器契约 (`godot/plant_foliage.gdshader`)

1. **`256 × 2` RGBA8 `Material LUT` 贴图**（由 GDScript 启动时从字典动态构建并缓存，单实例零重复分配）：
   - `y = 0`: `(sss, spec, tint_resist, glow_mult * 0.5)`
   - `y = 1`: `(metallic, roughness, ink_protect, 0.0)`
2. **4-Tap 查表后亚像素混合**：
   - 在 `fragment()` 中以当前帧格子 UV 边界（`uv_x_range`, `uv_y_range`）钳制采样 `surface_tex`（`filter_nearest`）的 4 个邻近纹素；
   - **先对每个纹素分别查 `Material LUT` 和对应 `Color_Slot` 染色配置，再用双线性亚像素权重混合查表后的物理参数与目标色**，杜绝整数 ID 直接插值产生错号环带。
3. **着色逻辑一（Oklab 保明度槽位染色）**：
   - 摒弃 `RGB` 正片叠底，在 Oklab 感知均匀空间保留原画明暗笔触与墨线骨相（`L` 通道 + `ink_protect`），按每槽位 `slot_colors[8]`、`slot_strengths[8]` 与 `slot_modes[8]`（`0=心境微偏色`, `1=彻底换色`）平滑迁移色度与色相。
4. **着色逻辑二（庭院实时光影材质质感）**：
   - 在 `light()` 与 `fragment()` 中融合 `MouseLantern` / 燃香 / 太阳方向光：
     - 高 `sss` 材质（叶片/花瓣/薄纱）按 `sss * B` 呈现水彩逆光透亮且墨线保持深邃；
     - `WOOD_BARK` / `FABRIC_COTTON` 保持低高光沉稳哑光；
     - 高 `spec` 材质（`FRUIT_WAX` / `METAL` / `JADE`）在光源靠近时产生局部光泽闪烁；
     - `Soul_Glow` 按 `A * glow_mult * soul_glow_intensity * soul_glow_color` 叠加呼吸微光。

---

## 4. 离线 36F 材质提取管线规范 (`tools/surface_material_pipeline.py`)

采用**插件化后端架构**，统一消费 `src/assets/turntable_lab/<plant_id>_video36/atlas_36.webp` + `metadata.json`：
1. **默认后端 `gemini_flow`（本机零 GPU 极速闭环）**：
   - 提取 `front_0deg_frame` 的 `0°` 正视帧，结合物种 `ai_analysis` / 描述调用 Gemini 图像编辑（严格像素轮廓锁）生成 `0°` 语义分区图，提取 `(Material_ID, Color_Slot)` 并拟合该株专属 `[L, a, b, y_norm, stroke_width]` 外观模型；
   - 沿 36 帧旋转序列用前景光流传播 + 外观先验 + 原图灰度引导滤波对齐水彩细枝，自动检测暗墨线生成 `B` 通道、提取花冠/果尖生成 `A` 通道；
   - 输出半分辨率无损 `atlas_36_surf.webp`（含单格 `2px` 膨胀）与四联人工审查图 `surface_preview_sheet.jpg`。
2. **预留后端 `sam2_video`（复杂人物着装扩展接口）**：
   - 预留 `SAM 2.1 Video Predictor` 跨帧记忆追踪接口，面向未来同色上下装人物与多配饰旋转序列，输出格式与 `gemini_flow` 100% 一致。
