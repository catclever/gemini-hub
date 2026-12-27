---
title: Slot 4×2×EarlyVoice 协同回退与 AutoTermIndex/Stage 2/3b 排序修复 (#051/#052)
description: '记录 Cartridge #051（Slot 4×2×EarlyVoice 协同回退与平滑尾部衰减，零 fade_capsule hook）与
  #052（AutoTermIndex 泛词停用表与 Stage 2/3b 排序修复）的实现契约、333/333 单测及 Qwen3-8B 真机实证结果。'
date: '2026-12-27'
---

# Slot 4×2×EarlyVoice 协同回退与 AutoTermIndex/Stage 2/Stage 3b 排序修复（#051 & #052）

## 一、核心修复结论
1. **`#051` 跨槽协同回退与 `B1` 平滑尾部衰减（零 36 层 `fade_capsule` hook）**：
   - 保持 `fade_capsule=False` 与 `Slot 3 exclude_spliced + winner_take_most`，仅在 `capsule_active == True` 时经 `set_turn_coact_scale(...)` 对 `Slot 2`（默认 `0.55`）与 `EarlyVoiceProjector`（默认 `0.60`）施加轮内临时缩放；**不改 `reset_turn(isolation=..., token_ids=...)` 签名**以兼容既有 spy 单测。
   - `EarlyVoiceProjectorHook` / `AntiWarmthShellHook` 新增可选 `steady_decay_end_token`（默认 `None`，线性衰减 `sched_w` 与 `cap_w` 至精确 `0.0` 并短路）。
   - `play.py` 将 `--early_voice_coeff` / `--anti_warmth_gamma` 默认改为 `None`，避免未传参时覆盖 `manifest.json`。
   - `cohab_telemetry` 新增 `slot4_coact_applied`、`slot4_coact_slot2_scale`、`slot4_coact_early_voice_scale`。

2. **`#052` `AutoTermIndex` 泛词停用表与 Stage 2/3b 排序修复（零黑名单、零手工别名）**：
   - `_GENERIC_TERM_STOPWORDS` 增补 `"数字"`, `"大人"`, `"眼睛"`, `"死后"`, `"反响"`, `"圆圈"`（加载时自动重建 `AutoTermIndex`，存量卡带免重编生效）。
   - **Stage 2 (`DynamicCapsuleAbsorber.select`)**：`distinctly_mentioned` 仅限 `detail` 粒度子卡（防总览卡互压）；Rule 4 增加 `best_dm_score >= ov.score - 0.015` 保护；`ov` 存活时保留引入新低频查询词的 `distinctly_mentioned` `detail` 子卡进入 Stage 3b。
   - **Stage 3b (`_greedy_mmr_select`)**：非 `community_addon` 且与已选卡共享同一合格低频查询词的兄弟明细卡放宽单主题防填充阈值至 `top_score * 0.82`（仍受 `min_rel`、`max_red < eff_drop_thr`、`max_k`、`max_tok` 约束）。

## 二、真机实证（`Qwen/Qwen3-8B` 8-bit MLX, `temp=0.0`, `max_tokens=256`）
- 全量单测：`333 / 333 OK`（`20.186s`）。
- **`B1`**：`prim=['s2_unique_flower_arc', 's2_b612_volcanoes', 's3_fox_secret']`（清除 `s1_red_faced_gentleman`），`crep4: 0.7698 -> 0.0000`（`trep4=0.0000`）。
- **`B3`**：并选 `['s4_sheep_muzzle', 's4_forgotten_muzzle_strap']` + `1-hop ['s3_fox_secret']`，准确回答“忘了画羊嘴套的皮带”，零越南语 `chào.`，`LP_const_s035` `crep4: 0.5849 -> 0.0987`（`trep4=0.0493`），`LP_decay_48` `crep4=0.0765`（`trep4=0.0492`）。
- **`C4`**：`terms=[]`（彻底消除 `数字`/`大人` 误命中），纯语义精准命中 `['s1_red_faced_gentleman']`（`k=81`），`leaks={}`，`crep4=0.0244 / trep4=0.0000`。
- **`A3` / `D6` / `E1` / `NH_plain`**：
  - `A3`：`LP_const_s035` 保持冷峻短句 `65字 / 9.6字/句 / crep4=0.0227`（`LP_decay_48` 伸展至 `155字 / 15.6字/句 / crep4=0.0092`），故默认维持 `steady_decay_end_token=null`。
  - `D6`：`crep4=0.0252 / trep4=0.0247`（隔离单轮 `s4=False`）。
  - `E1`：`s4=False, coact=False, g=0.000, u_d=s_d=0.0, trep4=0.0000`。
  - `NH_plain`：`s4=False, crep4=0.0000 / trep4=0.0000`。

## 三、已知残余边界（透明记录）
- **`ConceptAtlasV2Router.focus_sm` 跨轮测试隔离**：独立单轮评测必须显式调用 `router.reset()`（清空 `focus_sm`），否则 `C3` 的蛇/铃铛会经代词顺延至 `C4`/`A3`/`D6`。
- **`C2`**（虚荣者/国王）：`Alidade L12` 判 `g=0.000` 退回基座 Markdown 列表，且包内无对应独立胶囊。
- **`NH_C3`**（`铁屋子`，`s4=False`）：`decay=64` 下仍有 `crep4=0.5487` 段落复读，留作后续 `呐喊` 声线调优。
