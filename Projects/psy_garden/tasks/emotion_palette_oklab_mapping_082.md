---
id: emotion_palette_oklab_mapping_082
title: 情绪极向与植物视觉/成长属性映射词典（对齐 Oklab Surface Map）
status: backlog
priority: medium
tags:
- ai
- mechanics
- emotion_palette
- ruby
session: null
---

# 情绪极向与植物视觉/成长属性映射词典（对齐 Oklab Surface Map）

## 任务目标与背景
构建 `ai/data/emotion_palettes.yml` 及情绪极向映射机制，将对话结算后的心理/情绪状态转化为 Godot 庭院视觉与生长属性参数：

- **映射目标**：对齐 `window.PsyGardenBridge.spawnPlant` 与 V2.1 Oklab Universal Surface Map 规范（取代初版 `design.md` 的 CSS `hue-rotate`）：
  - `slot_palette`（叶冠槽 1 / 花瓣槽 2 / 点缀槽 3 的 Oklab 色偏与模式：Mood Shift vs Full Dye）
  - `soul_glow_intensity` & `soul_glow_color`（A 通道灵魂微光呼吸强度与色温，可联动羁绊分）
  - `tint_hex`（未配 Surface Map 的静态 3 层与老 36F 植物兼容回退染色）
  - 成长属性修正系数（成熟时长偏移、株高缩放微调）
- **待定决策（开工前确认）**：情绪颗粒度选择（极简 4 档 vs 6~8 核心情绪词典 vs 连续心理向量公式映射）。
- **来源上下文**：在回归 AI 与机制设计时，已确定先完成 383 种植物心理档案与 100+ 主题句库及 Ruby 实验舱，情绪色盘与属性映射列为后续独立任务处理。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1
