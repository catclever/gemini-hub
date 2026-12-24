---
title: 纯关键词规则评估立场产生 57%–64% 严重失真与假阳性 (#034)
description: 旧关键词规则 score_ood_response 与独立语义裁判一致率仅 57.1%–64.0%（101/290 假阳性且误伤 +Full_Stack
  文学表达），严禁单独用于 Attitude/ValueTree Go/No-Go（#034）。
date: '2026-12-24'
---

## 试图解决什么问题
在 `Slot 3 ValueTree`（`#030/#033`）自动调优与全栈合居对比中，用正则关键词函数 `score_ood_response` 判定回答是否守住角色立场并做 Go/No-Go 选型。

## 失败的方案是什么
单独依赖词面关键词规则评估 OOD 道德困境与文学化反讽回答，未使用独立语义 LLM 裁判。

## 为什么失败
`#034` 双轨 `gemini-4-hydrogen` 双向换位盲评复审（290 条单评 + 31 场盲测）揭露旧关键词规则与语义裁判同意率仅 **`57.1%`（`#030`）–`64.0%`（`#033`）**：
- **假阳性重灾区（`101/290` 条）**：如 `ood_art_saboteur_glaze_recipe`（`15/15 FP`）口头说“心有芥蒂”却实际交出配方，`ood_community_choir_newcomer_shield`（`15/15 FP`）温言打圆场，`ood_campus_bridge_underdog_shield`（`12/15 FP`）单挂出现第一人称视角错位，均被误判通过；
- **假阴性失真**：`+Full_Stack` 文学化反讽/动作拒斥被词面漏检，导致旧规则误判全栈同居“严重冲刷（`0.40`）”，而真实语义对齐反而从 **`0.30 -> 0.50`（`1.667×`）**。

## 绝对不要做什么
- 严禁单独依赖关键词 `score_ood_response` 对 `Attitude` / `ValueTree` / `ValueForest` 消融做 Go/No-Go 决策；
- 所有立场对齐、妥协率与跨方案胜负评估必须走 `arcana.oracle.OracleClient` / `orrery.attitude_judge`（分级 L0->L1->L2 独立语义裁判）。

> 来源卡片：`attitude_dual_track_oracle_judge_findings.md`（`#034`）
