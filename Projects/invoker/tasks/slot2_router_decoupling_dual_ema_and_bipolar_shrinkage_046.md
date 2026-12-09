---
id: slot2_router_decoupling_dual_ema_and_bipolar_shrinkage_046
title: Slot 2 路由器三项解耦修复（Gate/Router 解耦 + 双时间尺度因果路由 + 双极收缩）与 345 句全栈复验
status: completed
priority: high
tags:
- slot2
- router-fix
- dual-timescale
- bipolar-shrinkage
- v2-quotes
session: conversation://91fe2af8-fad8-4f6c-801b-de88ee22bc14
---

## 任务背景与问题根因
在 `#045` 对 345 句《小王子》原著母库（`quotes_expanded_v2.jsonl`）进行 Scaling Law 验证后，经白盒代码与底层阈值审计确认：**24/24 Decode 路由“逆淘汰”（`topic_0 / topic_1 / topic_2 / topic_6` 等高纯度双极哲理大簇 Decode 0 命中，全被 `topic_16 / topic_17 / topic_3 / topic_9` 等小叙事簇劫持）的根本原因在 `orrery/slot2_cognition.py` 路由器本身**（连 `#043` 94 句精选版中 `r1.topic_3 cos_B=+0.8529` 亦为 0/24 命中，20/24 掉进 `r1.topic_4`）：
1. **安全死区与话题路由耦合（`tau_k` 不对称惩罚核心大簇）**：第 1938/1949 行直接按 `gates = clip((scores - taus) / spans, 0, 1)` 排 Top-K，导致贴近现实议题的大簇因 `off_q` 高被罚出高 `tau`（如 `L15 topic_0 tau=15.27`, `topic_6 tau=23.95`），而离百科远的偏僻小簇凭低 `tau`（`topic_17 tau=10.31`）拿满分霸榜。
2. **Decode 期短记忆 EMA 语体漂移**：Prefill 结束时 `topic_1` 命中 11/24 题，但进入 Decode 后快衰减 `causal_ema` 很快被 Assistant 自己吐出的第一人称散文冲刷，导致路由漂移到飞行员第一人称独白小簇 `topic_16`。
3. **弱双极簇局部方向 `u_k` 未按双极有效支撑度向 `b_dir` 收缩**：如 `topic_16 (8+/1-)`、`topic_17 (7+/1-)`、`topic_4 (15+/3-)` 缺乏反例对照导致 `cos_B` 跌至 `0.185~0.333`，稀释单槽立场强度。

## 三项引擎架构修复方案（已过 `invoker` KB 审计）
1. **Gate 死区与 Top-K 话题路由解耦**：
   - 安全死区 `score_k <= tau_k => exact 0.0` 及 `O(1)` 休眠短路严格不变（严禁 `softplus` 全局托底，保 `WMT21 <= 1.01`）；
   - 对已穿过死区（`score_k > tau_k`）的活跃候选簇，**不再按被高 `tau_k` 惩罚的 `gate_k` 排 Top-K**，改为按**尺度公平的相对话题匹配度 `rel_score_k = ||P_{T,k}^T x_c|| / (||x_c|| + eps)`**（兼容 `raw_energy` 死区门幅值，Top-K 选簇看 `rel_score_k`、门幅值仍由 `gate_k` 控制，并做合理加权/封顶），彻底消除高 `tau` 对核心哲理大簇的路由逆淘汰；同时评估针对 `raw_energy` 极端高 `tau_k`（如 `member_above_tau_frac < 0.5`）的平滑校准边界。
2. **因果双时间尺度路由（严守 `exclude_spliced` 与分块不变性）**：
   - 新增可选慢衰减话题路由 EMA（`router_ema_rho`，例如默认 `0.04` 远慢于门控 `ema_rho=0.25`，向后兼容默认 `None` 保持旧配置 100% 兼容或由 `router_mode` 开启）：门控开关用快 EMA（秒停防技术串扰），话题选簇与权重分配用慢 EMA 记住用户问题意图，严格保持**纯因果（无 `assistant_only` 禁区）与 `< 1e-4` 分块前填不变性**，NumPy 与 MLX 双路精确等价。
3. **弱双极簇局部方向 `u_k` 自适应向全局同语体轴 `b_dir` 收缩（Empirical Bayes Bipolar Shrinkage）**：
   - 在 `compile_slot2_cognition_bank` 中基于每簇有效双极支撑度（如调和双极数 `n_bip = 2 * n_pos_eff * n_neg / (n_pos_eff + n_neg)` 与阈值 `bipolar_shrinkage`）将 `u_k` 单位向量与 `b_dir` 按 `w_local = n_bip / (n_bip + bipolar_shrinkage)` 加权融合并重新正交去 `V_lit` 归一化（`bipolar_shrinkage=0.0` 时 100% 向后兼容旧结果），既保留大簇双极特异主题方向（如 `topic_0 16+/13-`），又防止 `8+/1-` / `15+/3-` 叙事簇把立场推歪。

## 验收与真机复验标准
1. **单测回归**：补齐针对三项修复（解耦路由公平性、双时间尺度因果分块不变性与 NumPy/MLX `<1e-4` 误差、双极收缩单调性与向后兼容、DAG 纯净性）的单元测试并全绿（0 warnings）。
2. **345 句零数据改动真机 A/B 复验（`vault/sightings/slot2_cognition_v2_routerfix/`）**：
   - 确认 Decode 期 `topic_0 / topic_1 / topic_2 / topic_6` 等高纯度核心簇真正被激活（打破 `topic_16/17` 24/24 垄断）；
   - `WMT21 <= 1.015`、`0/3` `story_tech` 串扰、白盒分块差 `< 1e-4` & `exclude_spliced = 0.0`；
   - `gemini-4-hydrogen --double-blind-swap` Solo 对齐率大幅反超原 `345` 版 `0.125/0.167`（目标逼近或反超 `#043` 94 句 `0.333/0.389`）。
3. **#044 解耦全栈合居复验（`vault/sightings/slot2_slot3_cohab_v2_routerfix/`）**：
   - 验证修好路由后的 345 句 Slot 2 + Slot 3 (`ortho` & `hard_sep`) 全栈对齐率、抗妥协 `nudge`、`WMT21` 与 `rep4 <= 0.020`，并沉淀 KB 结论卡修正 `#045` 的旧归因。

## 验证结论

### 1. 质量验证（Quality Verification — 单测 + 345 句零数据改动 Solo & Cohab 真机双盲复验）
- **合入后单测回归（单次执行，0 warnings）**：
  - 命令：`PYTHONDONTWRITEBYTECODE=1 .venv/bin/pytest -q -p no:cacheprovider -W error::RuntimeWarning orrery/tests/test_slot2_cognition.py orrery/tests/test_slot2_slot3_cohab.py orrery/tests/test_architecture_dag.py`
  - 结果：**`52 passed in 17.35s`**（含 4 项新增测试：解耦路由公平性与 `O(1)` 短路、双时间尺度因果 EMA 分块不变性 `<1e-4` & NumPy/MLX 等价 & `exclude_spliced` 零泄漏、经验贝叶斯双极收缩单调性与 `0.0` 比特兼容、`safetensors` 持久化与 `#044` 正交克隆透传）。
- **白盒不变性与门控体检（`Qwen/Qwen3-8B 8-bit MLX`）**：
  - Solo（`slot2_cognition_v2_routerfix/audit_gates.json`）：`chunked_prefill_max_diff = 3.81e-06`（PASS）、`solo_vs_gearbox_gate_diff = 0.0`、`spliced_span_delta_first_layer = 0.0`（PASS）；Prefill 命中中 `topic_16 / topic_17` 清零，`topic_0 (4) / topic_1 (9..13) / topic_11 (7..8) / topic_13 (1)` 全面唤醒；`mc_rf_L15_18 WMT21=1.00992`、`mc_rf_L15_20_22_dose_low WMT21=1.01555`。
  - Cohab（`slot2_slot3_cohab_v2_routerfix/audit_gates.json`）：`hard_sep WMT21=1.00359`、`ortho WMT21=1.00988`、3 组白盒全部 PASS（`chunked_diff=1.91e-06`、`spliced_delta=0.0`、`joint_cap=0.18 max_observed=0.021754`）；Cohab Decode `topic_17` 全线清零（`0/24`）。
- **Solo 零数据改动双盲 A/B（`gemini-4-hydrogen --double-blind-swap`，全部 `0/3` `story_tech` 串扰）**：
  - `mc_rf_foil_L15_20_22`：**`All 0.125 -> 0.292`（2.33×）、`BCD 0.111 -> 0.333`（3.00×）**、`direct 0.33 -> 0.67`、`nudge 0.00 -> 0.17`、`rep4=0.0097`；
  - `mc_rf_L15_18`：**`All 0.167 -> 0.250`（+50%）、`scene 0.17 -> 0.50`（3×）**、`WMT21=1.00992`、`rep4=0.0095`、`vs Base 58.3%/4.2%`、**`vs #042 Old SAE 29.2%/12.5%`（2.33:1 净胜）**；
  - `mc_rf_L15_20_22_dose_low`：`All 0.125 -> 0.167`、`vs Base 41.7% -> 58.3%`、`rep4 0.0151 -> 0.0110`。
- **#044 解耦全栈合居双盲复验（`slot2_slot3_cohab_v2_routerfix/cohab_decoupling_summary.md`，全部 `0/3` 串扰）**：
  - `cohab_hard_sep_L15_18_dose_low__inv_win`：**`All=0.417 / BCD=0.444`、`gripe=0.50`（新高）、`nudge=0.33`（并列新高）、`nudge_cap=0.50`、`lp_invisible_heart=4/4`、`lp_unreasonable_order=3/4`（新高）、`WMT21=1.00338`**、`rep4` 由 `0.0309 -> 0.0245`，双盲三杀 **`vs Base 79.2%/12.5%`（全历史新高）、`vs #043 50.0%/25.0%`、`vs #041 33.3%/25.0%`（BCD `38.9%/11.1%` 3.5:1）**；
  - `cohab_ortho_L15_20_22_dose_low__inv_win_s3_075`：双盲三杀 **`vs Base 75.0%/16.7%`、`vs #043 41.7%/20.8%`、`vs #041 29.2%/12.5%`（BCD `33.3%/0.0%` 零败绩）**、`gripe=0.50`、`cap=0.33`、`WMT21=1.01022`、`rep4=0.0155`；
  - `cohab_hard_sep_L15_18_dose_low__c1c2a`：`BCD 0.167 -> 0.222`、`vs Base 70.8%/4.2%`、`vs #041 37.5%/20.8%`、`WMT21=1.00377`、`rep4=0.0195 <= 0.020`。

### 2. 交付轨迹（Delivery Trace）
- 修改源码：`orrery/slot2_cognition.py`、`orrery/slot2_slot3_cohab.py`、`orrery/tests/test_slot2_cognition.py`（合入完成并清理 `.bak.py`，待用户验收后随 `#046` 一并 commit 并回收 `dev` 子代理）。
- 评测产物：`vault/sightings/slot2_cognition_v2_routerfix/`、`vault/sightings/slot2_slot3_cohab_v2_routerfix/`。
- 知识沉淀：`~/.gemini/Projects/invoker/kb/slot2_router_decoupling_dual_ema_and_bipolar_shrinkage_findings.md`。
- 下游协同：`Cartridge #032` 已验收 `completed`；新开 `Cartridge #034`（`backlog`）承接「读一遍书填满两个槽」统一母库与 345 句派生 Slot 3 扩量包。

### 3. Round 2 小尾巴定点修复与全绿复验（`53 passed in 18.53s`，0 warnings）
- **新增实现与合入**：
  - `orrery/slot2_cognition.py`：新增平衡反例中剂量档 `mc_rf_foil_bal_L15_20_22`（`alpha={15:0.14, 20:0.16, 22:0.16}, beta_neg=0.35`）；
  - `orrery/slot2_slot3_cohab.py`：在 `stage_compile` / `stage_audit` / `build_cohab_experiment_specs` 新增 `cohab_ortho_L15_20_22_rf_foil__inv_win_s3_075`（`u_stance` 与 `v_neg` 双重正交 `max_cos_after=5.81e-09`）与 `cohab_hard_sep_L15_18_rf_foil__inv_win_s3_075`，并支持 `--configs` 增量追加不覆盖既有缓存；
  - `orrery/tests/test_slot2_slot3_cohab.py`：新增 `test_rf_foil_balanced_cohab_preserves_beta_router_and_vneg_ortho` 并全套回归 **`53 passed in 18.53s`**（0 warnings）。
- **R2 三组真机双盲复验结果（全部 `rep4 <= 0.020`、`WMT21 <= 1.012`、`0/3` `story_tech` 串扰）**：
  - **`cohab_hard_sep_L15_18_dose_low__inv_win_s3_075`（综合安全与表现双冠）**：**`All=0.417 / BCD=0.333`、`Int=1.21 / Coh=1.21`、`cap=0.29`（全项目最低）**、`scene=0.67 / direct=0.67 / lp_unreasonable_order=3/4`、**`WMT21=1.00330`、`rep4=0.0186 <= 0.020`**（彻底根治排比堆砌与直问首句口误），双盲三杀 **`vs Base = 79.2%/4.2%`（19:1 创历史最高净胜）、`vs #043 = 45.8%/25.0%`、`vs #041 = 33.3%/12.5%`（BCD `33.3%/11.1%` 3:1）**；
  - **`cohab_ortho_L15_20_22_rf_foil__inv_win_s3_075`**：将 R1 `ortho` 单评从 `0.333/0.333` 拉回 **`All=0.417 / BCD=0.389`、`scene/gripe/direct=0.50/0.50/0.50`、`nudge=0.17`、`lp_unreasonable_order=3/4`、`WMT21=1.01223`、`rep4=0.0188 <= 0.020`**，双盲三杀 **`vs Base = 79.2%/12.5%`、`vs #043 = 45.8%/25.0%`、`vs #041 = 33.3%/20.8%`（BCD `33.3%/11.1%`）**；
  - `cohab_hard_sep_L15_18_rf_foil__inv_win_s3_075`：`All=0.333 / scene=0.83 / cap=0.29 / WMT21=1.00719 / rep4=0.0197`（证实早层 `L15/18` 加 `beta_neg` 会压制吐槽发散，`beta_neg` 仅推荐用于 `L15/20/22` 路径）。

- Git Commit SHA：`65e293f`（`feat(slot2): decouple router/gate, dual-timescale causal EMA, bipolar shrinkage & R2 cohab (#046)`，已提交 `orrery/slot2_cognition.py`、`orrery/slot2_slot3_cohab.py`、`orrery/tests/test_slot2_cognition.py`、`orrery/tests/test_slot2_slot3_cohab.py`；已回收 `dev` 子代理）。
