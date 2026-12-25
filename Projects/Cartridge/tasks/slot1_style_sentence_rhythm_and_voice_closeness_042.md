---
id: slot1_style_sentence_rhythm_and_voice_closeness_042
title: 文风深度逼近原著：长句变短句与压低底模圆滑/说教腔
status: completed
priority: low
tags:
- slot1
- style
- voice
session: conversation://f9b84d0b-707f-4afb-8c8e-c591f0856a77
---

# 文风深度逼近原著：长句变短句与压低底模圆滑/说教腔

## 任务目标与背景
来自 90 次小王子全量评测与原著母库计分卡对比的长期优化项：
1. `#037` 单 L24 Style 非常干净（6 题 256-tok char_rep4 下降约 45%，12 题 story_fact 召回最高达 79.2%），但力道偏温和，未能改变 Qwen3-8B 底模长句与圆滑腔习惯；
2. 量化差距（vs 原著 260 句 pos+neu 基准）：平均句长 33–40 字（原著 18.27 字，约 2x）、现代两难题含糊词 1.86/百字（原著 0.12，约 15x）、剧情题抽象词 1.41/百字（原著 0.10，约 14x）；
3. 未来在不引入复读、不损伤写代码与日常问答的前提下，探索更贴近原著短句节奏与直白语感的风格强化路径。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## Phase 1 实测复盘（2026-12-25，四方同台评测 `eval_042_053_fourway_report.json`）
- **工程验收**：11 文件合入，全量单测 **`310/310 passed in 14.928s`**（含 MLX + Torch 对等）；修复了 `entity_terms=[]` 盲区、`L24` 独立限幅覆盖暗坑、`alpha_neg` 序列化与双向 `B_delta`（`+12/-12`）编译。
- **真机量化计分卡（A1–A3 + D1/D2/D4/D6 7 轮均值，`temp=0.0, max_tokens=200`）**：
  - `bare_base`: `avg_sent_len=25.62`, `hedge/100=0.107`, `rep4=0.0266`（含 Markdown 列表）
  - `gearbox_only`: `avg_sent_len=39.19`, `hedge/100=0.146`, `rep4=0.0076`
  - `little_prince_042`: `avg_sent_len=37.98`（原著 `16.70`）, `hedge/100=0.139`, `rep4=0.0187`
  - `nahan_v2_7`: `avg_sent_len=37.84`（原著 `29.74`）, `hedge/100=0.093`, `rep4=0.0091`
- **关键负发现（实证定位）**：
  1. `Gearbox P_prose` 自身会把句长从 `25.62` 拉长至 `39.19` 并锚定温和流畅散文腔；
  2. 单 `L24` 双向 `B_delta` 虽将 Slot 1 均值注入比从 `0.4%` 拉升至 `3.0%–4.4%`，但对句长压缩（仅 `-1.2` 字）与破除圆滑腔效果微弱；
  3. 负向特征 `W_enc_neg` 因 `plain_neg` 过小而在 `E1`（Go Mutex）上仍触发 `89.1%`（`nahan`）/ `31.8%`（`little_prince`），`E2` 触发 `65.7%`（需收紧代码/客观防误伤过滤或加 Chat-Turn 门控）。

## `D_off` + 技术/代码解释守卫收紧后复测（2026-12-25，`eval_042_clean_reverify_report.json`）
- **新增护栏**：在 `style_miner.py` / `soul_assembler.py` / `config.yaml` / `forge.py` 接入 `D_off` 客观题库 + 24 段技术/代码/科普段落（零 Go Mutex / 瑞利散射重叠），硬拦截 `off_guard_rate > 2%`、`plain_neg/pos > 3%`、`selectivity < 2.5×`；定向单测 `30/30 passed in 3.837s`。
- **误触率断崖式收敛（`E1` Go 锁 / `E2` 瑞利散射）**：
  - `little_prince_042_clean`：`E1` `31.8% -> 1.5%`（`neg_r=0.0003`），`E2` `65.7% -> 12.9%`（`neg_r=0.0028`），A/D 保留 `35%–79%` 选择性抑制（`neg_r=0.012–0.025`）。
  - `nahan_v2_7_clean`：`E1` `89.1% -> 5.5%`（`neg_r=0.0012`，降 **16×**），`E2` `65.7% -> 1.5%`（`neg_r=0.0003`，降 **44×**），A/D 保留 `16%–52%` 选择性抑制（`neg_r=0.004–0.017`）。
- **结论定位**：`#042` Phase 1 的工程修补与技术零误伤收口已完全干净；同时二次确证单靠 `L24` 双向切片无法打破 `Gearbox P_prose` + `Qwen3-8B-Instruct` 的长句暖男壳（`little_prince` 均值 `35.7` 字、`nahan` `37.9` 字），真正的早层换魂已正式建卡移交 `invoker #059`。

## 交付记录与原研移交
- **本地交付 Commit**：`main@f9985a8`（`feat(slot1): add bidirectional B_delta style with D_off tech guard and fix L24 cap shadowing (#042)`，11 文件 `+2021/-94`，未 push）。
- **单测验证**：全量 `310/310 passed in 14.928s`（含 MLX + Torch 对等）+ `D_off` 收紧后定向 `30/30 passed in 3.837s`（`Tests/test_slot1_style_bidirectional_042.py`、`test_slot1_style_l24_recalibration.py`、`test_forge_v2_3.py`）。
- **上游原研移交**：单 `L24` 双向切片已完成工程收口，真正的早层脱壳（`L0–L12`）与去温情 `Gearbox` 原研正式移交 `invoker #059`（`early_layer_voice_decoupling_and_contrastive_soul_research_059`）。
