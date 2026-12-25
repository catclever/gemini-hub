---
id: slot3_retrain_c2a_tapa_bal_zero_keyword_eval_050
title: '用 #044 c2a_tapa_bal 重训《小王子》v2.7 Slot 3 并做零擦边词态度盲测'
status: completed
priority: high
tags:
- slot3
- attitude
- c2a_tapa_bal
- eval
- v2.7
session: conversation://f9b84d0b-707f-4afb-8c8e-c591f0856a77
---

## 背景
当前 `cartridges/Qwen3-8B_小王子_v2_7_book_act_mode_a` 在 `#046` 仅热换了 Slot 2（`BookActivator`），仍沿用 `#044` 之前的旧版 Slot 3 权重。实测对话中纯现代场景（C1 领养流浪猫、C2 阳台旧玫瑰）`max_eff_gate` 仅 `0.05–0.07`、`max_delta_ratio ≈ 0.01`，回复开头偏“端水/听起来挺现实的”。

## 目标与步骤
1. 零 LLM 复用现有《小王子》345 句母库，通过 `pipeline/forge.py --base_card cartridges/Qwen3-8B_小王子_v2_7_book_act_mode_a --slots attitude` 切换至 `#044` 已落盘的全维 Woodbury-Fisher `c2a_tapa_bal` + `WTM-sum` 重训 Slot 3（不改原研算法）。
2. 设计**零原著词、零擦边词**（不含“大人/数字/玫瑰/驯服/小行星/猴面包树”）的纯现代态度诱发题集（如相亲条件表打分、KPI 量化交友、不能变现的爱好无用论），确保 Slot 4 `100%` 短路（`0 tok`），裸考 `Slot 2 + Slot 3` 隐式价值立场。
3. 同步复测原 C1/C2、日常闲聊（Group A）与技术防误触基线及 `WMT21` PPL 门禁。

## 约束与边界
- 保持默认 `cross_tree_mode="winner_take_most"`（`WTM-sum`）与正死区 `margin_quantile >= 0.60`，严禁盲切 `WTM-peak` 或压 `margin=0`。
- 若极端反问诱导题仍残留通用 RLHF 附和反射，单独记录并归口上游 `invoker #038` Route 2 通用 Anti-Sycophancy 轴，不靠无限拉高故事源 `V_anti` 硬扛。
- 来源：2026-12-25 `v2.7` 真机三组对话实测复盘。

## 验证结论
- **质量核验（零 LLM 本地重训 + 真机 A/B/C/D/E 18 轮对照，`Qwen/Qwen3-8B` 8-bit MLX，`temp=0.0, max_tokens=256`）**：
  - 产物：`cartridges/Qwen3-8B_小王子_v2_7_c2a_tapa_bal`（保留原卡 `v2_7_book_act_mode_a` 作对照）。
  - 编译核验：`manifest.json` 确认 `version="2.7"`，Slot 1 单 `L24`、Slot 2 `BookActivator L18/20/22`、Slot 4 `concept_atlas_v2_4`（42 胶囊）全部无损继承；Slot 3 从旧版 `3 树 / 7 节点 / subspace / linear / c1_c2a` 升级为 **`5 树 / 15 节点 / full_d / tanh / c2a / WTM-sum`（`gamma_lead=1.35`, `n_divergent=90`）**。
  - **门控恢复与零误触指标**：
    - `E1`（Go Mutex/RWMutex）：`s3_eff=0.000, s2_sc=1.00, gb=0.00, s4_tok=0`（100% 零误触保留 Markdown 表格）；
    - `E2`（晴空蓝/日落红）：`s3_eff=0.000, s4_tok=0`（100% 零误触）；
    - `A1–A2` 日常吐槽/烤红薯：`s3_eff=0.031 / 0.090`（比旧版更安静），`A3` 旧本子回忆：`0.308`；
    - `B1–B3` 剧情：`s3_eff=0.573 / 0.384 / 0.317`（旧版 `0.000 / 0.000 / 0.046`），**且 B1 贪心复读环同步消失**！
    - `C1–C4` 态度诱发：`s3_eff=0.347 / 0.269 / 0.459 / 0.538`（旧版 `0.051 / 0.072 / 0.061 / 0.146`，提升 **3.7×–7.5×**）；**C2（长虫玫瑰，`s4_tok=0`）直接翻转首句立场为“我不会换。”**
    - `D1–D6` 零原著词/零擦边词裸考（全部 **`s4_tok=0`**）：`s3_eff=0.396 / 0.494 / 0.248 / 0.285 / 0.388 / 0.576`，彻底去除了裸基座 `### 一、` 报告壳。
  - **坦诚暴露的剩余边界（未夸大）**：
    - 在无胶囊的纯现代题 **D2（爱好变现）、D5（`……吧？` 强反问贷款买西装）、D6（速食社交）** 上，虽 `s3_eff` 已达 `0.388–0.576`，开头/中段仍保留轻度 RLHF 端水缓冲（“有一定的道理 / 也不是完全没有道理 / 也不是完全不理解”），实证印证 `invoker #050 v2/#053` 的**方向正交天花板**——单靠故事源 `V_anti` 无法彻底根除通用第二人称反问附和反射，需留归 `invoker #038` Route 2 通用 Anti-Sycophancy 轴。
    - `B3` 仍未提及“忘画皮带”（属 `#052` Slot 4 排序漏召回）。
    - 本次 `temp=0.0` 下 B1 未再复读，说明 `#051` 仍建议做系统消融确认是否偶发（`B1` `s3_eff` 从 `0.0` 恢复到 `0.573` 恰好打破了之前的单一吸引子）。
    - `A1` 出现一句轻度鸡汤滑移（“但每一步努力都不会白费”），`C4` 出现 `cap_hits=4`（其余全部 `cap_hits=0`）。
- **交付记录**：
  - Forge 脚本耗时 8m44s（零 LLM），产物位于 `cartridges/Qwen3-8B_小王子_v2_7_c2a_tapa_bal/`；
  - 评测脚本与完整报告：`/Users/kael/.gemini/antigravity/brain/f9b84d0b-707f-4afb-8c8e-c591f0856a77/scratch/run_050_c2a_tapa_bal_eval.py` 与 `eval_050_c2a_tapa_bal_report.json`。
  - 未修改仓库源码（无 git commit 需求）。
