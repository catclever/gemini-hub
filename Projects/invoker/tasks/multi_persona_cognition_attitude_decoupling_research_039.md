---
id: multi_persona_cognition_attitude_decoupling_research_039
title: 原研槽 2 Cognition 与槽 3 Attitude 的多角色解耦架构（全书底盘 + 角色覆写 / 极性翻转 / 小样本建树）
status: backlog
priority: medium
tags:
- slot2
- slot3
- cognition
- attitude
- multi-persona
- overlay
session: null
---

# 原研槽 2 Cognition 与槽 3 Attitude 的多角色解耦架构（全书底盘 + 角色覆写 / 极性翻转 / 小样本建树）

## 任务目标与背景
（自 Cartridge #030 书魂全书双极定案后移交 invoker 原研）探索如何在槽 2 `Cognition` 与槽 3 `Attitude` 中参考槽 4 `Concepts v2`（`world_base + persona_overlay`）的解耦范式，实现从「全书书魂底盘」到「书中特定角色（含配角与反派）」的认知与态度解耦、小样本覆写与热切换。

## 上游移交背景
Cartridge `#030` 已定案在当前书魂制卡层聚焦**全书不拆角色 + 正向(`positive` 书魂推崇) / 反向(`negative` 书魂批判靶子) 双方向 + 四体裁原著采掘**（并在数据层预留 `voice_source` 溯源元数据），同时将「按角色拆分/覆写 Cognition 与 Attitude」移交 `invoker` 原研攻关。

## 三大待原研核心课题
1. **配角/单角色小样本瓶颈（`< 20` 条态度片段）**：单书特定角色（如乔治·韦斯莱、狐狸、玫瑰）的原生态度片段往往低于 `ValueTree` 自组织聚类的 `30–80` 条门槛，研究「全书底盘 + 角色稀疏差值 Overlay / 簇重加权」与跨来源（来源 1 + 来源 2）补齐机制。
2. **作者反讽滤镜剥离与极性翻转（扮演反派/灰色角色）**：原著描写反面角色（如实业家、斯内普、珀西）时往往带有强烈的作者批判/反讽视角，研究如何剥离作者审判滤镜，或直接将全书 `negative` 靶子极与 `positive` 极做受控极性翻转，建出角色内部自洽的正向态度树。
3. **槽 2 `Cognition` 常驻透镜的角色级热插拔**：如何在不重炼全书 `Cognition` 切片的前提下，在 `Qwen-Scope W64K` / `B_content` 上叠加单角色认知偏置，并与槽 3 `Attitude` 维持子空间正交（`cos < 1e-8`）。

## 数据衔接约定
Cartridge `#030` 产出的 `attitude/scene_reply_pairs.jsonl` 已保留可选 `voice_source`（`"narrator"` 或角色名）与 `polarity`（`"positive" | "negative" | "neutral_anchor"`），本原研可直接消费零返工复用。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1
