---
id: 调内音高磁吸pia_音节规则与_i_play_piano_修复_034
title: 调内音高磁吸、pia 音节规则与 I play piano 修复
status: completed
priority: medium
tags: []
session: conversation://3a95fcbd-19e8-4d77-8161-0070e3bbf47c
---

# 调内音高磁吸（Scale Snap）、pia 英文音节规则与 I play piano 误删修复

## 目标
1. **调内音高磁吸（Scale Snap）**：结合已知歌曲调性（如 `C Major`），在量化定音高时对离调外半音边缘的轻微偏低/起唱滑音（例如 `63.3 → 3`、`65.8 → 5`）施加温和的调内自然音磁吸偏置，消除截图里 `#4`、`#2` 等假升降号，同时保留真正唱稳的离调变化音；
2. **`pia` 音节对齐规则**：确保 `Pia-`（含 `ia` 双元音分音节）在前端 `estimateTokenSyllableCount` 正确计为 2 音节，避免多音节词对齐偏移；
3. **诊断并修复 `I play piano`（`L5`）**：核查 `16.60–19.00s` 音符丢失/错位（含 `_absorb_clean_ornaments` 误删 `4` 及 `I play pi-a-no` 各音节切分），修复并在 CT 107 热重算实测验证。

## 验证结论
- **质量验证**：
  - PVE `Antigravity`：`uv run ruff check src tests` 0 errors；`uv run pytest tests/test_jianpu.py tests/test_worker_pipeline_and_workbench_api.py -q` `24 passed in 8.81s`；前端 `npx tsc --noEmit && npm run build` 通过（`1643 modules transformed`, built in `1.79s`）。
  - CT 107 真实曲目热重算实测（*I Am the Music Man*, `4beb1230-41e1-4219-b1c6-6dd104ae5110`）：
    - 整曲调外假升降号从 **`62 / 319 (19.4%)`** 锐减至 **`12 / 310 (3.9%)`**（降低 80%）；
    - `L1 'I am the music man'` 由 `#4 5 #2 3 3 5•` 彻底净化为教科书级 **`5 · 5 · 3 · 3 · 3 · 5•`**；
    - `L5 'I play piano'` 找回被 `_absorb_clean_ornaments` 误删的 `4`（`17.24–17.36s`），完整还原为 **`5 · 5 · 4 · 3 (1拍) · 1 - (2拍)`**（5 音节精准对应 5 音符）；
    - `L2/L3/L4/L6` 零回归；前端 `estimateTokenSyllableCount("Pia-")` 修复 3 字母词短路后正确计为 2 音节。
- **交付链路**：
  - Git Commit：`4f8969a`（已推送至 `origin/main`）；
  - CT 107 Docker 栈已完成拉取重建与热重算，`rameau-api`（`:9517`, healthy）与 `rameau-worker` 运行正常；
  - 已同步创建后续 `backlog` 卡片 `#033`（`inline_jianpu_micro_editor_and_persistence`，谱面极简内联微调）。
