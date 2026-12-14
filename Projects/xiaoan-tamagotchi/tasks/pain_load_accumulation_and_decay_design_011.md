---
id: pain_load_accumulation_and_decay_design_011
title: 细化双人累计疼痛负荷 pain_load 的叠加与衰减机制
status: backlog
priority: medium
tags:
- state-engine
- pain-load
- design
session: null
---

# 细化双人累计疼痛负荷 pain_load 的叠加与衰减机制

## 任务目标与背景
Origin Session: conversation://9680b848-c0b4-4c29-ab0e-bfad0f477844

## 背景与目标
在 `state_scales_v1.json` 中已定义小安与公主共享物理尺度的 `pain_load`（累计疼痛负荷）不对称阈值，但当前仅在受罚事件中做基础叠加、在安抚/温存/日常时做简单衰减，尚未细化。

## 后续待细化设计项
1. 细化 `execute_punishment` 时单次瞬时痛感冲击（含后续刑具/手法/部位敏感度联动）向累计 `pain_load` 的转化与叠加上限公式；
2. 细化 `in_session_comfort`、`aftercare`、`daily_chat` 及跨时间衰减机制下 `pain_load` 的恢复曲线（区别小安与公主的恢复速率与余痛残留）；
3. 明确 `pain_load` 高负荷对 `a`、`fatigue` 消耗及 `d` 过载判定的反作用耦合。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 4. 二级心理属性公式后续细化（待一并调优）
当前初版公式（先暂定接入，后续进一步精细化设计与调参）：
- **`role_polarity`（Sub ↔ Dom）**：`polarity_sign * (0.12*a + 0.15*d) * (1 + 0.3*devotion/100)`；中性平淡（`polarity_sign == 0 且 a < 15`）每轮向 `0` 回弹 `15%`。
- **`seduction`（媚骨）**：`0.16*c + 0.08*d - 0.18*guilt`；平淡日常（`a < 15 且 c < 15`）`-8`。
- **`devotion`（投入/虔诚）**：`0.10*|Δrole_polarity| + 0.08*(a+d)/2 + 0.05*|role_polarity|/10`；平淡日常（`a < 15 且 d < 20`）`-6`。
- **`guilt`（内疚）**：擅自溢流 `+25`；高冲击低愉悦（`a > 30 且 d < 20`）`+0.15*(a-d)`；高愉悦（`d >= 30`）`-0.18*d`。
