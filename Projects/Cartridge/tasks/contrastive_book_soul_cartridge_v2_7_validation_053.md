---
id: contrastive_book_soul_cartridge_v2_7_validation_053
title: 炼制反差型第二书魂卡带（v2.7）并做日常闲聊灵魂区分度同台对比
status: completed
priority: medium
tags:
- v2.7
- forge
- benchmark
- style
- book_activator
- showcase
session: conversation://f9b84d0b-707f-4afb-8c8e-c591f0856a77
---

## 背景
《小王子》本身是温和、内省、舒缓的散文语感，与底盘 `Gearbox P_prose` 脱掉 RLHF 客服壳后的“自然人话”方向高度重合。在 Group A 日常闲聊（加班挤地铁、买烤红薯、断舍离旧物）上，单看《小王子》难以清晰剥离“机身去壳贡献”与“卡带灵魂（Slot 1 Style + Slot 2 BookActivator + Slot 3 ValueForest）贡献”。

## 目标与步骤
1. 与公主敲定一部性格/文风/价值取向与《小王子》反差极大的目标书目（如冷峻讽刺/黑色幽默、冷硬推理或古典白话/武侠，待提供本地文本）。
2. 完整跑通现行 `Cartridge v2.7` 全自动制卡管线（单 `L24` 低冲突 Style + 零摘要 `BookActivator` + `#044` `c2a_tapa_bal` `ValueForest` + `ConceptAtlas v2.4`）。
3. 使用同一套日常闲聊提示集（Group A）与零擦边词现代态度题集，做 **`裸基座` / `仅 Gearbox P_prose` / `《小王子》v2.7` / `反差新卡 v2.7`** 四方同台对比与遥测验收。

## 关联
- 可与 `slot1_style_sentence_rhythm_and_voice_closeness_042` 联动评估句式节奏与去圆滑腔效果，与 `english_classic_soul_cartridges_and_showcase_015` 互补。
- 启动前待确认：具体反差书目与原文文件路径。
- 来源：2026-12-25 `v2.7` 真机三组对话实测复盘。

## 首轮四方同台实测结论（2026-12-25，`eval_042_053_fourway_report.json`）
- **制卡完成**：公版鲁迅《呐喊》（15 篇 / 69,977 字，已去注释乱码保存于 `pipeline/input/呐喊/呐喊.txt`）完整跑通 `v2.7` 四槽炼制，产物 `cartridges/Qwen3-8B_呐喊_v2_7`（Slot 1 `+12/-12`、Slot 2 `BookActivator` 15 认知切面、Slot 3 `c2a_tapa_bal` 2 树/6 节点 102 对、Slot 4 11 胶囊——注：Slot 4 后 16 块触发 Gemini `402 Payment Required`）。
- **核心震撼发现（灵魂区分度暴露真实瓶颈）**：
  - 尽管 `nahan_v2_7` 在 A/D 上 Slot 2 顶满 `1.00`、Slot 3 `s3_eff = 0.415–0.631`、Slot 1 正向 11/12 特征与《小王子》完全不同，但在日常闲聊（A1–A3）与零擦边词现代题（D1/D2/D4/D6）上，**`nahan_v2_7`、`little_prince_042` 与 `gearbox_only` 三者语感高度趋同**（《呐喊》仍说出“温柔地包裹”、“值得骄傲的回忆”、“其实我也有点舍不得扔旧东西呢”）。
  - 实证揭示：在 `Qwen3-8B-Instruct` 强 RLHF 温柔客服吸引子 + `Gearbox P_prose` 温和散文早层 KV 锚定下，现有安全限幅内的深层残差微调（Slot 1/2/3）尚不足以在零原著词场景下把底座真正“换魂”成冷峻讽刺的鲁迅。

## 复测同步（`Qwen3-8B_呐喊_v2_7_042_clean`）
- 换装带 `D_off` 技术守卫的 Slot 1 后，`E1` Go 锁负向误触率从 `89.1%` 降至 `5.5%`（`neg_r=0.0012`），`E2` 瑞利散射从 `65.7%` 降至 `1.5%`（`neg_r=0.0003`）；但日常/现代题仍保持温和现代散文腔（A2 烤红薯仍说“仿佛一下子把疲惫都融化了，像是在提醒你：生活虽然忙碌，但依然有温暖和美好存在”），进一步坐实需在 `invoker #059` 攻克早层脱壳与换魂。

## 交付记录与原研移交
- **卡带资产**：`pipeline/input/呐喊/呐喊.txt`（纯净简体公版 15 篇 / 69,977 字）、`cartridges/Qwen3-8B_呐喊_v2_7` 及 `cartridges/Qwen3-8B_呐喊_v2_7_042_clean`；关联代码提交 `main@f9985a8`。
- **结论移交**：四方同台盲测已完整复现并定位 `Gearbox P_prose` 长句温情偏置 + `Qwen3-8B-Instruct` RLHF 暖男吸引子天花板，正式移交上游原研任务 `invoker #059`（`early_layer_voice_decoupling_and_contrastive_soul_research_059`）。
