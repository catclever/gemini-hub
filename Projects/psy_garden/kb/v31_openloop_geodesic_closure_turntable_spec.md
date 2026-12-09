---
title: V3.1 openloop 开环推进、物理色彩反混合与闭环相位对齐规范
description: 更新 V3.1 openloop 规范：新增闭环段 min-IoU 自动相位归位（将反向合成的前置帧移至原始 F00 之前，使双向交界严格对齐
  35->0 循环边界）。
date: '2026-11-27'
---

# `--mode openloop` 开环真三维推进 + 测地线同源闭环转盘规范

## 核心架构 (`tools/plant_video36_pipeline.py` & `tools/build_video_turntable_atlas.py`)
1. **无白花误判防线 (`_detect_auto_key_mode`)**：
   - 先合成纯白底并运行 `key_white_background_rgba(..., key_mode='strict_pockets')` 剔除被深色枝叶包围的纯白背景洞，再统计前景 `bright_white_fg_ratio`。
2. **基于 `#FFFFFF` 物理欧氏距离与色彩反混合的白底抠图 (`key_white_background_rgba`)**：
   - 在 `key_mode == 'pockets'` 下，以 `#FFFFFF` 各向同性欧氏距离 `d_white = ||255 - RGB||_2` 驱动外围区与分支孔洞传播；对 `d_white ∈ (54, 135]` 的淡染半透边缘按物理混合比例解算连续 `alpha`，再用受通道非负约束的 $F = (C - (1 - \alpha) \cdot 255) / \alpha$ 剥离白底。
3. **基于冠宽的 `~290°` 抗外扩开环推进 + 双向宽锁 (`_run_openloop_video_stage` & `_clean_video_frame_for_upload`)**：
   - 由 `front_w_ref` 动态估算 `est_circum_px = max(220.0, 0.675 * front_w_ref)`，推进至 `0.77x ~ 0.81x est_circum_px`（最多 5 段），配合 `_find_early_splay()`、贴合 `front_w_ref` 的 pivot 评分及 CIE $L^*a^*b^*$ 色锁。
4. **通用闭环混合采样与无魔法数循环接缝边界对齐 (`_sample_segment_indices` & `build_video_atlas`)**：
   - 末段闭环（`is_closure=True`）使用 `hybrid_closure_flow_l1` 与 `close_floor = 9` 帧底限，无跳帧 `avoid_mask`。
   - **双向闭环前置帧归位（Phase-Wrap Alignment）**：因为 `first_frame + last_frame` 闭环视频后半段是由终点 `ref_000` 反向合成的前置帧（如 `-40°..-10°`），其真实的双向拓扑交界位于闭环段内部而非末尾第 35 帧。切图在完成相对于原始 `0°` 参考帧的调色/宽锁渲染后，直接在闭环段单格掩膜上取 `min IoU(i, i+1)` 定位真实交界，并将交界后的反向前置帧循环平移至原始 `F00` 之前（`phase_shift_frames` / `front_0deg_frame`），使 `0..35` 全段无中途归零跳变、唯一接缝严格对齐 `35 -> 0` 循环边界。
5. **Gemini Omni 失败诊断与配额熔断 (`_generate_single_half_video`)**：
   - 提取 `interaction.errors` / `error` / `status_message`；遇 `RESOURCE_EXHAUSTED` 仅退避 20s 单次重试，第 2 次抛出 `GEMINI_RESOURCE_EXHAUSTED` 穿透所有上层重试循环。

## `plant_0134` 银杏终验数据（2026-11-27）
- `stitch_mode = "6_segments"`，自动定位 `phase_shift_frames = 4`（原最后 4 帧 `263, 267, 273, 279` 前置至原 `0` 帧之前，`front_0deg_frame = 4`）。
- 内部 `00->01 .. 34->35` `IoU min = 0.865 (median = 0.916)`，接缝精准落在 `35->00`（`IoU = 0.863`，`loop_seam_diff = 12.035`），全周 `max_white_blob = 0 px`。
- 单元测试 `Tests/test_video36_batch_prep_and_flow_049.py`：`Ran 11 tests in 20.694s · OK`。
