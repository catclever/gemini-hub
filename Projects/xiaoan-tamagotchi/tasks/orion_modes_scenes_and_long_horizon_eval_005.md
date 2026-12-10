---
id: orion_modes_scenes_and_long_horizon_eval_005
title: Orion-26B 输出模式、关键场景(释放/公主承受)与长程状态驱动实机摸底
status: completed
priority: high
tags:
- benchmark
- orion-26b
- state-driver
session: conversation://48f699ca-11b2-4407-8d17-fcec5c63192f
---

# Orion-26B 输出模式、关键场景(释放/公主承受)与长程状态驱动实机摸底

## 任务目标与背景
在 GDrive 模型缓存就位后，在快启纯文本 T4 上集中完成 4 项 Orion-26B 实机能力摸底：
1. 输出模式对比（含仅话语+简短动作的紧凑模式 vs 特写模式 vs 推进模式）；
2. 关键未验场景 4A（小安彻底释放 + 罚后温柔余韵）与 4B（公主作为承受者：怕疼落泪却绝不求饶 + 身体诚实顺从 + 小安心疼又克制执行）；
3. 任务 3A：仅公主输入驱动双方状态变更（结构化 delta 抽取精度 + 转译纯定性描述）；
4. 任务 3B：定性状态驱动 8–10 轮长程多轮剧情推进，检测是否会卡死或复读。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量与功能验证**：在快启纯文本 Colab T4（`koboldcpp/TheDrummer_Orion-26B-A4B-v1.1-IQ4_XS`, `vision_ready=False`）运行 `eval_orion_suite.py` 共 18 轮实机推理（总耗时 6m14s，退出码 0）：
  - Track 1（紧凑对白+短动作）：`130–162 chars`，`5.37s–7.07s/轮`，0 男性词漂移（仅第 2 条出现 3 人称括号需微调加固）；
  - Track 2（4A 释放+温柔 / 4B 公主承受）：4B 精准拿捏住“不忍伤她又不敢违逆、看穿落泪不求饶”的张力，0 第三人称漂移；4A 验证了生理性释放需定性状态显式锚定；
  - Track 3A（仅公主输入状态 JSON 提取）：`3/3` 合法 JSON（3.5s–5.8s），同时实测暴露出零样本抽取在“公主累了”与“公主自身受罚 vs 小安受罚”主体区分上的漏判（需 few-shot / 主体标签约束）；
  - Track 3B（8 轮长程防卡死）：`avg 4-gram overlap = 0.0217`（`max = 0.0321`），零卡死与零复读，歪掉的扣子/红肿掌心等细节贯穿 8 轮闭环。
- **交付与环境流向**：完整实测报告写入 `scratch/orion_4track_eval_report.md`（未改动主仓库代码）。
