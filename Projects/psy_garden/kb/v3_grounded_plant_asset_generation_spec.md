---
title: Psy Garden V3 纯白底落地整株植物生图与切片管线规范
description: 定义第 3 代 1024x1024 纯白底 (#FFFFFF) 真彩落地整株植物插画生成标准、反折枝/反同义词误绘 Prompt 约束、边缘去白边色相三层切分及茎基优先
  root_anchor 校准机制。
date: '2026-11-18'
---

# Psy Garden V3 纯白底落地整株植物生图与切片管线规范

## 1. 资产管线三代演进脉络
- **V1（已废弃，存档于 `tools/candidates/v1_rgb_archive/`）**：纯黑底 `#000000` + 强迫纯 `R/G/B` 假色块分割，交前端 grayscale + CSS tint 染色。存在假色失真，且 [docs/asset_pipeline.md](../../../docs/asset_pipeline.md) 早期记录的 ComfyUI + RMBG 设想未在生产工具链沿用。
- **V2（已废弃，存档于 `tools/candidates/v2_natural_dark_archive/`）**：纯黑底 `#000000` + 自然色彩，暗部叶片贴黑底难以无损抠边。
- **V3（现行标准，存档于 `tools/candidates/processed/`）**：`1024×1024` **纯实心白底（`#FFFFFF`）+ 自然真彩植物学手绘**。配合 [tools/build_plant_asset.py](../../../tools/build_plant_asset.py) 自动检测四角白底、边缘去白边（de-matting）、缩放限高 `250px` 并按像素主导色相自动拆分为 `layer_red.png` / `layer_green.png` / `layer_blue.png` 三张真彩半透明图层。

## 2. 历史“悬空折枝 / 错绘”三大根因
全库 383 株视觉审计检出 66 株 A 类折枝/错绘（17.2%）及 49 株 B 类锚点拉偏（12.8%），根因如下：
1. **缺少“整株落地”约束**：仅提供物种名会诱发模型生成《植物志》单枝斜切标本或无盆悬垂吊帘（如 `plant_0048` 莲叶桐），木质茎端悬空而仅靠下垂叶尖触底。
2. **多义词未附拉丁学名与英文描述**：例如中文“曼陀罗”（*Datura stramonium*）被模型误解为宗教圆形 Mandala 图腾（`plant_0177`）。
3. **未强制纯白无杂底抠边检查**：如 `plant_0119`（黄芩）因四角微灰/纹理在蓝层残留 `250×250` 灰底方块。

## 3. V3 生图强制规范（Botanist Prompt 铁律）
1. **画幅与纯净白底**：`1:1`（`1024×1024`），四角及背景必须为 **纯实心白色（`#FFFFFF`，R/G/B > 235）**。严禁任何地面投影、渐变阴影、纸张底纹、花盆、泥土块、边框或分离的解剖果实/种子小图。
2. **多语言精确消歧**：Prompt **必须以英文书写，同时包含完整拉丁学名（*Scientific name*）与明确植物形态特征**，防止重名或多义词误绘。
3. **整株接地形态硬约束**：
   - **乔木 / 灌木 / 常见草本**：必须是**站立于画面底端中央的完整独立整株**（*full freestanding grounded whole plant with intact basal trunk/root crown resting flat at bottom center*），从底端中央主干/茎基自然向上分枝展叶。**严禁画成斜切折枝、插条特写或悬空枝条**。
   - **藤本 / 附生 / 悬垂类物种**：在 2.5D 花园地面中禁止绘成“从顶部无形花盆向下垂挂的帘幕”，亦禁止纯粹平拍俯视地毯；须表现为**自带完整基部主茎/根冠、从底端中央向上拱起或蓬松直立生长的自支撑株丛**（*freestanding self-supporting mounded clump / rooted vine emerging upward from an intact basal stem crown at bottom center*）。
4. **色彩与分层适配**：半写实水彩/精绘植物学艺术风格（*semi-realistic botanical watercolor & fine-line illustration*），色彩鲜明自然，避免纯灰阶素描或黑底霓虹。

## 4. 茎基优先 `root_anchor` 校准与多变体规范
- 针对叶梢/花序低于中央茎基的真整株（B 类），由 `tools/root_anchor_calibrator.py` 计算并写入 `metadata.json` 与 `manifest.json`：
  - `root_anchor`: `[ax, ay]`（相对整张图层宽高的 `[0..1]` 归一化茎基接地原点，优先锁定 `layer_red` 木质茎基与中央稠密株冠底缘，而非单根下垂叶尖）；
  - `root_width` / `ground_ellipse`: 基于实际茎干宽度而非外围垂叶宽度计算。
- 重生成替代坏图时，保留旧折枝变体文件并在其 `metadata.json` 标记 `"enabled": false`，新整株切片放入顺延数字变体目录（如 `02` 或 `03`），继承 `display_name` 与 `ai_analysis` 并置 `"enabled": true`。
