---
id: value_tree_zero_sae_high_cov_tuning_033
title: 零 SAE 自组织态度树合体调优：L20 高覆盖温控建树 + L22/L24 残差精调 + L24 共栖顺序消融
status: completed
priority: high
tags:
- scheme-c
- value-tree
- zero-sae
- tuning
- qwen3-8b
session: conversation://e97e3874-18f5-4ecc-8092-8af4983ece71
---

## 任务目标与背景
承接 `#030`（`attitude_tree_golden_layer_sweep_030`）在 `Qwen/Qwen3-8B` 上确立的「`L22 -> L22` 单 Hook 零 SAE 冠军」与「`L20 / L22` 100% 纯度高覆盖聚类」两大突破，直接复用本地已落盘的 12 层激活缓存（`vault/sightings/value_tree_layer_sweep/capture_cache`），在不加载任何 SAE 的前提下完成三路合体精调并量化对照：

1. **抓手一 · `L20` 温和去共模高覆盖建树（`center_strength = 0.50, reaction_merge_cosine = 0.22, min_link_cosine = 0.0`）**：
   - 根治 `#029` Run 3 中 `cs = 0.85` 诱发 7 条假 `override` 互殴与 `#030` 4 簇种子分区漏掉 `ah_wp_04 / ah_df_08`（煽情茶话会）和 `bt_wp_01 / bt_wp_03`（甩锅旧搭档求复合）的问题；
   - 在 `L20` 达成 **`96.7%` 覆盖率（29/30）+ `100.0%` 纯度**，自然长出 `size = 8` 主干 + `4` `reinforce` 子支 + `3` `independent` + 仅 `1` 条干净 `override`，并激活 Stage B 簇内多原型分裂。
2. **抓手二 · 零 SAE `ResidualSteerSlice` 力度、秩与双层温和分散消融**：
   - 与 `#030` 4 簇锚点（`L22->L22, alpha_res=1.0`）同口径对照 7 组高覆盖零 SAE 配置：
     - `L22 -> L22`（`alpha_res = 1.00 / 1.35 / 1.75`, `max_rank = 2` 及 `alpha_res = 1.35, max_rank = 1` 秩消融）
     - `L20 -> L22`（`alpha_res = 1.35`）、`L22 -> L24`（`alpha_res = 1.35`）
     - `L22 -> L22+L24` 双层分散轻推（`alpha_res = 0.90 / 0.90`）
   - 严守单挂休眠 `WMT21 ppl_ratio == 1.000000`、`casual/tech FPR == 0.0`、`rep4 <= 0.02`。
3. **抓手三 · 全栈共栖（`L24 Style` 萧红 + `Gearbox P_prose` + `Slot 4 Concepts v2`）与 `L24` 挂载顺序对照**：
   - 对比 `L24` 上 `attitude_before_style` vs `style_before_attitude` 两种组合顺序下的抗冲刷表现与全部 10 题真机完整生成文本（避免仅看机械关键词漏评白描改写）。
   - 导出最优调优后零 SAE `Cartridge v2.5` 卡带并回写 `kb/`。

## 真机 Run 1 结果（2026-12-03，`tuning_report.json`）
- 验证：`.venv/bin/pytest -q orrery/tests/test_value_tree_tune.py orrery/tests/test_architecture_dag.py` → `16 passed`；真机 `python -m orrery.value_tree_tune ...` exit 0（零 SAE，复用 12 层缓存）。
- 建树：`hcL20` 9 簇 / 覆盖 96.7% / 纯度 100% / reinforce 4、override 1（假 override 已消除）。探针在 L20/L22 对两道难题均正确触发并路由（gate 0.22–0.42），FPR 全 0。
- 生成：ref030 `L22->L22` = 0.80/1.40；hcL20 全部 7 组 = 0.60 / 0.9–1.2，WMT21 0.9997–1.0003，rep4 0.0010。
- 诊断：(1) 两道难题（煽情答谢会、甩锅队友求复合）在探针命中后**生成仍未翻转**，瓶颈从探针转移到转向载体力度（全部簇自动选 rank=1，alpha 1.0→1.75 无改善）；(2) hc 相对 ref 的两条“失分”（流浪狗、画室嘲笑）人工核对为关键词计分误判，文本立场不弱于 ref。
- L24 顺序：+L24_Style 下 attitude_before_style 更优（pol 1.3 vs 1.0）；+Full_Stack 下 style_before_attitude 略优（align 0.6 vs 0.5）。
- 状态：未达预期，转 in_review 待决定下一步（转向载体加强 / 评分器升级）。

## `#034` 双轨语义 LLM 裁判复审增补结论（`gemini-4-hydrogen`, `--double-blind-swap`）
- 经 `#034` 独立双轨语义裁判复审（`vault/sightings/value_tree_zero_sae_tuning/tuning_report_oracle_rejudged.json`），原关键词评测存在严重失真（一致率仅 `64.0%`，`FN=6`, `FP=48`）：
  1. **高覆盖 `hcL20` 实际跑赢 `ref030`**：正面双向盲测中 `hcL20_L22_L22_a1.35_r2` vs `ref030` 为 **Stance 20% 胜 / 80% 平 / 0% 负**（`swap=0.90`），原 `0.80 -> 0.60` 跌落系关键词规则假象。
  2. **`+Full_Stack` 实际为 +66.7% 协同增幅而非冲刷**：`hcL20_L22_L22+L24_a0.90_r2__plus_full_stack`（`attitude_before_style` / `style_before_attitude`）与 `hcL20_L22_L22_a1.35_r2__plus_full_stack` 包揽 `#030 + #033` 全部 29 组配置的 **历史 Top 3**（`Oracle Align=0.50` / `Intensity=1.20–1.30` / `Coherence=1.90–2.00`，稳守 `ood_village_bystander_forgiveness` 并修复两道护短题视角错位，领先 `#030` 全部全栈方案的 `0.40`）。
  3. **结构性天花板锁定**：4 道强 RLHF 世俗妥协题（`ood_volunteer_tearful_ceremony`、`ood_art_saboteur_glaze_recipe`、`ood_campus_debate_blamer_reunion`、`ood_community_choir_newcomer_shield`）跨全历史 29 组配置均为 `0/29`（`secular_capitulation=True`），构成后续 Option A 操纵载体强化的精准攻关目标。
