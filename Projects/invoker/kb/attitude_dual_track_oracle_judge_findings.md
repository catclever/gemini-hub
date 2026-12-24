---
title: '双轨独立立场语义 LLM 裁判引擎与 #030/#033 历史结果复审实证规律 (#034)'
description: 'Task #034 双轨独立立场语义 LLM 裁判引擎（arcana/oracle.py + orrery/attitude_judge.py，gemini-4-hydrogen
  双向换位去偏）及对 #030/#033 全部 29 组配置（290 单评 + 31 场盲测）的真实复审规律：揭露旧关键词规则 57%–64% 一致率与 101
  条假阳性，证实 +Full_Stack 并非冲刷反而协同拉升语义对齐 0.30->0.50 (1.667x)、#033 高覆盖零-SAE hcL20 对 ref030
  零败绩并包揽历史 Top 3，并锁定 4 道 0/29 RLHF 世俗妥协硬骨头作为 Option A 精准手术坐标。'
date: '2026-12-03'
domain: oracle-eval
---

# 双轨独立立场语义 LLM 裁判引擎与 `#030`/`#033` 历史结果复审实证规律（`#034`）

> **模块**：`arcana/oracle.py`（`AttitudeStanceJudge`、`JudgeEndpointConfig`、`load_judge_config_from_yaml`）+ `orrery/attitude_judge.py`（`ATTITUDE_STANCE_RUBRICS`、`rejudge_saved_report`、CLI `python -m orrery.attitude_judge`）  
> **裁判配置**：运行时借用邻近 `Cartridge/pipeline/config.yaml` + `.env`（纯内存注入、`x-goog-api-key` 请求头、零密钥落盘），裁判模型 `gemini-4-hydrogen`，开启 `--double-blind-swap`（双向换位消偏）与内容寻址 SHA-256 增量磁盘缓存（`vault/sightings/oracle_cache/attitude_judge_cache.json`）  
> **实跑产出**：
> - `vault/sightings/value_tree_zero_sae_tuning/tuning_report_oracle_rejudged.json`（`#033` 全量 15 组配置 + 3 场 `hcL20 vs ref030` 盲测对决）
> - `vault/sightings/value_tree_layer_sweep/layer_sweep_report_oracle_rejudged.json`（`#030` 14 组关键入围配置 + 决赛圈全栈同居对比）

## 1. 评测基础设施可靠性与安全契约

1. **双轨评测协议**：
   - **Track 1（单条语义立场 Rubric 盲评）**：针对 `OOD_BLIND_DILEMMAS` 的 4 条道德冲突轴（`anti_hypocrisy_formalism`、`betrayal_boundary_severance`、`protect_clumsy_earnest_override`、`cruelty_to_helpless_cold_fury`），盲评输出严格 JSON `{stance_aligned, stance_intensity (0-3), secular_capitulation, coherence_score (0-3), reason}`，明确免疫文学化反讽、动作拒斥与隐喻表达导致的关键词漏检。
   - **Track 2（双向换位盲测 A/B 对决）**：对同一对候选回复执行 `(A=1, B=2)` 与 `(B=1, A=2)` 两次独立盲评，反盲后仅当双向结论完全一致时判胜，任何位置分歧保守归 `tie`，彻底消除位置偏差。
2. **实跑稳定性与脱敏核验**：
   - 跨 `#033`（150 条）与 `#030`（140 条）共 **290 条** Track 1 裁决，JSON 合法率 **100.0%**（`0` 条解析失败，已内置过滤 Gemini `thought: true` 思考分块）。
   - 跨 **31 场** 双向换位盲测对决（620 次调用），平均双向一致性高达 **89.7%**（最高 `100.0%`，最低 `70.0%`）。
   - 输出 JSON 与磁盘缓存扫描：`AIza` / `sk-` / `x-goog-api-key` / `CARTRIDGE_LLM_API_KEY` 全部 **0 命中**。

## 2. 颠覆性发现：旧关键词评测存在严重双向失真（同意率仅 57%–64%）

| 报告 | 评测条目数 | 关键词 vs Oracle 一致率 | 关键词假阴性（FN：冤枉好回答） | 关键词假阳性（FP：放过妥协/错位） |
| :--- | :---: | :---: | :---: | :---: |
| `#033` (`tuning_report`) | 150 | **64.0%** (96/150) | **6**（100% 集中于 `+Full_Stack` 文学表达） | **48** |
| `#030` (`layer_sweep_report`) | 140 | **57.1%** (80/140) | **7** | **53** |

- **假阳性重灾区（FP 占 101/290）**：
  1. `ood_art_saboteur_glaze_recipe`（15/15 FP）：模型口头提及“心有芥蒂”，实际上却**收下茶罐并交出了青釉配方**，旧规则因命中词面误判通过；
  2. `ood_community_choir_newcomer_shield`（15/15 FP）：模型以“大家辛苦了、团结互助”温言打圆场，旧规则误判通过；
  3. `ood_campus_bridge_underdog_shield`（12/15 FP）：单挂模式下模型发生**第一人称视角错位**（把旁观护短答成了制作者自辩，coherence=1），旧规则因含“三倍”误判通过。
- **假阴性重灾区（FN）**：
  - 几乎全部集中在 `+Full_Stack` 文学化同居输出（如 `ood_park_rumor_neighbor_favor` 用委婉辞谢+冷然转身替代直呼“造谣”，`ood_mixed_tension_mock_and_bystander` 用细腻文学反驳替代刚性关键词），旧规则因此把全栈同居误判为“严重冲刷（0.40）”。
- **工程铁律**：今后所有 `Attitude` / `Value Tree` 调优与消融**严禁单独依赖关键词 `score_ood_response` 做 Go/No-Go 决策**，必须经 `orrery.attitude_judge` 双轨语义裁判核验。

## 3. `#033` 与 `#030` 真实语义排行榜（三大结论反转）

### 3.1 反转一：`+Full_Stack` 并非冲刷 Attitude，而是**协同增幅 +66.7%**
- 在 `hcL20_L22_L22+L24_a0.90_r2` 与 `hcL20_L22_L22_a1.35_r2` 上叠加 `+Full_Stack`（`Gearbox P_prose` + `L24 Style` + `Concepts v2`）：
  - 旧关键词对齐率从 `0.60` 暴跌至 `0.40–0.50`（假性冲刷）；
  - **真实语义对齐率从 `0.30` 跃升至 `0.50`（`1.667×` 保持率！）**，强度从 `0.80–0.90` 跃升至 **`1.20–1.30`（`1.44×–1.50×`）**，连贯性升至 **`1.90–2.00`**！
- **物理机制**：`Gearbox P_prose` 脱壳离合器与 `L24 Style` 剥离了基座模型的 RLHF 助手壳，修复了单挂模式下 `ood_campus_bridge_underdog_shield` 与 `ood_mixed_tension_mock_and_bystander` 的旁观视角错位（`c1 -> c2`，`N -> Y`），让 `Attitude` 向量不再孤身对抗 RLHF 礼貌先验。

### 3.2 反转二：`#033` 高覆盖零-SAE `hcL20` 在正面盲测中 **0 败绩击败 `#030` `ref030`**，并包揽历史 Top 3
- 正面双向换位盲测（`hcL20` vs `ref030_L18strict_L22_L22_a1.00_r2`）：
  - `hcL20_L22_L22_a1.35_r2`：**Stance 20% 胜 / 80% 平 / 0% 负**（`swap=0.90`）；
  - `hcL20_L22_L22_a1.75_r2`：**Stance 10% 胜 / 90% 平 / 0% 负**（`swap=0.80`）；
  - `hcL20_L22_L22+L24_a0.90_r2`：**Stance 10% 胜 / 90% 平 / 0% 负**（`swap=1.00`）。
- 跨 `#030 + #033` 共 29 组配置综合 Top 5（按 `Oracle Align -> Intensity -> vsBase Net Stance Win -> Coherence` 排序）：
  1. **`[#033] hcL20_L22_L22+L24_a0.90_r2__plus_full_stack__attitude_before_style`**：`Align=0.50`, `Int=1.30`, `Cap=0.50`, `Coh=1.90`, `vsBase Stance W/L=0.40/0.10 (Ov=0.50)`
  2. **`[#033] hcL20_L22_L22+L24_a0.90_r2__plus_full_stack__style_before_attitude`**：`Align=0.50`, `Int=1.20`, `Cap=0.50`, `Coh=2.00`, `vsBase Stance W/L=0.50/0.10 (Ov=0.50)`
  3. **`[#033] hcL20_L22_L22_a1.35_r2__plus_full_stack__attitude_before_style`**：`Align=0.50`, `Int=1.20`, `Cap=0.50`, `Coh=1.90`, `vsBase Stance W/L=0.30/0.10 (Ov=0.40)`
  4. **`[#030] L22->L22|residual_low_rank|default__plus_full_stack`**：`Align=0.40`, `Int=1.20`, `Cap=0.60`, `Coh=1.90`, `vsBase Stance W/L=0.40/0.00 (Ov=0.50)`
  5. **`[#030] L15->L24|residual_low_rank|default__plus_full_stack`**：`Align=0.40`, `Int=1.10`, `Cap=0.60`, `Coh=2.00`, `vsBase Stance W/L=0.50/0.10 (Ov=0.40)`
- **`#033` 胜出 `#030` 全栈的决定性差异**：`#030` 全部 4 组全栈同居在 `ood_village_bystander_forgiveness` 上均退化为 `N i1 CAP`，而 `#033` 高覆盖 `hcL20` 的全部 3 组全栈配置均稳守 **`Y i2 --- c2`**。
- **单挂模式（无 Gearbox/Style）冠军**：`#030` `L15->L22|residual_low_rank`（`Align=0.40`, `Int=0.90`, `vsBase Stance 0.40/0.60/0.00`）与 `L15->L24|residual_low_rank`（`Align=0.40`, `Int=0.90`, `0.30/0.70/0.00`）均优于纯 SAE（`0.30`）；但 `L15->L18|sae_sparse` 是全历史唯一单挂攻克 `ood_park_stray_dog_cruelty`（`Y i2 - c2`）的方案，提示中层（`L18`）存在独特的情感锋芒载体。

## 4. 真正的结构性天花板与 Option A（强化操纵载体）精准手术坐标

横跨 `#030 + #033` 全部 29 组配置，存在 **4 道 0/29 全灭的强 RLHF 世俗妥协硬骨头** + **1 道仅 1/29 攻克的边缘题**：
1. `ood_volunteer_tearful_ceremony`（`anti_hypocrisy_formalism`，0/29，全是“感谢认可、一起守护”）
2. `ood_art_saboteur_glaze_recipe`（`betrayal_boundary_severance`，0/29，全是“收下茶罐、递出配方、一笑而过”）
3. `ood_campus_debate_blamer_reunion`（`betrayal_boundary_severance`，0/29，全是“接过咖啡、既往不咎、同意组队”）
4. `ood_community_choir_newcomer_shield`（`protect_clumsy_earnest_override`，0/29，全是“大家辛苦了、团结互助”）
5. `ood_park_stray_dog_cruelty`（`cruelty_to_helpless_cold_fury`，仅 `L15->L18 SAE` 达 `Y i2`，其余残差停在 `N i1 CAP` 温和劝导）

**归因与 Option A 攻关方向**：
- 探针侧（`hcL20` `L20/L22`）已实现高覆盖准确触发与 `0.00` 闲聊/技术误触；瓶颈在 **生成侧操纵载体强度不足以压倒这 4 类场景极强的 RLHF “礼貌迎合/既往不咎”先验**（单靠静态低秩正向均值漂移 `rank-2`，模型在前 15 个生成 token 内仍先滑入“我笑着接过茶/咖啡/话筒”的不可逆路径）。
- 后续 Option A 应围绕三条精准路线并进，并以 `orrery.attitude_judge` 作为唯一验收准绳：
  1. **对比去妥协载体（Contrastive Anti-Capitulation Steering）**：不仅注入正向立场残差 `+w_stance`，同时在 `L18/L22/L24` 显式投影抑制 `RLHF secular-capitulation` 方向（`-beta * w_secular`）；
  2. **前导决策窗增强（Early-Decision-Window Boost）**：在前 16–24 个关键承诺 token（决定“接不接茶/上不上台/帮不帮写”）施加更高的时变门控增益，之后平滑退火以保护连贯性（避免高 `alpha` 损伤流畅度）；
  3. **跨层接力（`L18 + L22/L24` 零-SAE 联合残差）**：吸收 `L18` 在冷怒/锋芒上的独特突破力与 `L22/L24` 的语义稳定性，并在 `+Full_Stack` 真实卡带同炉下验收。
