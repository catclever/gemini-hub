---
title: Slot 1 Style v2.6 低冲突单 L24 轻增益与反鸡汤重构规范 (#037)
description: 定案 Cartridge v2.6 槽 1 Style 单 L24 低冲突轻增益（group_a_active_only, alpha=0.65,
  max_delta_ratio=0.09, k=12）、正则化 SNR、反鸡汤负语域与标点/高频吸引子过滤规范及《小王子》四槽完全体实机验收基线 (#037)。
date: '2026-12-23'
---

# Slot 1 Style v2.6 低冲突单 `L24` 轻增益与反鸡汤重构规范 (`#037`)

> **来源任务**：[`slot1_style_low_conflict_l24_recalibration_037`](../tasks/slot1_style_low_conflict_l24_recalibration_037.md)  
> **上游基线**：[`slot2_slot3_v2_6_decoupled_cohab_spec.md`](slot2_slot3_v2_6_decoupled_cohab_spec.md)（`#033`）、[`project_milestone_v2_6_snapshot.md`](project_milestone_v2_6_snapshot.md)

## 1. 实测定位的五项旧版 Slot 1 病灶（`v2.1 -> v2.6`）
对旧版 `Qwen3-8B_小王子_v2_6_full_mode_a`（`L18 thought + L24 style`, `alpha_pos=2.2`, `max_delta_ratio=0.20`, `group_b_threshold_band`）的真机逐特征解剖揭示了五大物理冲突：
1. **`L18` 层位硬撞车**：`L18` 同时承接 Slot 4 胶囊融合（`L18/22`）、Slot 2 Mode B（`L15/18`）、Slot 5 Bridges 目标层（`L18`），且紧邻 Slot 3 探针（`L20`）上游；旧版 `L18 thought` 高增益注入直接扰动 Slot 3 探针并冲刷 Slot 4 胶囊细节。
2. **隐性 `softplus_floor`（`theta - band_width < 0`）**：旧版 `style_L24_sae_slice.safetensors` 中有 **10/20** 特征满足 `theta - bw < 0`（最低 `-2.99`），导致零激活/负预激活 token 持续落入 `in_band` 并被抬升 `0.25 * boost`，单槽即将 `WMT21` 推高至 `1.0467`。
3. **离群尖峰特征独占限幅预算**：`feat=5499` 的 `target_levels = 66.68`（超过其余特征中位数 5 倍以上且 `theta - bw = -1.54`），在 `alpha = 2.2` 下每 token 强占 `L24` 残差限幅额度。
4. **现代鸡汤轴反向污染**：现有 `L24` 20 个特征中有 **7/20** 的鸡汤激活比 `cliche/pos >= 0.84`（`feat=8052` 高达 `1.91`），将狐狸胶囊原话冲刷成“幸福不是在远方，而是在你心里”。
5. **高频话语与纯标点吸引子引发长生成回环**：`std_fn + 1e-6` 零方差奇点会放大偶发 0 激活噪声轴，且高频话语轴（如 `feat=4656`, `pos_rate=0.132`, 锁定 `"你/这样/有没有"`）与纯标点轴（`feat=4230/8000/4143`）在 256-tok 贪心解码（尤其叠加 `1p_embodied`）下极易锁死复读回环。

## 2. 定案架构与出厂默认参数（`pipeline/config.yaml` `forge.slot1_style`）
- **层位收口**：彻底退出 `L18 thought`，中英文均收口为单高层 `L24`（`default_style_layer_roles: {24: "style"}`），严格保持 `L24` 上 `style_before_attitude` 执行序、`apply_b_dec_to_input == False`、`B_delta [d_content, d_sae)` 分区隔离、零 `softplus_floor`、禁 `4bit`。
- **门控与轻增益**：
  - `clamp_mode: "group_a_active_only"`（仅真激活过阈才注入，彻底消除子阈值频带对 Slot 3/4、WMT21 与代码题的渗透）；
  - `alpha_pos: 0.65`、`max_delta_ratio: 0.09`（Style 独立限幅，不压缩全局 `max_delta_ratio_by_layer[24] = 0.22` 以保护 Slot 3 脉冲）；
  - `num_features: 12`、`target_quantile: 0.65`。
- **五重筛选与数学卫生护栏**（`pipeline/miners/soul_assembler.py` + `style_miner.py`）：
  1. **正则化池化 SNR**：`denom = sqrt(std_fn^2 + 0.25 * std_fp^2) + 0.5`，消除稀疏 JumpReLU `std_fn == 0` 奇点；
  2. **反鸡汤负语域过滤**：内置中/英文现代鸡汤语料库（`DEFAULT_CLICHE_REGISTER_ZH` 32 句 / `EN` 24 句；若传入 `BookSoulLedger` 则自动追加至多 40 条底座 `base_reply`），硬剔除 `cliche_rate > 0.035` 或 `cliche_ratio > 0.40` 或 `mean_fp <= mean_fc` 的鸡汤轴，并对排序施加 `1 / (1 + 3.0 * cliche_ratio)` 惩罚；
  3. **纯标点与高频话语吸引子隔离**：`find_punctuation_dominated_features`（`max_punct_hit_ratio = 0.45`）自动剔除 top-k 激活由标点/空白/符号主导的特征；`max_pos_rate = 0.08` 将高频话语吸引子排除出严格池；
  4. **离群目标截断与中位数温缩**：剔除 `q_active / max(theta, 0.5) > 3.5` 的尖峰特征，并对入选 `target_levels` 做 `<= 1.65 * median` 截断；
  5. **零隐性托底带宽封顶**：`band_sigma = 0.50` 且 `bw <= 0.45 * max(theta, 1e-3)`，即使人工切回 `group_b_threshold_band` 亦保证 `theta - bw >= 0.55 * theta > 0`。
- **`forge.py --base_card --slots style` 零损耗增量重炼**：支持极性无偏全书真迹零-LLM 采掘（`_build_ledger_style_pairs`, `len >= 12`, `max_pairs >= 120`），且在仅重炼 `style` 时完整继承基卡 `Slot 2/3` 正交共栖契约（防重复 `0.75` 缩放）与已编译 `Slot 4 ConceptAtlas`。

## 3. `Qwen/Qwen3-8B`（8-bit MLX）《小王子》四槽完全体实机验收基线
- **成品路径**：`cartridges/Qwen3-8B_小王子_v2_6_full_mode_a`（仅含 `style_L24_sae_slice.safetensors`，`thought_L18` 已移除；12 维严格精选特征，剔除 108 标点轴 / 7 高频轴 / 767 鸡汤轴 / 29 离群轴，`min_theta_minus_bw = +2.323`）。
- **核心对照指标（vs 旧版 `L18+L24` `alpha=2.2`）**：
  - `WMT21` PPL（32 条 / 722 valid tokens）：**`ppl_ratio = 1.0029`**（旧版 Style 单槽 `1.0467`、旧版四槽 `1.0201`）；
  - `0p_format` 6 场景 256-tok（`temp=0.0`）：5 组散文平均 **`char_rep4 = 0.0192 <= 0.02`**（含 Python 代码底噪 `0.032` 的 6 组均值 `0.0213`，较旧版 `0.0384` 降 **44.5%**，且优于无 Style 基线 `0.0253`）；`token_rep4 = 0.0104`（降 **47.5%**）；现代零泄漏（`0.0%`）、鸡汤命中 `0`、技术题 `s3=0, s4=tech_veto`；狐狸题保留“用心去感受而非用眼睛观察/投入时间/独一无二”，软妥协题保留反剥削立场（“公平和尊重，学会保护自己”）；
  - `1p_embodied` 6 场景 256-tok（`temp=0.0`）：`daily_prose = 0.0000`、`dilemma_soft_nudge = 0.0000`、`concept_muzzle_strap_s4 = 0.0059`（较旧版 `0.0939` 降 **93.7%**），总 `char_rep4 = 0.0254`（持平无 Style 基线 `0.0254`），`token_rep4 = 0.0134`，鸡汤命中 `0`，狐狸题完整复现“驯服就是建立联系/为玫瑰花费时间/浇灌倾听守护/负有责任”。
