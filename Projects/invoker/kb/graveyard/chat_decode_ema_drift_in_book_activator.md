---
title: BookActivator chat 模式 decode EMA 漂移引发技术题全误触 (#055)
description: chat 模式下把 Assistant decode token 喂入 BookActivator d_ema 导致流形漂移与 ST0/ST1
  误触 (FPR=1.0, gate=0.89)；须改为 user-span 因果均值锁存 (99.4% 短路，#055)。
date: '2026-12-24'
---

## 试图解决什么问题
在 `#055` Stage 2 `BookActivator`（`orrery/book_activator_steer.py`）对话模式中，保持技术/排障类问题（`ST0` Go pprof、`ST1` iOS ATS）不误触发书籍认知风格注入。

## 失败的方案是什么
在 `chat` 模式生成阶段，持续把 **Assistant 的 decode 输出 token** 喂入 `d_ema`（`ema_rho = 0.05`）动态更新门控。

## 为什么失败
尽管离线校准（`mu_chat_obj` / `tau_chat`）在 `story_tech_top3` 与 `pure_tech` 上已经实现了 **`0.00` FPR**，但在真机生成阶段将助手 decode token 喂入 `d_ema` 会让状态漂移出用户提问流形，导致 `ST0` / `ST1` 活体误触率飙升至 **`story_tech_fpr = 1.0`（`mean_gate = 0.89–0.90`）**。

## 绝对不要做什么
- 严禁在 `chat` 模式下把 Assistant decode token 喂入 `BookActivator` 的门控 EMA；
- 必须在 `chat` 模式下严格仅在有效用户轮次 token（`gpos < user_probe_end`，在 `<|im_end|>` / assistant 前缀 / `splice_span` 之前停止）上做因果 `uniform_mean`，并在 `Token-0` 与全部 decode 步期间冻结锁存 `q_out`（修复后 `ST0/ST1` `mean_gate` 降至 **`0.0014`**、**`99.4%` 休眠短路**、`decode_latched_triggered = False`、`WMT21 PPL = 1.0000`）。

> 来源卡片：`book_activator_stage2_l18_20_22_and_ism_findings.md`（`#055`）
