---
title: V3.1 胖四视图 4quarter 与光流匀速抽帧管线规范
description: V3.1 胖四视图 4quarter 转盘生产标准：侧冠宽度门禁 (>=0.68)、逐段 dx_curve 光流防反转+防叠化单段重抽、前景水平旋转光流等角弧长抽帧与局部清晰度避糊吸附。
date: '2026-11-26'
---

# V3.1 胖四视图 (`4quarter`) + 前景光流等角弧长重采样 + 清晰度防叠化架构

## 核心管线 (`tools/plant_video36_pipeline.py` & `tools/build_video_turntable_atlas.py`)

1. **Stage 1 (`prep --mode 4quarter`) — 胖四视图与秋叶抗干扰树干锚点**
   - 基于 V3.1 `15°` 微俯视立体球冠 `0°` 底图，生成 `180°`（水平镜像轮廓锁死，`IoU >= 0.99`）、`90°` 右侧胖树冠（门禁 `right_width_ratio >= 0.68`，过窄自动重抽择优）与 `270°` 左侧胖树冠（镜像 `90°` 轮廓锁死）。
   - `detect_turntable_frame_root()` 对 `warm_bark` 增加 `chroma <= 72` 与 `r <= 160, g <= 135` 约束，并以树干接地段 `y84..bot_y` (`weight=2.5`) 主导横向峰值，彻底消除金黄/赭石色秋叶对树干中心 `rx` 的偏移干扰。
   - 自动导出包含 `000_front.png`、`090_right.png`、`180_rear.png`、`270_left.png`、`check_4views.jpg` 与 `Q0~Q3` 提示词的 `flow_export/` 目录。

2. **Stage 2 (`video --mode 4quarter`) — 单段光流防反转与清晰度防叠化门禁**
   - 将 `360°` 拆解为 4 段 `90°` (`Q0: 0°→90°`, `Q1: 90°→180°`, `Q2: 180°→270°`, `Q3: 270°→360°`)，每段仅传首尾 2 张关键帧，消除 `first_frame == last_frame` 的对称歧义（顺时针 `+90°` 比逆时针 `-270°` 短 3 倍）。
   - `_eval_quarter_qc()` 自动计算 8 窗前景水平位移曲线 `dx_curve` 与逐帧前景清晰度，若出现 `reversal_windows > 0`、`net_dx > -3.0`、`cut_spike_ratio > 2.8`、`min_width_ratio < 0.58` 或 `blur_frames >= 7`（叠化重影），仅针对该单段 `3s` 视频自动重抽 1 次择优。

3. **Stage 3 (`atlas --mode 4quarter`) — 前景旋转光流匀速抽帧与局部避糊微调**
   - `_sample_segment_indices()` 采用树冠核心区（去除了外轮廓静止边缘与树根基部）的 RGB+水平梯度亚像素块匹配计算逐帧旋转位移 `step_dx`，按正向水平位移弧长均匀抽取每象限严格 `9` 帧（`4 × 9 = 36` 帧），自动跳过起止静止抖叶帧并加密快转区间。
   - `_snap_indices_away_from_blur()` 在邻域安全窗口内自动将偶发瞬态运动模糊帧吸附至高清晰度帧，杜绝半透明叠化在纯白抠图后残留浅色重影。
