---
id: tune_quantizer_scale_snap_and_micro_merge_040
title: 回调量化器磁吸容差、微间隙合并与短滑音吸收参数
status: active
priority: medium
tags:
- backend
- quantizer
- jianpu
session: conversation://3a95fcbd-19e8-4d77-8161-0070e3bbf47c
---

# 回调量化器磁吸容差、微间隙合并与短滑音吸收参数

## 任务目标与背景
回调人声量化器磁吸容差与微间隙合并参数，修复童声合唱飘音误判变化音、同音级拆段及极短滑音碎片问题：
1. `_snap_midi_to_key_scale` 默认 `accidental_tol` 从 `0.22` 回调至 `0.18`（保留 `chord_pcs` 和弦外音保护）；
2. `_merge_same_pitch_micro_gaps` 将一刀切的 `abs(prev_raw - cur_raw) <= 0.35` 改为精准保护强吸附起音（`abs(prev_raw - prev_midi) >= 0.55 and abs(prev_raw - cur_raw) > 0.35`），允许常规同音级飘音合并（`<= 0.90st`）；
3. `segment_pitch_contour` 在 `clean` 模式下先合并同音级微间隙再执行装饰音吸收，并在 `_absorb_clean_ornaments` 中补充吸收紧贴（`gap <= 0.015s`）较长相邻音（`>= 0.16s`）的极短 `<= 0.08s` 滑音碎片。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1
