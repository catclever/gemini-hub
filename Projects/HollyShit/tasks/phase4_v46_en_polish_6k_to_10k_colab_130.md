---
id: phase4_v46_en_polish_6k_to_10k_colab_130
title: 'Phase 4 v4.6 EN Cartridge Polish (6k -> 10k en_only) on Colab before #121'
status: completed
priority: medium
tags: []
session: conversation://65b02f14-c057-4f1a-b740-e0ebab41e207
---

# Phase 4 v4.6 EN Cartridge Polish (6k -> 10k en_only) on Colab before #121

## 任务目标与背景
Warm-start from #128 `phase4_v46_cartridge_adapters_fp32.safetensors` (step=6000) and run 4,000 steps of `--train_stage en_only` continuation (effective EN 6k -> 10k, fresh gentle LR: `lr_en_heads=1e-4`, `lr_lora=7e-5`, `warmup=150`, `stutter_weight=20.0`, `en_coarse_prob=0.55` to lift `en_k128` repeat rate < 0.05, `WordBigramF1`, and `WordOmit`), leaving frozen `#098`, `coarse_lora`, and `LangGateV46` untouched. Save to separate Drive dir `p4_v46_en_polish_10k/` so #128 stays preserved as backup, then proceed to #121 (Phase 5 v6.3 Right Brain A2).

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- 质量与功能验证（Colab T4 `BS=32x2`, `HEAD=c4264f9`, `en_only`, `4,000` 步，等效 EN `6k -> 10k`）：
  - **+0 (6k) 暖启动**：`11/11` 全绿（`k1024`: `V=90.86%, O=96.35%, RT=0.9146, Sem=0.9099, chrF=0.4972, Ord=0.7839, Rep=0.0477`；`k128`: `O=97.84%, Rep=0.0741`）。
  - **+4k (10k) 终态 (`10/11`)**：确认平台期已到（`chrF ~0.50`, `RT ~0.912`, `Ord ~0.791`, `LenS=0.676`）。`en_k128` 重复率腰斩 **`0.0741 -> 0.0384`**、`OmniLex=98.12%`；`en_k1024` `OmniLex=97.55%`，但 `Repeat` 波动至 `0.0637`（`GCD/gcd`、`DNA/dna` 大小写异槽重复）。
  - **结论**：不再在 `v4.6` 左脑继续堆步数；`#128`（`6k`, `11/11`）作主基线、`#130` 作 `k=128` 备选，直接进入 `#121` 右脑 A2 联训。
- 交付与计费追踪：
  - 代码 commit：`c4264f9`（新增 `--init_adapters`）。
  - Drive 产物：`gdrive_catclever:hollyshit/checkpoints/p4_v46_en_polish_10k/`（`DONE`、`bf16` `85.3 MB`、`fp32` `170.5 MB`、`eval_step_000000..004000.{json,md}`）。
  - 计费核验：`colab-as catclever usage` → **`Usage rate: 0.00/hr`, `Active assignments: 0`**；本次运行 `3.65 hr × 1.32 CU/hr ≈ 4.82 CU`（*异常提醒：余额从 `3325.28` 变为 `2499.34 CU`，期间 `-825.94 CU` 疑似月度/赠金到期扣回，已提醒用户核查账单*）。
  - KB 已归档：`kb/phase4_v46_en_polish_10k_plateau_130.md`。
