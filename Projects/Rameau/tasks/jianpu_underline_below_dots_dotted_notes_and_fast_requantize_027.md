---
id: jianpu_underline_below_dots_dotted_notes_and_fast_requantize_027
title: 修正简谱下划线位置、完整附点识别、去分数标与提速精简/详细切换
status: completed
priority: high
tags:
- jianpu
- typography
- ux
- backend
- frontend
session: conversation://3a95fcbd-19e8-4d77-8161-0070e3bbf47c
---

# 修正简谱下划线位置、完整附点识别、去分数标与提速精简/详细切换

## 任务目标与背景
按公主反馈打磨简谱记号与切换体验：
1. 传统简谱排版修正：低音点紧贴数字正下方，单/双减时线画在低音点下方（不再夹在数字与低音点之间），并适当拉高简谱泳道避免底部裁切。
2. 完整附点识别 + 去掉 1/4 分数角标：melody_notes.json 持久化量化后的 beats 并改用 16 分网格（步长 0.25 拍），支持识别附点八分（0.75 拍：单减时线 + 附点 •）与附点四分（1.5 拍：附点 •）；移除音符块内 1/4 等分数角标，严格遵循「每条延长线 - 代表 1 拍」。
3. 优化「精简 / 详细」切换体验：/requantize 复用已缓存 tempo_bpm 跳过重复 beat_track（从 ~6s 提速至 <1s），并在前端显示清晰的切换结果轻提示（含音符数量变化）。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量与功能验证**：
  - 后端：`uv run ruff check src tests` **All checks passed**；`uv run pytest tests/test_jianpu.py tests/test_chord_sheet.py tests/test_worker_pipeline_and_workbench_api.py` **34 passed in 8.68s**。
  - 前端：`npx tsc --noEmit && npm run build` **0 errors**（1.66s）。
  - CT 107 线上实测：热切换 **`clean` 仅耗时 `0.94s`**（`245` 音 vs `detailed` `405` 音），16 分网格持久化 `beats` 实测检出 **55 个 `0.75` 拍附点半拍** 与 `1.5` 拍附点一拍；减时线已移至低音点下方，分数角标已移除，工具栏切换即时展示音符数提示。
- **交付与环境流向**：Commit `97af075` 已推送至 `origin/main` 并在 CT 107 `:9517` 重建生效，看板任务 `027` 闭环。
