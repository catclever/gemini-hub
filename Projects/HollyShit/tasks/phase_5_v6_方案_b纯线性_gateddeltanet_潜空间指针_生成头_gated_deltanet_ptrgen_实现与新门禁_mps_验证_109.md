---
id: phase_5_v6_方案_b纯线性_gateddeltanet_潜空间指针_生成头_gated_deltanet_ptrgen_实现与新门禁_mps_验证_109
title: Phase 5 v6 方案 B：纯线性 GatedDeltaNet 潜空间指针-生成头 (gated_deltanet_ptrgen) 实现与新门禁
  MPS 验证
status: in_review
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
