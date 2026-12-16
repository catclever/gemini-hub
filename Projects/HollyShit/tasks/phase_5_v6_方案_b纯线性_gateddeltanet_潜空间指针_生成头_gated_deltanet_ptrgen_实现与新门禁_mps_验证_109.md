---
id: phase_5_v6_方案_b纯线性_gateddeltanet_潜空间指针_生成头_gated_deltanet_ptrgen_实现与新门禁_mps_验证_109
title: Phase 5 v6 方案 B：纯线性 GatedDeltaNet 潜空间指针-生成头 (gated_deltanet_ptrgen) 实现与新门禁
  MPS 验证
status: completed
priority: medium
tags: []
session: conversation://65b02f14-c057-4f1a-b740-e0ebab41e207
---

# Phase 5 v6 方案 B：纯线性 GatedDeltaNet 潜空间指针-生成头 (gated_deltanet_ptrgen) 实现与新门禁 MPS 验证

## 任务目标与背景
基于 `#107` 方案 A 探针实证（`#098` 在 `alpha<=0.85 tmpl` 下数值命中归 0~3.3%，仅 `alpha≈1.0 + correct_only` 达 93.3% 数值/92.1% 实体字召回），在纯线性 `GatedDeltaNet`（0% Transformer self-attention）右脑上实现 **方案 B：潜空间指针-生成头 (`gated_deltanet_ptrgen`)**，并在修复后的 `#107` 新评测套件（重设 Gate 2A + Gate 5 改写门 + B0/B1/B2 零参数基线 + 3 种子 bootstrap 95% CI + 闭环 `n>=32`）上与 `gated_deltanet_pure` 基线做 Mac MPS 同预算对照：

1. **核心模块 `LatentPromptPointerHeadV6`（严守 `#039`/`#040`）**：
   - 仅读取 Turn-Start 只读 `[prompt_beats]`（严禁模型自生成拍入池 `#039`），候选槽零 `pos_emb`（`#040` 置换不变），多头 `0.5*mean + 0.5*amax` 聚合 + 长度不变空槽 `sink_logit + 0.5*log(n_valid)`；
   - 严格按 `#040` 雅可比规则：先对 `u_soft` 单位归一化得到 `u_soft_unit`，再做 Straight-Through Top-1 替换得到 `u_copy_unit`（前向精确 `alpha=1.0` 复刻，反向稠密梯度）；
   - `<think>` 阶段维护 `visited_prompt_mask`（排除已访问事实拍），使多跳 `<think>` 具备内容寻址逐跳接力归纳偏置。

2. **指针-生成门控 $\pi \in [0,1]$ 与通用余弦自监督**：
   - 由 `ptr_gate_head` 输出 `logit_pi`，在单位球面上融合 `u_copy_unit` 与流匹配生成 `u_gen_unit`；
   - 通用无任务标签自监督：按 `max_j cos(prompt_u_j, u_target)` 判定拷贝监督（`>= 0.80` 监督指针 CE 与 `pi->1`，`< 0.72` 监督 `pi->0` 走流匹配改写/生成，防止 Gate 5 改写退化为盲抄）；流匹配头全量保持训练不萎缩。

3. **保持清晰线性主干 + 指针缩窄 `A_active`**：
   - 保留 R1 清晰单向 `GatedDeltaNet` 与隔离 `prompt_u`（不引入 R2 的双向混叠），保留 `r_prev_prompt` 状态回灌与 `build_clause_intact_knowledge_pool`；
   - 闭环解码时用指针选中拍作为先验缩窄 `A_active`（趋近 `correct_only`）。

相关 KB：`kb/phase5_v6_eval_fix_and_left_brain_tolerance_probe_107.md`、`kb/phase5_v6_gate_validity_zero_param_baselines_105.md`、`kb/graveyard/lookback_pos_emb_shortcut_and_st_jacobian_trap.md`。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量验证（双轨实证）
- **合并后规范单元测试（单次执行）**：`.venv/bin/python -m unittest -v tests/test_phase5_v6_reasoning_deltanet.py` → `Ran 12 tests in 11.547s — OK` (`12/12 PASS`)。
- **Mac MPS 3 种子新门禁对照（`task-1261`, `1h25m54s`, exit 0, `steps=700`, `seeds=[42,43,44]`, `closed_loop_per_family=32`）**：
  - `gated_deltanet_pure` (17.14M): Primary `79.6% [75.7, 83.6]` | G1 `88.2%` (`cos_wht=0.582`), G2A `49.3%`, G2B `100.0%`, G5 `89.6%` (`cos_wht=0.579`) | 闭环 G1 Hit `6.2% [2.1, 11.5]` | Selector `top1=66.6%, A_cov=78.8%`。
  - `gated_deltanet_ptrgen` (18.15M, **0% Transformer self-attention**): Primary `76.9% [72.5, 80.8]` (`tie`) | G1 `77.8%` (`cos_wht=0.623`), G2A `51.4%`, G2B `99.3%`, G5 `79.9%` (`cos_wht=0.561`) | 闭环 G1 Hit `7.3% [2.1, 12.5]` | Selector `top1=77.5%, top6=99.3%, A_cov=95.3%` | `loss_ptr=0.0026`, `pi(G1=0.221, G5=0.059)`。
  - 零参数基线对照：B0 G2A=`62.5%` / G5 `cos_wht=0.718`；B1 G2A=`72.9%`。
- **关键根因定位**：
  1. `prompt_beats`（整句 17t）与 `ans_beats`（微拍 `<=12t`）粒度错位导致 Gate 1 微拍 `cos < 0.72`、`ptr_pi` 被压至 `0.221`，未触发 `copy_snap_threshold=0.80`；
  2. `LatentPromptPointerHeadV6` 全用 `1024 -> 256` 学习型投影打分，未接入冻结 1024-D 原空间保距内积 `cos(u_cur, prompt_u_j)`，导致在 40 训练实体上丢失未见实体多跳匹配（51.4% 落后零参数 B1 72.9%）。
- **知识库沉淀**：`kb/phase5_v6_scheme_b_ptrgen_ablation_109.md`。

### 2. 交付跟踪
- 本地已更新文件（未 commit）：
  - `model/phase5_v6_reasoning_deltanet.py`
  - `experiments/phase5_v6_reasoning/verify_reasoning_ablation.py`
  - `tests/test_phase5_v6_reasoning_deltanet.py`
  - `experiments/phase5_v6_reasoning/results/r3_ptrgen_ablation_109/phase5_v6_reasoning_ablation_report.{md,json}`

## Round 2 精准修法复测结论 (`#109b`, 2026-12-16)
- **合并后单测**：`.venv/bin/python -m unittest -v tests/test_phase5_v6_reasoning_deltanet.py` → `Ran 13 tests in 12.080s — OK` (`13/13 PASS`)。
- **Mac MPS 单种子快测（`seed=42`, `700 steps`, `16m15s`）**：
  - 记分板：`Primary=79.2% [72.9, 85.4]`, `G1=79.2%`, `G2A=52.1%`, `G2B=100.0%`, `G5=85.4%`, `G3 F1=1.000`, `Selector top1=70.6% / top6=99.9% / A_cov=93.2%`。
  - **核心质变（闭环 `#098` 解码 `<think>` 实证）**：
    - Gate 2A 8 条乱序未见实体 4 跳链首次完整跑通：`<think>` = **`微微信息调用总线Rel； | Rigel连向扶摇航天。 | 向扶航天连向索引Lya； | 状态Lyra为休态；`**；
    - Gate 1 / 2B `<think>` 首次精准吐出未见数字 `415`、`295`、`785`。
  - **剩余临门一脚根因**：`<answer>` 端 `ptr_pi` 仅 `0.026/0.044`（`macro` 盲取最后一个 `<think>` 干扰排除拍作 `u_anchor` 导致失配），且 `<think>` 训练用合成文本 vs 推理用指针原句存在分布错位。详见 `kb/phase5_v6_scheme_b_109b_multihop_breakthrough.md`。

## Round 3 交接修复复测与根因定位 (`#109c`, 2026-12-16)
- **合并后单测**：`.venv/bin/python -m unittest -v tests/test_phase5_v6_reasoning_deltanet.py` → `Ran 14 tests in 11.886s — OK` (`14/14 PASS`)。
- **Mac MPS 单种子复测（`seed=42`, `700 steps`, `16m36s`）**：
  - 训练损失显著下降：`loss_total=1.4998`, `loss_macro_flow=0.3153`, `loss_ptr=0.0187`, `loss_ptr_gate=0.0155`, 训练 `pi=0.316~0.512`；
  - 验证集：`Primary=73.6% [66.7, 81.2]`, `G1=77.1%`（闭环 Hit `3.1%`）, `G2A=45.8%`, `G2B=100.0%`, `G5=75.0%`, `Selector top1=79.3% / A_cov=95.0%`；`<think>` 依然精准输出 `295`、`415`、`785` 与 3-4 跳未见实体链；
  - **关键发现（过拟合捷径定位）**：训练 `loss_ptr_gate=0.0155`（`pi=0.51`）而未见验证集 `G1 ptr_pi` 只有 `0.048 / 0.025`，根因在于 `ptr_gate_head` 输入了 `cos(u_copy_unit, u_gen_prior)`——训练集上流先验背下了 40 个训练实体（`cos≈0.90`），未见验证集上流先验只达 `cos≈0.55`，导致门控把未见实体全部误判为不可拷贝而关门。

## Round 4 最终止损验证与封板结论 (`#109d`, 2026-12-16)
- **改动**：仅移除 `LatentPromptPointerHeadV6.ptr_gate_head` 中的 `cos(u_copy_unit, u_gen_prior)` 特征（`gate_in_dim: 2D+d_level+4 -> 2D+d_level+3`）。
- **单测**：`.venv/bin/python -m unittest -v tests/test_phase5_v6_reasoning_deltanet.py` → **`Ran 14 tests in 11.759s — OK`** (`14/14 PASS`)。
- **Mac MPS 单种子验证（`seed=42`, `700 steps`, `16m15s`）**：
  - `Primary = 73.6% [66.7, 80.6]` | `G1 = 77.1%` (`cos_wht=0.567`, 闭环 Hit `6.2%`), `G2A = 47.9%`, `G2B = 100.0%`, `G5 = 72.9%` (`cos_wht=0.574`) | `Selector top1=76.8%, top6=99.5%, A_cov=95.4%`。
  - `G1 ptr_pi (mac/mic)` 由 `0.048 / 0.025` 提升至 **`0.059 / 0.156`**（微拍 `6x`，但仍远低于 `0.80` 吸附门限；训练 `loss_ptr_gate=0.0162` 表明 512-D `q_state+r_prompt` 在 40 实体训练集上依然存在实体记忆过拟合）。
  - 闭环 `<think>` 保持精准（`确认为295`、3-4 跳未见实体链），Gate 2A `<answer>` 出现 `最终状态为休` / `最终状态为D状饱`（`force_zero_think` 为乱码），但整体未超越更简洁的 `gated_deltanet_pure` (`79.6%`)。
- **封板结论**：按既定止损规则结束 40 实体小合成集调参，待用户确认后关闭 `#109` 并提交存档。
