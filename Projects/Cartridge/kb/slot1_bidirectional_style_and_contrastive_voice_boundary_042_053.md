---
title: Slot 1 双向 B_delta 技术防误伤重构与反差书魂四方盲测边界 (#042/#053)
description: '定案 #042 单 L24 双向 B_delta Style（含 D_off 技术/代码防误伤守卫、entity_terms 与限幅暗坑修复，E1/E2
  误触降 16x-44x）及 #053 鲁迅《呐喊》四方同台盲测暴露的早层温情壳边界（移交 invoker #059）。'
date: '2026-12-25'
---

# Slot 1 双向 `B_delta` 技术防误伤重构与反差书魂四方盲测边界（`#042` / `#053`）

> **来源任务**：`slot1_style_sentence_rhythm_and_voice_closeness_042`、`contrastive_book_soul_cartridge_v2_7_validation_053`  
> **本地交付**：`main@f9985a8`（11 文件，全量 `310/310` + 定向 `30/30` 单测全过）  
> **上游原研移交**：`invoker #059`（`early_layer_voice_decoupling_and_contrastive_soul_research_059`）

---

## 1. `#042` Phase 1 工程修复与双向 `L24` Style 规范

1. **修复两处底层暗坑**：
   - **`forge.py` `entity_terms=[]` 盲区**：从 `--book_ledger` / `--base_card` 炼 Slot 1 时自动聚合书名、母库与 Slot 4 胶囊词表为实体黑名单，同时采集最多 60 条 `base_reply` 并入 `cliche_texts`，不再跳过 `find_entity_contaminated_features`。
   - **`L24` 独立限幅覆盖 Bug 与 `alpha_neg` 联动**：`bundle_io.py` / `mlx_backend.py` / `torch_backend.py` 在 `sl.max_delta_ratio < layer_cap`（如 `0.11 < 0.22`）时严格按单切片限幅，同时不影响 `#012` L18 四槽防拥挤语义；`eff_alpha_neg` 跟随 `style_coeff` 缩放，并在 `soul_assembler.py` 序列化 `alpha_neg_by_layer`。
2. **单 `L24` 双向 `B_delta` 切片与 `D_off` 技术防误伤守卫**：
   - `pipeline/config.yaml` `forge.slot1_style` 默认：`num_features=12`, `num_neg_features=12`, `alpha_pos=0.85`, `alpha_neg=0.75`（`<=1.0` 严格 active-only 衰减，零子阈值托底）, `max_delta_ratio=0.11`, `max_pos_rate=0.12`, `max_neg_off_rate=0.02`, `max_neg_plain_rate=0.03`, `neg_selectivity_min=2.5`。
   - `style_miner.py` 内置 `build_style_off_guard_texts(lang)`（聚合 `d_off_objective_bank_v1` + 24 段 ZH / 18 段 EN 零评测泄漏技术/代码/科普段落），硬拦截在技术/客观解释上激活率 `> 2%` 的通用中文表达轴（如 `5330`）。
   - **实测防误伤效果（`Qwen/Qwen3-8B` 8-bit MLX）**：
     - 《小王子》`E1` Go 锁负向触发率 `31.8% -> 1.5%`（`neg_r=0.0003`），`E2` 瑞利散射 `65.7% -> 12.9%`（`neg_r=0.0028`）；
     - 鲁迅《呐喊》`E1` Go 锁 `89.1% -> 5.5%`（`neg_r=0.0012`，降 **16×**），`E2` 瑞利散射 `65.7% -> 1.5%`（`neg_r=0.0003`，降 **44×**）；同时日常/现代题保持 `16%–79%` 选择性抑制。

---

## 2. `#053` 四方盲测（`bare_base` / `gearbox_only` / 《小王子》 / 鲁迅《呐喊》）核心边界发现

- **对照基线（A1–A3 + D1/D2/D4/D6 共 7 轮均值，`temp=0.0`）**：
  - 原著句长：《小王子》 `16.70` 字/句，鲁迅《呐喊》 `29.74` 字/句；
  - `bare_base`：`25.62` 字/句（含 Markdown 壳）；
  - `gearbox_only`（纯底盘）：**`39.19` 字/句**；
  - `little_prince_042_clean`：`~35.7` 字/句；`nahan_v2_7_clean`：`~37.9` 字/句。
- **架构级边界结论（移交 `invoker #059`）**：
  1. `Gearbox v2 P_prose` 在 `L0` KV 拼接处虽彻底脱掉了 Markdown 列表壳，但同时自带隐性**“长句（+13.6 字）、温和、共情散文腔”**早层锚定；
  2. 在 `Qwen3-8B-Instruct` 强 RLHF 暖男吸引子 + `L0` 温和散文壳之下，即便鲁迅《呐喊》的深层三槽全火力点火（`Slot 1` 双向 `L24` + `Slot 2 BookActivator=1.00` + `Slot 3 ValueForest=0.415–0.631`），零原著词现代对话仍被同化为温和心理博主腔；
  3. 因此，**真正的“换卡即换魂”必须通过 `invoker #059` 从早层（`L0–L12` 声线锚点 + 去温情 `Gearbox`）原研突破**，不再在 `Cartridge` 单 `L24` SAE 上过度加码。
