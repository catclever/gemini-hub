---
id: slot2_slot4_coactivation_rep_loop_mitigation_051
title: 排查并缓解 BookActivator × Slot 4 长胶囊低温共激活复读环（B1）
status: backlog
priority: high
tags:
- slot2
- slot4
- book_activator
- cohab
- runtime
- stability
session: null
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
