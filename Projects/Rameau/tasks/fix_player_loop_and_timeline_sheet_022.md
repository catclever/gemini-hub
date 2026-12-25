---
id: fix_player_loop_and_timeline_sheet_022
title: 修复播放器闪烁卡0 Bug 并升级等比时值游标乐谱视图
status: completed
priority: high
tags:
- bugfix
- frontend
- backend
- timeline
session: conversation://3a95fcbd-19e8-4d77-8161-0070e3bbf47c
---

# 修复播放器闪烁卡0 Bug 并升级等比时值游标乐谱视图

## 任务目标与背景
1. 修复致命 Bug：BottomPlayer 重置 useEffect 依赖内联回调 onPlayStateChange 导致播放时每帧重置 currentTime=0、isPlaying=false 与歌词句闪烁；改用 ref 隔离重置 + useCallback 稳定回调 + 60fps requestAnimationFrame 顺滑游标。\n2. 后端 SheetLine / SheetLineResponse 兼容新增 jianpu_notes（start_sec / end_sec / midi / degree / octave_shift / beats / text_token）。\n3. 重构 ChordSheetView：去掉厚重每行卡片边框，改为干净连续的暖纸白乐谱泳道（极细分割线），按真实时间比例渲染和弦区块与简谱音符长短条，并加入实时顺滑推进的酒红垂直定位游标（支持点击泳道任意秒数跳转）。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量与功能验证**：
  - 后端：`uv run ruff check src tests` **0 errors**；`uv run pytest tests/test_chord_sheet.py tests/test_jianpu.py tests/test_worker_pipeline_and_workbench_api.py` **27 passed in 8.64s**。
  - 前端：`npx tsc --noEmit && npm run build` **0 errors**（1.62s）。
  - CT 107 实测：健康检查 `{"status":"ok","db_ok":true}`；实际曲目 `I Am the Music Man` 返回 `has_jianpu=True`、62 行、`jianpu_notes` 实测字段完整（`start_sec: 8.29, end_sec: 8.44, midi: 66, degree: '#4', octave_shift: 0, beats: 0.2809, text_token: '#4='`）。
- **交付与环境流向**：Commit `b147b04` 已推送至 `origin/main` 并在 CT 107 `:9517` 重建生效（44s 完成）。
