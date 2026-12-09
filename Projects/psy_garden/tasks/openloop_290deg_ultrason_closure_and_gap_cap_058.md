---
id: openloop_290deg_ultrason_closure_and_gap_cap_058
title: 打磨 openloop 终局收口：自适应 ~290° 开环推进与单步跨帧上限消除末尾微跳
status: completed
priority: high
tags:
- video36
- openloop
- plant_0134
- gap_cap
session: 5d790e93-04e6-43ef-b03b-bd7f64dac343
---

# 打磨 openloop 终局收口：自适应 ~290° 开环推进与单步跨帧上限消除末尾微跳

## 任务目标与背景
打磨 openloop 终局收口：按树冠宽度自适应估算 360° 光流周长（推进至 ~290° 再进 <65° 超短顺时针闭环）、收紧闭环模糊帧门禁至 blur_frames <= 2（最多择优重试 2 次），并在抽帧层增加有效旋转区间单步跨帧上限 _cap_interior_index_gaps 消除 F31->F32 末尾微跳。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 当前进展与验证记录（2026-11-27 15:35 · 保持 active）

### 1. 已完成并验证的代码实现
- `tools/build_video_turntable_atlas.py`：
  - 新增 `_cap_interior_index_gaps()` 平滑局部内部多帧跨度跳跃（不拉扯首尾静帧区）。
  - `_sample_segment_indices(..., is_closure=...)` 在最终闭环段启用 `hybrid_closure_flow_l1`（`0.55 * w_flow_norm + 0.45 * w_diff_norm`），在末尾分枝收敛段平滑续采。
  - `sx_factors` 升级为 `[0.88, 1.12]` 双向冠宽锁定。
- `tools/plant_video36_pipeline.py`：
  - `_clean_video_frame_for_upload()` 升级为 `[0.90, 1.14]` 双向宽锁。
  - `_run_openloop_video_stage()` 增加基于 `front_w_ref` 的 `~290°` 推进目标（`est_circum_px = max(220.0, 0.675 * front_w_ref)`）、早期外扩截断 `_find_early_splay`（`> 1.045 * front_w_ref`）、贴合 `front_w_ref` 的 pivot 评分（`- 25.0 * abs(w/front_w_ref - 1.0)`）、`ABORT-TO-CLOSURE` 回退与 `close_floor = 9`。
  - `_generate_single_half_video()` 增加 `interaction.errors` / `error` / `status_message` 诊断输出及 `GEMINI_RESOURCE_EXHAUSTED` 快速熔断（第 1 次失败等 20s 重试，第 2 次直接抛出并穿透所有上层重试，避免配额级联空转）。
- 单元测试（`Tests/test_video36_batch_prep_and_flow_049.py`，代码定稿后单次运行）：
  - `uv run --offline --with pillow --with numpy --with scipy --with 'imageio[ffmpeg]' python -m unittest Tests/test_video36_batch_prep_and_flow_049.py -v` -> **`Ran 10 tests in 18.436s · OK`**。

### 2. 外部阻塞（`gemini-omni-1.2-flash` 配额耗尽）
- 跑 `plant_0134` Stage 2B-4（从 `openloop_piv4.png`, `cum=255.2px` 继续生成 `seg5` + `openloop_close.mp4`）时，快速熔断捕获上游 `status=failed` 错误：
  `RuntimeError: GEMINI_RESOURCE_EXHAUSTED: Interaction v1_ChdseklKYTZiNUs1VGtnOFVQMGR6aXdRURIXc3pJSmE2YjVLNVRrZzhVUDBkeml3UVE ended with status=failed, detail=[Error(code='RESOURCE_EXHAUSTED', message='There was a problem processing your request. You will only be charged for tokens successfully generated.')]`
- 已确认 `src/assets/turntable_lab/plant_0134_video36/` 下现有草稿产物（`atlas_36.webp` 587K、`metadata.json` `published: false`、`video_36_contact_sheet.jpg` 545K）及 `openloop_raw.mp4`..`openloop_seg4.mp4`、`openloop_piv4.png` 均完整保留。

### 3. 下一步恢复命令
配额恢复或切换 `GEMINI_API_KEY` 后直接续跑：
`uv run --offline --with pillow --with numpy --with scipy --with 'imageio[ffmpeg]' --with google-genai python tools/plant_video36_pipeline.py --plant-id plant_0134 --mode openloop --stages video,atlas --draft`

## 验证结论（Dual-Track · 2026-11-27 16:54 闭环通过）

### Track 1 · 质量与功能验收
- **全量单元测试（定稿后单次运行）**：
  `uv run --offline --with pillow --with numpy --with scipy --with 'imageio[ffmpeg]' python -m unittest Tests/test_video36_batch_prep_and_flow_049.py -v` -> **`Ran 11 tests in 20.399s · OK`**（含新增回归用例 `test_closure_sampling_skips_interior_cross_dissolve_blur_trough`）。
- **`plant_0134` 银杏 `--mode openloop --draft` 实产指标**：
  - 结构：`stitch_mode = "6_segments"`（5 段开环推进至 `cum = 300.1 px` + `short_arc_5step` `openloop_close.mp4` 11 帧采样，`closure_sampled_c = [0, 8, 15, 20, 25, 30, 36, 47, 53, 58, 63]` 完全跨过 `C#37..C#46` 溶解模糊谷）。
  - 冠宽锁定：`width_range = [146..148] px`（36 帧全程最大波动仅 **2 px**）。
  - 边缘白块 / 半透重影：`max_white_blob = 0 px`（全周总计 0 px），`max_pale_a30 = 4`（较修补前 `F31 C#39` 的 `1546` 归零消除）。
  - 运动一致性：`dx_curve = [-45.64, -41.98, -46.5, -42.22, -34.64, -35.24, -28.68, -32.0, -30.76, -18.59, -13.76, -19.95]`，`reversal_windows = 0`、`stall_windows = 0`、`cut_spike_ratio = 1.27`、`IoU min = 0.842 (median 0.922)`、`baseIoU min = 0.798`、`loop_seam_diff = 12.203`。
  - 视觉抽检：已通过 `read_file` 人工目视确认 `plant_0134_v31_5seg_polished_contact_sheet.jpg` 与品红透视检测图 `plant_0134_v31_5seg_polished_magenta.jpg`，全周 36 帧树枝墨线锐利、绿色特征叶平滑随转盘环绕一周，无末尾白边/糊帧跳变。

### Track 2 · 交付与构建轨迹
- 代码修改：`tools/build_video_turntable_atlas.py`、`tools/plant_video36_pipeline.py`、`Tests/test_video36_batch_prep_and_flow_049.py`。
- 生成草稿产物（`published: false`，保留至用户 Botanist Studio 实旋验收后再决定发布）：
  - `src/assets/turntable_lab/plant_0134_video36/atlas_36.webp`（540,914 bytes）
  - `src/assets/turntable_lab/plant_0134_video36/metadata.json`
  - `src/assets/turntable_lab/plant_0134_video36/video_36_contact_sheet.jpg`
  - 验证拼图：`/Users/kael/.gemini/antigravity/brain/5d790e93-04e6-43ef-b03b-bd7f64dac343/plant_0134_v31_5seg_polished_contact_sheet.jpg`、`plant_0134_v31_5seg_polished_magenta.jpg`。
