---
id: vocal_scoop_style_hints_and_chord_snap_035
title: 人声半音趋近/起音偏低风格提示（方案 B）与和弦保护吸附优化
status: completed
priority: medium
tags:
- melody
- jianpu
- frontend
- backend
session: conversation://6a059044-58e7-4e48-9f22-8d004930ef22
---

# 人声半音趋近/起音偏低风格提示（方案 B）与和弦保护吸附优化

## 任务目标与背景
基于新版调内音高吸附实现方案 B（不折叠音符数量，保留原位置并增加虚线/弱化样式与轻量化风格/音准提示），同时优化吸附边界：
1. 后端吸附优化（`backend/src/rameau/engines/quantizer.py`、`worker.py`、`main.py`）：
   - `_snap_midi_to_key_scale()` 支持和弦内音保护（复用 `music_theory.chord_pitch_class_weights()`，避免借用和弦如 D7 的 #4 被误吸）；
   - 将 `accidental_tol` 放宽至 `0.22`（保留更真实的半音风格），并在 `_merge_same_pitch_micro_gaps()` 中防止大幅吸附音（相邻同 MIDI 音符 `abs(prev_raw - cur_raw) > 0.35`）被误合并吞掉；
   - 补齐 `extract_melody_jianpu()` 传入 `key_name`。
2. 后端方案 B 语义标注（`backend/src/rameau/services/jianpu.py`、`chord_sheet.py`、`schemas.py`、`main.py`）：
   - `JianpuNote` / `JianpuNoteResponse` 新增向后兼容可选字段：`cents_offset`、`style_tag` (`scoop` | `passing` | `flat_onset` | `sharp_onset`)、`target_degree`、`hint`；
   - 新增纯逻辑函数 `annotate_vocal_jianpu_notes()`（严格保持音符数不变、不折叠），结合调性 + `timed_chords`（跳过和弦内音）标注保留的半音趋近/经过音（如 `#4 -> 5`、`#2 -> 3`，兼容老歌无 `raw_midi`）以及被吸附的起音偏低/偏高音（`midi != round(raw_midi)`）。
3. 前端方案 B 展示（`frontend/src/api/types.ts`、`frontend/src/components/ChordSheetView.tsx`）：
   - `JianpuNoteRibbon` 保持音符原位置与歌词对齐不变；
   - `scoop`/`passing` 使用虚线边框 + 略浅青绿底/字 + 宽胶囊角标（如 `↗5`）+ 悬浮提示 `hint`；
   - `flat_onset`/`sharp_onset` 保持主音实线绿胶囊 + 极轻起音小标记 + 悬浮偏差提示。
4. 参考 KB：`~/.gemini/Projects/Rameau/kb/playbook.md`、`~/.gemini/Projects/Rameau/kb/architecture_and_topology.md`。
5. 验收门禁：PVE 上 `uv run pytest`、`uv run ruff check src tests`、`npx tsc --noEmit && npm run build` 全部通过。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量与功能验证**（复用 PVE `dev` 子代理单次全量实测结果）：
  - `cd /root/Projects/Rameau/backend && /root/.local/bin/uv run pytest`：`124 passed, 0 failed`（10 warnings, 27.35s）
  - `cd /root/Projects/Rameau/backend && /root/.local/bin/uv run ruff check src tests`：`All checks passed!`（exit code 0）
  - `export PATH="/root/.local/share/mise/installs/node/22/bin:$PATH" && cd /root/Projects/Rameau/frontend && npx tsc --noEmit && npm run build`：`tsc --noEmit` 0 errors，`vite build` 打包 `1643` modules 至 `frontend/dist/` 成功（exit code 0）
- **交付与环境流向**：
  - PVE `/root/Projects/Rameau`（`main` 分支）本地提交：`929b293`（`11 files changed, 626 insertions(+), 34 deletions(-)`），已通过 Mutagen 同步至 Mac 工作区；尚未推送远端及重建 CT 107 容器，待公主验收确认。

## 远端推送与生产部署（CT 107）
- **GitHub `origin/main`**：`929b293`（连同并行提交 `a7e6719`、`2056d65`）已推送到位（`git ls-remote` 验证 HEAD = `2056d656ee8249e2207a7b058a7ab8e91149a555`）。
- **CT 107 Docker Compose（`/opt/stacks/rameau`）**：当前已运行 `2056d65`（包含 `929b293`），`rameau-api`（`healthy`, `0.0.0.0:9517->8000/tcp`）与 `rameau-worker`（`Up`）均为最新重建镜像。
