---
id: disable_default_key_scale_tuning_comp_014
title: key_scale 模式默认关闭自动起调偏移补偿
status: completed
priority: low
tags:
- intonation
- fix
session: conversation://9b1ec537-65ba-4f06-9bee-455defcf0637
---

# key_scale 模式默认关闭自动起调偏移补偿

## 任务目标与背景
将 pitch_accuracy.py 中 compensate_tuning=None 的默认策略改为仅在 reference_dtw 模式自动启用补偿；无原曲参考的 key_scale 模式默认直接按 A4=440Hz 标准音高评估（避免统计抵消产生的噪音偏移误差），仍保留显式 compensate_tuning=True/False 覆盖。同步在 test_pitch_accuracy.py 增加默认断言。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
1. **质量与功能验证**：
   - 修改 [pitch_accuracy.py](file:///Users/kael/Projects/Rameau/backend/src/rameau/services/pitch_accuracy.py)（`compensate_tuning=None` 时仅 `reference_dtw` 自动启用偏移补偿，`key_scale` 默认 `False` 直评 `A4=440Hz`）及 [test_pitch_accuracy.py](file:///Users/kael/Projects/Rameau/backend/tests/test_pitch_accuracy.py)。
   - PVE `cd /root/Projects/Rameau/backend && /root/.local/bin/uv run pytest tests/test_pitch_accuracy.py -v && /root/.local/bin/uv run ruff check src tests` → **`8 passed in 6.00s`**，**`All checks passed!`**。
2. **交付与环境流向**：
   - Commit SHA：`342f1fe`（已推送至 `origin/main` -> `https://github.com/catclever/Rameau`）。
