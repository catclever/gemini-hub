---
id: slot2_slot4_coactivation_rep_loop_mitigation_051
title: 排查并缓解 BookActivator × Slot 4 长胶囊低温共激活复读环（B1）
status: completed
priority: high
tags:
- slot2
- slot4
- book_activator
- cohab
- runtime
- stability
session: conversation://f694a6c6-8482-4bac-82c1-a172220626a4
---

## 背景
`v2.7` 真机实测中，B1（离开星球前照料玫瑰与火山）在 `temp=0.0` 贪心解码下陷入复读环（`每天早晨清理火山上的火山渣，还为她罩上玻璃罩…`）。遥测显示当轮 Slot 2 `BookActivator` 三层同时顶满 `max_delta_ratio=0.14`，且 Slot 4 注入了 `222 tok` 高密度同源剧情胶囊（同时误混入 `s1_red_faced_gentleman` 噪声胶囊）。

## 归属判断
属于 Cartridge 卡带/播放器层局部稳定性问题，**无需退回 `invoker` 原研**（上游 `#055` 与本仓 `#046/#048` 验收 `BookActivator` 本体 `token_rep4=0.00796`）。

## 排查与修复步骤
1. 用播放器默认对话采样温度（如 `temp=0.6~0.7`）与轻度 repetition penalty 对照复测 B1，区分纯贪心吸引子与残差过饱和。
2. 在 `temp=0.0` 严苛条件下做单变量消融：下探 `BookActivator` `max_delta_ratio`（`0.10 / 0.12`）、关闭 Slot 4 胶囊、剔除 `s1_red_faced_gentleman` 噪声胶囊。
3. 如确有共激活过饱和，在 Cartridge 层新增「当轮 `Slot 4 capsule_active=True` 时对 `BookActivator` 施加轻量协同退让系数」的可配置机制，并补齐 MLX/PyTorch/NumPy 对等单测。

## 约束与边界
- 严禁复辟已在 `#048` 证伪剥离的 `Chassis ISM` 视角阀。
- 严禁盲改 `ValueForest` `WTM-peak`。
- 来源：2026-12-25 `v2.7` 真机三组对话实测复盘。

## 补充实证与扩展范围（2026-12-27 · 来自 `#054` `G0–G5` 6 组对照组）
- **新增协同范围**：在原 `Slot 2 BookActivator` 协同退让基础上，同步纳入 **`#054` `EarlyVoiceProjector`（`B1 L6–L12`）**：
  1. 当 `Slot 4 capsule_active=True` 时，可配置协同退让系数（如 `slot4_coact_slot2_scale=0.5`, `slot4_coact_early_voice_scale=0.6`），**无需开启 36 层 `fade_capsule` 注意力退火 hook**；
  2. 为 `EarlyVoiceProjectorHook` 增加可选**后段平滑退火**（`steady_decay_end_token` / 降低默认 `steady_scale`），验证 `D6` 防循环（`0.6145 -> 0.0361`）同时尽量保留 `A3` 极简短句锋芒。
- **6 组对照基线锚点（`Qwen/Qwen3-8B` 8-bit MLX, `temp=0.0, max_tokens=256`）**：
  - `G0_baseline`: `B1=0.7698`, `B3=0.5849 + chào.`, `D6=0.6145`, `A3=65ch/0.0227`
  - `G5_full_target`（含协同退让 + `B1 steady=0.0` + 模拟 `#052`）: `B1=0.0000`, `B2=0.0345`, `B3=0.1105`（零乱码且答出“忘了画皮带”）, `D6=0.0361`, `C4 leak=0`（注：`steady=0.0` 一刀切令 `A3` 变 `261ch`，正式实现需平滑退火或保留轻量 `steady`）。
