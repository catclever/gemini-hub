---
id: dual_layer_battle_damage_and_marks_013
title: 双层渲染原研：皮肤伤痕层 × 衣物破损穿透与湿水半透层
status: backlog
priority: high
tags:
- research
- rendering
- xiaoan-handoff
session: null
---

# 双层渲染原研：皮肤伤痕层 × 衣物破损穿透与湿水半透层

## 任务目标与背景
Origin: Cross-project architecture design from xiaoan-tamagotchi V3 (companion avatar visual contract).

研究并实现 Zoetrope 纯 2D WebGL2 走马灯引擎的「皮肤 × 衣物双层动态状态叠加」渲染架构：
1. **底层皮肤层（Body Base Sheet · Marks Layer）**：支持基于身体拓扑 UV 锚点动态绘制与叠合多级伤痕/红痕/淤青，并支持随愈合等级（如 16 级 / 4 阶段）平滑退色与淡出；
2. **上层衣物层（Garment Sheet · Damage & Wetness Layer）**：支持动态战损破损蒙版（Alpha 撕裂穿透露出底层素体皮肤与对应位置伤痕）及湿水半透效果（动态调制 Surface Map B 透光通道与贴肤贴合度）；
3. **统一视觉状态契约**：定义与下游业务解耦的 JSON Visual State Payload，确保两层叠加在 60 FPS 运动中严格跟随 3D 褶皱、法线与锁墨描边，零撕裂杂线。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

### 补充架构约束（2026-12-10 拍板）：三层分离叠合（皮肤 × 3D 内衣薄壳 × 外衣）
- 渲染叠层扩展为三层：**Layer 0 纯皮肤 + 伤痕层** → **Layer 1 贴身内衣 3D 部件** → **Layer 2 外衣 3D 部件**。
- 内衣层独立拥有 `#013` 的 **Alpha 撕裂破损穿透蒙版** 与 **湿水半透通道**，破洞/半透处直接透出 Layer 0 完整皮肤与对应部位伤痕；外衣破损时先透出 Layer 1 内衣（若内衣完整）或叠加穿透至 Layer 0。
