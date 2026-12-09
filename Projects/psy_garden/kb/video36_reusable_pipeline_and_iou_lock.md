---
title: 可复用 360° 植物视频雪碧图生产管线与镜像轮廓锁规范
description: 可复用 360° 视频雪碧图管线（2half/4quarter 双模式、mirror_silhouette_iou>=0.78 定律、木本主干周期
  Huber 枢轴锁、动态 cell_anchor_y 防底裁切与多物种展览舱接入规范）
date: '2026-11-22'
---

## 核心突破：`mirror_silhouette_iou >= 0.78` 定律

实证对比 4 种生态植物与多种生成模式发现，`gemini-omni-1.2-flash` 双端点纯插值能否保持 **0% 半透明叠影 + 1.17×–1.54× 无硬切 + 真实 3D 侧视厚度**，由起止关键帧镜像轮廓吻合度 `IoU(ref_000, FLIP(ref_180))` 严格决定：

- **`IoU >= 0.78`（实证必成）**：
  - `plant_0000` 孔雀竹芋：`IoU = 0.929` → `1.27× / 1.38×`，0% 叠影；
  - `plant_0003` 虞美人：`IoU = 0.814` → `1.31× / 1.29×`，`min_width_ratio = 0.552 / 0.589`，0% 叠影；
  - `plant_0005` 羅漢松（严格外轮廓锁定重绘）：`IoU = 0.9751` → `1.54× / 1.17×`，`min_width_ratio = 0.618 / 0.703`，0% 叠影。
- **`IoU < 0.78`（高危）**：若背视图生成时私自增删外廓枝叶、放大或平移重心（如旧 `0005 IoU=0.650`、`0003 IoU=0.534`），`omni` 会在末尾 `0.8s` 出现半透明叠影融合（Ghost Cross-Dissolve）或 `2.81×` 硬切跳变。

### 镜像锚点与严格轮廓锁实现规范（`tools/plant_video36_pipeline.py`）
1. **Nano Banana 2.1 Strict Silhouette Lock**：输入预先水平镜像的 `1024×1024` 方形 `0°` 图，在 Prompt 中显式锁定 `STRICT PIXEL-SILHOUETTE LOCK`（严禁缩放、偏移或扩枝，只在既有像素外轮廓内部反转遮挡关系与叶背/萼片）。
2. **镜像根锚点强制复用**：`_calibrate_and_align_16x9(..., override_anchor_uv=[1.0 - anchor0[0], anchor0[1]], plant_type=...)` 禁止对 `180°` 图独立运行根锚点检测，杜绝偏心垂枝引起两视图缩放偏差；对 `tree`/`shrub`/`bonsai` 的 `0°`/`90°` 原图则通过 `detect_turntable_frame_root` 将木质主干先对准画面中轴。
3. **自动门禁**：Stage 1 计算 `_compute_mirror_iou(ref_000, ref_180)` 写入 `prep_meta.json`，低于 `0.78` 自动告警。

---

## 长耗时代理防断连规范（Interactions Polling & Zero-Retry）
- 本地代理（`HTTPS_PROXY`）对 >60s 的长连接 POST 易触发 `httpcore2.ReadTimeout` / `RemoteProtocolError`。
- 所有耗时生成必须走 **`background=True` + `interactions.get(id, api_version="v1beta")` 短轮询**，并在 `HttpOptions` 显式配置 `retry_options=types.HttpRetryOptions(attempts=1)`（防止 POST 超时后 SDK 默认重试导致双倍计费）。
- 请求发出立即落盘 `<segment>.interaction_id.txt`，断线重跑直接续询同一 `id`。

---

## 扁平叶脉/扇形草图 4-Quarter 自愈模式（`--mode 4quarter`）
- 如 `plant_0177` 曼陀罗等左右平铺且正背差异较大的宽灌木，纯 `2half` 易在 `90°/270°` 压扁为 2D 纸片（`min_width_ratio = 0.028~0.335`）。
- 启用 `--mode 4quarter --mirror-q0-for-270` 走 4 段纯 2 帧 `90°` 小步插值（`0→90→180→270→0`，各段等弧长取 9 帧 = 36 帧）。
- 若 `Q0`/`Q2` 尾部对准外置 `90°/270°` 参考图时出现局部硬切（`ratio >= 2.2` 且位于后 35% 帧），`_maybe_trim_tail_snap` 自动截断硬切尾帧并导出干净串联帧 `ref_090_chained.png` / `ref_270_chained.png` 供下一象限零缝续转（`plant_0177` 实测 `1.26× / 1.51× / 1.23× / 1.69×`）。

---

## 木本主干旋转轴心锁定与 3D 周期轨迹拟合规范（`046`）

1. **严禁对大型阔冠木本旋转帧直接使用单视图 `calibrate_root_anchor`**：
   - 通用单图校准器 `tools/root_anchor_calibrator.py` 为兜底低垂花叶，允许 `r >= g - 12` 及绿茎像素并取最底部聚类；遇到羅漢松等宽冠盆景大树前垂绿枝低于木质根盘时，锚点会被吸附到随角公转的低垂绿叶垫上（`plant_0005` 实测 `rx` 横跳 `245.1 px`、单帧最大跳变 `169.9 px`）。
   - `tools/root_anchor_calibrator.py` 保持冻结不动以保障 383 种静态图鉴回归兼容；视频转盘专用根锚定集中在 `tools/build_video_turntable_atlas.py::detect_turntable_frame_root(rgba, plant_type)`：对 `tree` / `shrub` / `bonsai` 仅提取严格褐色木质树皮掩码（`r >= g + 5`、`r - g <= 55`、`r >= b + 10`、`r <= 185`、`g <= 165`），统计下半部 `55%–85%` 高斯平滑垂直投影峰值定主干轴 `rx`，并在主干腐蚀走廊内以 `72%–100%` `97.5` 分位定接地根座 `ry`。
2. **一阶闭合周期 Huber-IRLS 刚体枢轴拟合（`_fit_periodic_huber`）+ 恒定株高**：
   - 以闭合 `[1, cos(θ), sin(θ)]` 傅里叶一阶轨迹 + 置信度加权 Huber IRLS 对 36 帧 `(rx, ry)` 全局拟合，并取 `const_raw_crown_h = median(fit_ry - top_y)` 固定全周比例尺，消除单帧误检跃迁与微弱呼吸缩放。
   - `plant_0005` 实测：`woody_shaft` 命中 `36/36` 帧，拟合误差 `rx_med_err_px = 3.06 px`、`ry_med_err_px = 5.01 px`，图集 `crown_h` 从 `135.15` 恢复至 `164.3`。
3. **动态 `cell_anchor_y` 与四边保护缩进**：
   - 若垂枝低于接地树根，动态上移 `cell_anchor_y`（`plant_0005` 实测从 `212.0` 抬升至 `198.0`），并在缩放决策中联算 `bottom_allow`，保证下垂前枝完整保留于 `220×220` 格内、底行零截断像素。
   - 修改 `godot/Garden.gd` 与 `src/light_demo.html` 后同步递增 `LAB_ASSET_VER` / `v=`（当前 `"046"`）并在 PVE 重新执行 `--export-pack Web` 刷新 `src/godot_web/index.pck`。

---

## 偏心树干图集防裁切与色彩键控规则（`tools/build_video_turntable_atlas.py`）
1. **全域统一 `effective_crown_h`**：按 36 帧最大左/右距根偏移（`left_allow / right_allow`）、顶边距及底垂边距，计算全图集唯一收缩因子 `effective_crown_h` 并写入 `metadata.json`；Godot `Plant.gd` 按 `target_h_px / crown_h` 自动还原庭院真实株高，确保 `0003`（`165.54`）与 `0005`（`164.3`）全 36 帧零边缘裁切且等高不抖动。
2. **混合原图自动识别**：Stage 1 自动兼容 `#000000` 纯黑底（含闭合暗腔种子传播清除）与 `#FFFFFF` 纯白底，并依不透明亮白像素比例自动切换 `strict_pockets`（保护白花如曼陀罗 `bright_white_fg_ratio=0.1013`）与 `pockets`（清除树冠镂空）。

---

## 复用 CLI 用法
```bash
# 默认 2half 模式（推荐，快速且零叠影）
uv run --offline --with "google-genai>=2.30.1" --with pillow --with numpy --with scipy --with "imageio[ffmpeg]" \
  python tools/plant_video36_pipeline.py --plant-id plant_0005 --stages all

# 分阶段运行 + 人工目检卡点
uv run --offline ... python tools/plant_video36_pipeline.py --plant-id <id> --stages prep --mode 2half
uv run --offline ... python tools/plant_video36_pipeline.py --plant-id <id> --stages video --mode 2half --timeout 300
uv run --offline ... python tools/plant_video36_pipeline.py --plant-id <id> --stages atlas --mode 2half

# 宽平扇形株型 4quarter 串联模式
uv run --offline ... python tools/plant_video36_pipeline.py --plant-id <id> --stages all --mode 4quarter --mirror-q0-for-270
```
- 产出自动索引至 `src/assets/turntable_lab/video36_index.json`，Godot `?lab=video_gallery` 与 HUD `BtnVideoGallery` 自动挂载展示。
