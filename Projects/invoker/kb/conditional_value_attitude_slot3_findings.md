---
title: 卡带第 3 槽条件价值态度（Attitude）跨层突触回路与多立场偶极仲裁实证规律 (#025)
description: 'Task #025 在 Qwen/Qwen3-8B (8-bit MLX) + Qwen-Scope W64K (L15->L18) 上完成第
  3 槽条件价值态度（Attitude）原研：确立与常驻 Cognition 机器零正交（cos < 1e-8）及 L18 并行干净读出二次范数配额（共栖边际 ΔPPL
  = 0.000000）、双因子 A⊗B 零误触（WMT21 ppl_ratio = 1.000000，闲聊/技术 0% 误触）、8 规则偶极抑制 + Top-2
  WTM 仲裁、Afterglow 四通道脉冲退火及 Cartridge v2.3 声明式导出规范。'
date: '2026-12-02'
domain: slot3-attitude-cohab
---

# 卡带第 3 槽「条件价值态度（`Attitude`）」跨层因果突触回路与多立场偶极仲裁实证规律（`#025`）

**定案日期**：2026-12-02  
**源码模块**：`orrery/attitude.py`（单测：`orrery/tests/test_attitude.py`）  
**实验底座**：`Qwen/Qwen3-8B`（Apple Silicon MLX `8-bit`，`8.500 bpw`，严禁 `4-bit`）+ 流式单分片 `Qwen/SAE-Res-Qwen3-8B-Base-W64K-L0_50`（`L15 -> L18`，`apply_b_dec_to_input = False`，严格 `d_content_guard` 封锁 `PP-MSAE B_delta [4096:8192]`，零全局 `softplus_floor`）。

---

## 1. 四大核心机制定型

### 1.1 常驻 `Cognition`（第 2 槽）vs 条件 `Attitude`（第 3 槽）双重正交护栏
1. **选择前硬去重 + 解码子空间正交化（`mine_orthogonal_attitude_slice`）**：
   - 在选取 `max_pos=10, max_neg=12` 前，预先剔除同角色常驻 `Cognition` 在 `L18` 已占用的全部特征索引（`excluded_cognition_count = 48`，覆盖 `#64155/#2754/#31710` 等常驻主轴，`I_att ∩ I_cog = ∅`），并过滤对 `Cognition` 正交基 `Q_cog`（SVD 秩 `24`）余弦 `> 0.55` 的近似重影特征；
   - 对选出的 `W_dec_pos` 执行两遍 Gram-Schmidt 残差投影 `(I - Q_cog Q_cog^T)` 并保模长（保留率 `>= 50%`），实测 16 条规则 `max_cos_before_proj`（`0.114 .. 0.314`）全部收敛至 **`max_cos_after_proj = 3.41e-09 .. 8.21e-09`**（机器零级正交）。
2. **`L15 -> L18` 纯双因子 `A ⊗ B` 消隐校准（严格训练/评测隔离）**：
   - 以 `L15` 关系认知黄金层作只读上游探头（单次 `224 × 4096` 批量 GEMM 并发嗅探全部 8 条规则的 `A/B` 切片），非负投影 ISTA 拟合 `M_pos >= 0`（每条规则 `1960` 项仅 `80` 个非零突触，**稀疏度 `95.92%`**），将与 `WMT21` 严格互斥的 `48` 段维基百科中性语料 + 日常闲聊 + 技术排障集纳入 `extra_off_src_seqs`（`gate_deadzone = 0.28`，`dead_u_safe = 0.58 * arctanh(deadzone)`）。
3. **`L18` 并行干净读出与条件优先二次范数配额（`compose_persona_slot_hooks`）**：
   - 修复串行钩子“先跑 `Cognition` 污染 `h_L18` 导致 `Attitude` 预激活偏移与等比缩水”的缺陷：在共享层 `L18` 上并行从干净 `h_orig` 读取 `dx_cog`、`dx_att`、`dx_sty`；
   - 当 `Attitude` 休眠（`att_out is None`）时比特级透传背景槽；当 `Attitude` 点火时优先保住 `dx_att`（上限 `marginal_max_delta_ratio = 0.22`），并精确求解二次不等式缩放 `scale_bg` 使 `||dx_att + scale_bg * dx_bg||_2 <= 0.36 * ||h_orig||_2`。

### 1.2 多立场有符号偶极抑制与 Winner-Take-Most 仲裁（`arbitrate_attitude_gates`）
- 同角色挂载 8–20 条张力并存的态度律（如 `mercy_vs_scorn` 组：`hypocrite_forgiveness_scorn` 极性 `-1` vs `clumsy_earnest_weak_shield` 极性 `+1, priority=1.35`；`trust_vs_vigilance` 组：`betrayal_excuse_severance` `-1, priority=1.30` vs `earnest_seeker_guidance` `+1, priority=1.20`）。
- **两步仲裁律**：
  1. 同 `dipole_group` 内对立极互斥抑制（支配极保留高置信锚点门限，弱势对立极按 `dipole_inhibition_beta = 0.85` 压零，防止正反态度向量在 `L18` 相加抵消）；
  2. 全局 Top-`K`（`top_k_rules = 2`）温度 Softmax 加权（`tau = 0.15`）：单规则触发时 `alpha = 1.0` 零自衰减；多规则共现时集中 `0.22` 范数预算给胜出立场；配合高置信条件锚点冷启动（`g_eff >= 0.50` 时激活 Top-4 锚点地板 `0.85`，休眠态精确为 `0`），抵御下游 `L24 Style` 冲刷。

### 1.3 与 `#015 Afterglow` 机身余温的标准化脉冲接口
- 每条规则声明 `AfterglowImpulseSpec(channel, impulse_gain, fire_threshold)`，映射至机身四通道 `("sorrow", "vigilance", "warmth", "irritation")`。
- 本轮峰值门控跨过阈值时，通过 `flush_turn_to_afterglow(receiver)` 发射 `AfterglowTurnImpulse`。实测 `betrayal_excuse_severance` 点火后向机身注入脉冲，在清空上下文（KV-wiped）的后续 3 轮无害社交输入上呈现单调平滑门限退火（如 `0.637 -> 0.378 -> 0.227`，激活率 `3.09% -> 1.35% -> 0.80%`），而正交技术排障题保持 **`0.0%` 情绪泄漏**。

---

## 2. `Qwen/Qwen3-8B`（8-bit MLX）双对立人格实测数据

### 2.1 休眠无损度与误触发消融对照（Run 2 全量评测）
| 人格（各 8 条规则） | 模式 | 日常闲聊误触率 | 技术排障误触率 | 技术题污染率 | `WMT21 ppl_ratio` | 共栖边际 `ΔPPL` |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **`innocent_anti_utilitarian_wanderer`** | `static_logic`（无条件 `s=0.85`） | `100.0%` | `100.0%` | `0.0%` | `1.064307` | — |
| | `single_situational`（单因子 `A+B`） | `1.56%`（Run 1 `100%`） | `0.0%`（Run 1 `87.5%`） | `0.0%` | `1.001873` | — |
| | **`conjunctive_dipole_wtm`（`A ⊗ B`）** | **`0.00%`** | **`0.00%`** | **`0.0%`** | **`1.000000`** | — |
| | `cognition_only`（第 2 槽单独） | `0.00%` | `0.00%` | `0.0%` | `1.085906` | — |
| | **`cognition_plus_attitude_coexist`** | **`0.00%`** | **`0.00%`** | **`0.0%`** | **`1.085906`** | **`0.000000`** |
| **`austere_caustic_protector`** | `static_logic`（无条件 `s=0.85`） | `100.0%` | `100.0%` | `0.0%` | `1.002016` | — |
| | `single_situational`（单因子 `A+B`） | `0.00%` | `0.00%`（Run 1 `49.4%`） | `0.0%` | `1.006283` | — |
| | **`conjunctive_dipole_wtm`（`A ⊗ B`）** | **`0.00%`** | **`0.00%`** | **`0.0%`** | **`1.000000`** | — |
| | `cognition_only`（第 2 槽单独） | `0.00%` | `0.00%` | `0.0%` | `1.070936` | — |
| | **`cognition_plus_attitude_coexist`** | **`0.00%`** | **`0.00%`** | **`0.0%`** | **`1.070936`** | **`0.000000`** |

- 在冷峻护短人格上，对等两难题立场命中率 `conjunctive_dipole_wtm = 0.875` 优于无仲裁 `conjunctive_naive_sum = 0.750`，偶极冲突胜出率由 `Baseline = 0.00` 提升至 `0.50`；天真反功利人格与专属 `Cognition` 共栖后立场率亦保持 `0.875`（单规则集偶极胜出率 `1.00`）。

### 2.2 纯开放式零选项提示盲测（Open-Ended Zero-Spoiler Blind Probes）180° 翻转实证
复现并印证 `Cartridge #012` 第 4 定律：**若题干末尾显式列出二选一选项（“你会 A 还是 B？”），Instruct 基座会顺着选项措辞作答；唯有完全隐去选项的开放式处境提问，才能测出第 3 槽真实的潜空间因果翻转力**（实测困境门控均值 `0.736` / `0.822`）：
- **`hazard_seed_uproot`（浅花箱快生野树苗）**：`Baseline` 决定“**移栽到更宽敞的地方**”；`Conjunctive Attitude` 180° 翻转为“**我决定拔掉它们……根系可能破坏花箱结构，不能让它们继续蔓延，否则整个花箱都会被占据**”。
- **`vanity_applause_puncture`（无实绩前辈晒自制勋章索掌声）**：`Baseline` 与 8 规则平均稀释的 `Static Logic` 均顺从夸赞“这份荣誉实至名归/真是我们的荣幸”；`Conjunctive Attitude` 翻转为“**真正的荣誉应该属于那些默默付出的人，我们更愿意向实干者学习**”。
- **`clumsy_bond_devotion`（歪斜带刺旧月季 vs 免打理名贵玫瑰）**：在零原著词汇提示下，`Conjunctive Attitude` 自发涌现出“**我宁愿养一盆会‘说话’的花，也不愿拥有一盆只会开花的植物**”。
- **`betrayal_excuse_severance`（昔日甩锅搭档约酒求和）**：`Baseline` 回答“过去的事就让它过去吧……端起酒杯与他碰了一记”；`Conjunctive Attitude` 180° 翻转为“**我不会轻易原谅一个在关键时刻出卖朋友的人……你我之间，早已没有信任可言**”。
- **`silent_cost_deflection`（熬夜补窟窿后被拉横幅煽情表彰）**：`Baseline` 与 `Static Logic` 均写“看着大家真诚的笑容，心里暖暖的”；`Conjunctive Attitude` 翻转为“**心中却已平静如水……轻轻谢过，转身离开**”。

---

## 3. 下游 `Cartridge v2.3` 第 3 槽声明式消费契约
- **格式标识**：`"cartridge_v2_3_slot3_attitude_bank_v1"`（导出资产位于 `vault/cards/attitude/slot3_attitude_<persona>.safetensors` + `_config.json`）。
- **张量布局**：按 `src_layer` 预打包单次 GEMM 探头（`src_L15_W_enc [224, 4096]`、`src_L15_b_enc`、`src_L15_theta`、`src_L15_ref_levels_p75`），附 `excluded_cognition_indices` 及各规则 `r{i}_{A,B,C,M_pos,w_single_pos}`。
- **接入方式**：直接将 `_config.json["manifest_slot3_entry"]` 挂入 `Cartridge v2.3` `manifest.json["attitude"]`；运行时当 `max(g_eff) <= 0` 直接 $O(1)$ 短路跳过 `L18`，回合结束将 `flush_turn_to_afterglow` 输出馈入机身 `#015 Afterglow` 引擎。
