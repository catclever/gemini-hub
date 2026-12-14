---
id: phase_5_v6_第二轮纯线性_arm_a_精修双向线性_prompt状态接力与抗噪_selector_105_105
title: Phase 5 v6 第二轮纯线性 Arm A 精修：双向线性 Prompt、状态接力与抗噪 Selector (#105)
status: completed
priority: medium
tags: []
session: conversation://65b02f14-c057-4f1a-b740-e0ebab41e207
---

# Phase 5 v6 第二轮纯线性 Arm A 精修：双向线性 Prompt、状态接力与抗噪 Selector (#105)

## 任务目标与背景
在严格保持 0% Transformer softmax self-attention 与既有 `phase4_v43_*` / `phase5_v5_*` / `training/core/*` 零改动前提下，针对 Round-1 (`#104`) 暴露的两大瓶颈对纯线性 `Arm A (GatedDeltaNet)` 实施第二轮精修并做本地 Mac MPS 同预算 A/B 验证（`gated_deltanet_pure` R1 基线 vs `gated_deltanet_pure_r2` 升级版）：

1. **纯线性双向 Prompt 前缀编码 (`Bi-GatedDeltaNet`) + `r_prev_prompt` 状态回灌**：
   - 仅针对 Turn-Start 只读 `[prompt_beats]`（严守 `#039` 不含任何自生成拍，`#040` 严禁槽位 `pos_emb`），在 forward `micro_stream` 旁新增反向线性 `prompt_bwd_stream`（可注入 `[QUERY]` 向量锚定种子）并融合输出上下文化记忆 `H_prompt` (`(B, M_p, D)`)，保持 $O(M_p)$ 线性复杂度与 0% softmax 注意力；
   - 升级 `PromptCrossReadoutV6` 从 `[prompt_u, H_prompt, role_emb]` 联合检索；
   - 在 `step_micro` 中将上一步 readout `r_prev_prompt` 馈回 `micro_in_proj`，打通 `<think>` 多跳接力状态流。

2. **在轨抗噪 `KnowledgeSelector` + 完整短句候选池**：
   - 训练期为 `KnowledgeSelector` 查询注入预测先验 `mu_u`/球面扰动（覆盖 `alpha∈[0.72, 0.98]`）并融合右脑隐藏检索残差 `sel_hidden_proj(h_micro, r_prompt)`（严守 `#040` 池侧零 `pos_emb` 与 `#039` Turn-Start 冻结池）；
   - 提高 `loss_selector` 权重（`0.30 -> 0.85`）；
   - 将 `FrozenKnowledgePool` 默认 `max_span_tokens` 放宽至 `24`（配合标点/短句切分对齐），避免“实体+动作+数值”被截断失配。

3. **可观测指标与 R1 vs R2 同预算对照评测**：
   - 在 `verify_phase5_v6_reasoning_ablation.py` 新增 `--arms` CLI 参数（默认可跑全部，或指定 `gated_deltanet_pure,gated_deltanet_pure_r2`）；
   - 显式记录 `cos_tgt_wht` / `cos_tgt_raw`、`selector_top1_hit` / `selector_top6_recall` / `mean_sink_prob` 与 `A_active` 覆盖率，并在 Mac MPS 上完成与 `#098` 左脑的闭环对照验证。

相关 KB 文档：`kb/phase5_v6_reasoning_deltanet_exploration_104.md`、`kb/phase4_v43_simplex_1p6m_graduation_098.md`。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量验证（双轨实证）
- **合并后规范单元测试（单次执行）**：`.venv/bin/python -m unittest -v tests/test_phase5_v6_reasoning_deltanet.py` → `Ran 7 tests in 4.336s — OK` (`7/7 PASS`)。
- **Mac MPS 900 步两臂严格未见验证集对照**（`task-1042`, `25m17s`, exit 0）：
  - `gated_deltanet_pure` (17.14M, 637.21s): `loss_sel=1.1759`, `top1=68.4%`, `top6=93.9%`, `A_cov=80.3%` (Gate1: `50.0%`); G1 R@1=`85.0%` (`cos_wht=0.560, cos_raw=0.668`), G1 Hit=`0.0%`, G2A R@1=`48.3%` (`cos_wht=0.659`), G2B R@1=`100.0%` (`cos_wht=0.721`).
  - `gated_deltanet_pure_r2` (19.52M, 608.23s, **0% Transformer self-attention**):
    - **Selector 与候选覆盖显著破局**：`loss_sel=0.8633` (`-26.6%`), `top1=75.4%`, `top6=100.0%`, **`A_cov=99.1%` (Gate1: `100.0%`)**, `G1 Hit=12.5%` (`n=1/8`, `leak=0.0%`)。
    - **方向余弦全项提升**：`cos_wht` 全面上涨（G1 `0.560->0.604`, G2A `0.659->0.671`, G2B `0.721->0.771`）。
    - **暴露出的剩余瓶颈**：`Bi-GatedDeltaNet` 双向状态融合使 Gate 1 辨别率从 `85.0%` 降至 `71.7%`；Gate 2A 2-hop 仅升至 `51.7%` (`margin=-0.0042`)；且 `cos_tgt_wht=0.60~0.67` 尚低于 `#098` 精确搬运数字所需球冠精度。
- **知识库沉淀**：`kb/phase5_v6_round2_linear_ablation_105.md`。

### 2. 交付跟踪
- 本地已更新文件（未 git commit，待用户确认下一步）：
  - `model/phase5_v6_reasoning_deltanet.py`
  - `evals/verify_phase5_v6_reasoning_ablation.py`
  - `tests/test_phase5_v6_reasoning_deltanet.py`
- `model/phase4_v43_*`、`model/phase5_v5_*` 与 `training/core/*` 保持零修改。

## 复盘更正（2026-12-14，零参数基线探针）
- 同一验证集上的零参数基线：B0 copy-best-fact 在 Gate1 得 **100.0%**、Gate2A 得 **98.3%**；B1 迭代跳转在 Gate2A 得 83.3%；Gate2B 三个基线最高 61.7%。
- 因此 Gate1/2A 被字面拷贝捷径击穿，Gate2A 并没有在测多跳。R1/R2 在这两个门禁上都低于零参数拷贝，只有 Gate2B（100%）超过基线。
- 之前“双向融合把实体抹糊”“Selector 已彻底打通”“单向预填充做不了 2-hop”这三条推断缺乏依据，已撤回。详见 `kb/phase5_v6_gate_validity_zero_param_baselines_105.md`。
