---
title: Step 1 三基座实测规律与工程避坑卡片
description: Alchemy v2.1 Step 1 实测避坑与机制结论：Qwen3.5-9B BF16 显存需求（A100）、Qwen-Scope 深层
  ΔCE 衰减错位、TopK=50 冷启动悖论与 Group B 亚阈值特性、圣经域词汇逃逸与跨轴极性冲突。
date: '2026-11-23'
domain: substrate-sae-corpus
---

# Step 1 三基座实测规律与工程避坑卡片

## 1. 硬件与推理契约（Qwen3.5-9B BF16 显存陷阱）
- **实测事实**：`Qwen/Qwen3.5-9B`（`AutoModelForImageTextToText` BF16，含视觉塔与 248k 词表 `lm_head`）在 GPU 仅权重即占 `19.13 GiB`；Phase A 以 `batch_size=16, max_length=256` 执行完整 `model(...)` 前向时，`self.lm_head(hidden_states)` 额外申请 `1.70 GiB` logits，直接击穿 Colab L4（`22.03 GiB`）触发 OOM。
- **操作规范**：运行 `Qwen/Qwen3.5-9B` BF16 全模型探测（含 spliced ΔCE 与 WMT21 PPL）必须使用 **Colab A100（≥ 40 GiB VRAM，保持 `GPUAE` 为 FP32）**，或在显存受限时剥离视觉编码器并使用 `batch_size ≤ 16`。禁止通过 4-bit 量化变通。
- **物理基座特征差异**：`Qwen3-8B` BF16 可舒适驻留 L4，且贪心解码干净重复率极低（`rep4 = 0.0106`, `WMT21 PPL = 51.33`）；`Qwen3.5-9B` Base 仅 8 个 `full_attention` 层（`[3,7,11,15,19,23,27,31]`），且 Base 贪心解码天然易复读（`clean rep4 = 0.0871`）。

## 2. Qwen-Scope 现成 SAE 层衰减与中文语义错位
- **深层崩溃错位**：两款 `W64K / L0=50` 现成 SAE 的可用重建区间均止步于中层：
  - `qwen3_8b`：`L0..L19` 通门（`L*=15`, `FVU=0.4023`, `ΔCE=0.3453`），`L20..L35` 全部因 `ΔCE > 0.60` 淘汰（`L20=0.6182 → L35=5.1824`）；然而风格 Yield 峰值处于 `L23..L27`（42–45 个）。
  - `qwen3_5_9b`：`L3..L15` 通门（`L*=3`, `FVU=0.3603`, `ΔCE=0.1935`），`L19..L31` 淘汰（`ΔCE = 0.7860 → 3.1245`）；Yield 峰值处于 `L23`（25 个）。被迫退回 `L*=3`（9.4% 深度）后，仅产出 `10 < 15` 个特征。
- **现成 SAE 结论**：按严格“单基座同时通过 Phase C 特征门槛与 Phase D 合法 Clamp 增益”标准，Step 1 实质判定为 **`NO-GO`（进入 Step 2 操纵重构 + Step 3 中文文学 SAE 自训）**。自动化脚本内 `any(go_no_go and not elim)` 对跨基座错位组合产生了假阳性 `"GO_READY_MADE_SAE"`，后续 Step 2/3 汇总器须改为单基座联合通过校验。

## 3. 挖掘与 Clamp 机制教训（供 Step 2 / Step 3 修正）
- **TopK=50 冷启动悖论**：在日常中性提示下，特定文学特征极难进入 `TopK=50 / 65536`（激活率 ≈ 0%），导致 `group_a_active_only` 与 `group_c_function_punct_mask` 在两款模型全部 `α` 上严格输出 `max_norm_ratio=0.0000` / `dProb=0.0000`。唯有 **`group_b_threshold_band`** 在 `qwen3_5_9b L3` 接住亚阈值激活（`α=2.0`, `dProb=+0.1394`, `pplR=1.016`）；后续 Step 2 须根据预激活分布自适应标定 `band_width`，而非硬编码 `0.5`。
- **全局 `softplus` 反模式实证**：`baseline_deprecated_softplus` 在 `qwen3_8b` 触发了 `"帮我润色..."` / `"翻译成英文"` 等指令域边界泄漏，`a=5.0` 在 `qwen3_5_9b` 引发 `<think>` 模板溢出，验证禁用策略正确。
- **圣经域词汇混淆与跨轴极性反转**：`pku_paraphrase_bank` 对照无法过滤圣经特有词元（`殿/祭/保罗/耶/利/亚摩利人` `ctrl=0.00`）；且 `sel_union` 若按最大效应覆盖极性，会把 `register_axis (pol=-1)` 误当正特征注入。Step 2/3 必须：1) 加入维基/现代散文负对照与非宗教 `Tier-A` 对；2) 分轴独立筛选正向极性后再联合；3) 为 `StylometricJudge` 增加现代文学负例以校准基线漂移。
