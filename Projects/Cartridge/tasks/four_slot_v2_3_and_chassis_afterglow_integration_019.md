---
id: four_slot_v2_3_and_chassis_afterglow_integration_019
title: 升级 Cartridge v2.3「双引擎机身 × 四真槽卡带」协议并接入机身 Afterglow 与 Attitude 回路
status: backlog
priority: medium
tags:
- scheme-a
- v2.3
- afterglow
- attitude
- chassis
session: conversation://f9b84d0b-707f-4afb-8c8e-c591f0856a77
---

# 接入机身第二引擎 Afterglow（多通道情绪余温与跨轮抑制）

> **任务收窄说明（2026-12-06）**：原 `#019` 中关于 `v2.3` 骨架（`Style + Cognition + BaseAttitudeAssembler`）与 `Concepts v2` 数据层已由 `#020` / `#022` / `#026` 落地；关于第 3 槽 `Attitude (ValueTree v2)` 运行时接入及 `P_prose_delta` 共存契约已独立拆分并升级至 `#028`。本卡经用户确认收窄为**专职推进机身第二引擎 `Afterglow` 接入**。

## 任务目标
待上游 `invoker #015` 导出通用多通道情绪余温基底（`qwen3_8b_afterglow_v1.safetensors`）与多时间尺度状态机规范，且本仓完成新版机身软前缀与槽 3/槽 4 共存底座后，将动态门槛敏化 $\theta_t = \theta_{\text{base}} - \mathbf{s}_t \cdot \mathbf{G}$ 与对立态侧向抑制从单通道 `DynamicThresholdPlasticityController` 升级接入通用机身（`pipeline/runtime/plasticity.py` / `pipeline/config.yaml` `chassis:`），支持由第 3 槽 `Attitude` 与第 4 槽 `Concepts` 触发发射 `afterglow_impulse`。

## 前置依赖
- `invoker #015`（通用多通道情绪余温基底及 `afterglow_impulse` 规范）
- `Cartridge #028`（Slot 3 `ValueTree` 与新版机身软前缀共存契约）及 `#011`（Slot 4 `concept_atlas_v2_4` 在线调度）
