---
id: english_classic_soul_cartridges_and_showcase_015
title: 英文公版经典书魂卡带炼制、英文三维度评测集与海外社区 Showcase
status: backlog
priority: medium
tags:
- scheme-a
- english
- benchmark
- showcase
- community
session: conversation://0962fc21-f4d6-4833-b412-dfb5272f6b1a
---

# 英文公版经典书魂卡带炼制、英文三维度评测集与海外社区 Showcase

## 任务目标
基于已完成的多语去壳底座 **`#017 Gearbox v2`**、统一四真槽制卡流水线 **`#020`** 与英文制卡适配 **`#014`**，在 `Qwen/Qwen3-8B`（8-bit MLX / bf16 Torch）上炼制首批高辨识度英文公版经典书魂卡带（含 `Style + Cognition + Concepts` 及兼容对接 `Attitude`），补齐英文三维度定量评测集，并产出可复现的原始对比样例以支撑海外社区宣传（`r/LocalLLaMA` / LessWrong / X）。

## 依赖条件
- 依赖已完成的 **`#017`（`Gearbox v2` 多语瞬态变速箱）**；
- 依赖 **`#020`（统一四真槽制卡总管线）**、**`#014`（英文多语管线适配）** 与 **`#011` / `#018`（复合概念棱镜图谱）**。

## 核心实施要点
1. **首批高反差英文公版名著选书与炼卡（2–3 本）**：
   - 选择文风与认知反差极大的英文经典（如极简冰山派 **Ernest Hemingway** vs 机锋华丽派 **Oscar Wilde** / 哥特反思派 **Mary Shelley** / 讽刺礼俗派 **Jane Austen**），完成四真槽架构组装与专名零泄漏审计。
2. **英文三维度定量评测集与 PPL 门禁（`pipeline/evaluate.py`）**：
   - 新增 `pipeline/input/modern_transfer_en_30.txt`（30 道零原著实体的现代英文跨域问题），扩展 `evaluate.py` 支持英文三维度评测（实体零泄漏率、`rep4`、盲评胜率）及英文 `WMT21` PPL 门禁。
3. **海外社区可复现 Showcase 资产**：
   - 输出标准对照消融原话对比：`Baseline` vs `Single Book Soul` vs `Cross-Card Swap Style` vs `Faceted Concept Anti-Spoiler` vs `Technical Prompt Preservation`（`Gearbox g=0` 保留排障代码结构）vs `Multi-Turn Switch`。
4. **后续第二波延展备忘（非阻塞）**：
   - 第一波 `Qwen3-8B` 发布后再独立评估 **Gemma Scope / Gemma Scope 2** 跨基座适配。

## 知识库参考
- `kb/two_engine_chassis_and_four_slot_charter.md`
- `kb/scheme_a_v2_1_living_cartridge_spec.md`
- `kb/playbook.md`
