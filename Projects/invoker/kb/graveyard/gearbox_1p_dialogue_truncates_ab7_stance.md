---
title: Gearbox 1p_dialogue 压制动作动词截断 ValueTree ab7 立场 (#040)
description: 1p_dialogue 在 Layer-0 压制动作动词（我站/我走/我接过/我握紧）导致叠加 ValueTree ab7 时立场截断（Align
  0.20–0.30，vs 0p_format 0%W/80%L，#040）。
date: '2026-12-24'
---

## 试图解决什么问题
在 `#040` Gearbox 人称单离合预设包中，通过 `1p_dialogue` 提升第一人称纯口语对白比例（减少舞台动作描写）。

## 失败的方案是什么
引入第 3 条 Layer-0 负向轨迹，压制动作/舞台提示动词（`我站/我走/我接过/我握紧`）。

## 为什么失败
虽然独立日常对白率有所提升（`0.375 -> 0.5625`），但在叠加全栈 `ValueTree ab7 + L24 Style` 时，动作动词被压制导致角色失去表达立场的戏剧性物理动作载体，触发 `11–22` 字超短截断：
- `Oracle Align` 暴跌至 **`0.20–0.30`**（`0p_format` 为 `0.70`）；
- 对战 `0p_format` 惨败 **`0% W / 20% T / 80% L`**（双向换位一致性 `swap = 1.00`）；
- 多轮脱壳门控也从 `1.00` 跌至 `0.75`。

## 绝对不要做什么
- 禁止在与高强度 `Slot 3 ValueTree (ab7)` 叠加的全栈对话中启用压制动作动词的 `1p_dialogue` 离合器；
- 全栈 `ab7` 场景默认使用 `0p_format`；独立具身第一人称角色扮演选用 `1p_embodied`（`93.8%` 1P / `0%` 套话 / 四门控全 `1.00`）。

> 来源卡片：`gearbox_person_clutch_preset_pack_findings.md`（`#040`）
