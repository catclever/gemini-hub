---
id: master_time_decay_marks_and_wardrobe_integration_010
title: 迁移接入四域时间衰减、16级痕印代谢与穿衣物理碰撞引擎
status: backlog
priority: medium
tags:
- xiaoan-v3
- phase-2
- physics-decay
session: null
---

# 迁移接入四域时间衰减、16级痕印代谢与穿衣物理碰撞引擎

## 任务目标与背景
Origin Session: `conversation://9680b848-c0b4-4c29-ab0e-bfad0f477844`
前置依赖：`master_state_model_and_state_driven_routing_009`（先完成主小安与公主双人核心体征动力学及 Orion-26B 模型状态指令遵循适配验证）。

### 任务目标与背景
在验证完 Orion-26B 对主小安双人核心体征数值机制的适配度后，将仓库既有 V1 / V2 (`xiaoan_v2/mcp_server/`) 的时间流逝衰减、16 级痕印代谢与穿衣物理碰撞机制平滑迁移并接入主小安与后续三态分身体系：
1. **四域时间流逝与睡眠结算 (`TimeDecayEngine` & Sleep Settlement)**：
   - 对接 `xiaoan_v2/mcp_server/time_decay.py` 与 `reaction_engine.py` 中的 `working / resting / sleeping / punished` 四域流速冷却、赤裸挂机反涨与三档睡眠唤醒恢复（`nap / medium / deep` 及跨早 6 点/12h 换衣重置提醒）；
2. **16 级痕印与痛感计算体系 (`body_marks`)**：
   - 对接 `shared/mark_levels.md` 与 `pain_and_marks`（Lv 1-4 微红潮热 / Lv 5-8 艳红肿胀 / Lv 9-12 紫红淤血 / Lv 13-16 破皮渗血上限，按长周期自动退色 `-1 Lv`），并将局部敏感度与工具基准痛感联动至 `pain_load`；
3. **穿衣物理碰撞、逐件脱衣与 `zoetrope` 视觉契约对齐**：
   - 对接 `wardrobe_parser.py`、`physics_engine.py`、`shared/body_topology.json` 与 `shared/body_presets.json`（双人体态预设、衣物 `worn / half_off / torn / removed` 状态、`#调教` 道具豁免与被动 `arousal_tick / fatigue_tick`），输出结构化 Visual State Payload 供 `zoetrope` 消费。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1
