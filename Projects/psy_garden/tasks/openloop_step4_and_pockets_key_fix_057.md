---
id: openloop_step4_and_pockets_key_fix_057
title: 控制变量验证第①步：4步开环超短弧闭环与无白花pockets抠图消除边缘白块
status: completed
priority: high
tags:
- video36
- openloop
- plant_0134
- pockets
session: 5d790e93-04e6-43ef-b03b-bd7f64dac343
---

# 控制变量验证第①步：4步开环超短弧闭环与无白花pockets抠图消除边缘白块

## 任务目标与背景
控制变量验证第①步（不换底图、复用已生成的 seg1~seg3）：修复 _detect_auto_key_mode 枝间纯白洞误判，增强 pockets 外部半透明淡出白影吸收，并将 openloop 步数上限放宽至 step_idx <= 4 且 cum_total >= 225px 再进入超短弧闭环，实证消除 F28~F30 边缘白块。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量验证（单测 + 第 ① 步控制变量实测）
- **单元测试**：`uv run --offline --with pillow --with numpy --with scipy --with 'imageio[ffmpeg]' python -m unittest Tests/test_video36_batch_prep_and_flow_049.py -v`（提权执行以通过 `127.0.0.1` 测试）→ `Ran 9 tests in 16.989s · OK`（含新增 `test_auto_key_mode_branch_holes_vs_white_petals`）。
- **跨物种自动抠图复核**：
  - `plant_0134` 银杏：`pockets`（`ratio = 0.0036`，修复前误判为 `0.0163 strict_pockets`）
  - `plant_0013` 王族海棠：`pockets`（`ratio = 0.0029`）
  - `plant_0054` 铁筷子：`strict_pockets`（`ratio = 0.0152`，白花保护完整保留）
- **控制变量实跑（严格复用 `ref_000.png` 与 `openloop_raw / seg2 / seg3`，仅补推 `seg4` + 超短弧闭环）**：
  - `seg4`（from `openloop_piv3.png`）无模糊推至 `cum = 244.4 px`（`blur_frames = 0`, `speed_cv = 0.132`, `cut_spike_ratio = 1.22`），使 `openloop_close.mp4` 模糊帧数由 `9` 降至 `4`（`score: 74.5 -> 86.5`, `cut_spike_ratio = 1.24`, `reversal_windows = 0`）。
  - 36 帧图集（`src/assets/turntable_lab/plant_0134_video36/atlas_36.webp`，`582,942 bytes`，`key_mode = pockets`，`stitch_mode = 5_segments`，`[6, 7, 5, 6, 12]`）：
    - 边缘白块消除：`F28` 由 `277 px` → **`0 px`**，`F30` 由 `208 px` → **`0 px`**，全周峰值仅 `F31 = 9 px`（左下树桠间隙微弱灰雾）；
    - 全周连续性：`max_step_L1 = 23.00`，`min_step_IoU = 0.847`，`width = [154..161] px`，`R-G = [+28.1..+31.1]`，`speed_cv = 0.206`，`reversal_windows = 0`，`stall_windows = 0`。

### 2. 交付追踪
- 修改文件：`tools/build_video_turntable_atlas.py`、`tools/plant_video36_pipeline.py`、`Tests/test_video36_batch_prep_and_flow_049.py`（零改动 `candidate_plant_0134_银杏_v31_3d.png`、`batch_regen_v31_3d.py`、`SKILL.md`、`src/styles.css`、`tools/root_anchor_calibrator.py`）。
- 产物与预览（草稿态 `published: false`）：`atlas_36.webp`、脑图产物 `plant_0134_v31_step1_4seg_contact_sheet.jpg` / `plant_0134_v31_step1_4seg_magenta.jpg`。
