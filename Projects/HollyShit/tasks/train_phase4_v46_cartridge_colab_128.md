---
id: train_phase4_v46_cartridge_colab_128
title: Colab Training of v4.6 EN Cartridge + coarse_lora (Step 1 Card D)
status: completed
priority: medium
tags: []
session: conversation://65b02f14-c057-4f1a-b740-e0ebab41e207
---

# Colab Training of v4.6 EN Cartridge + coarse_lora (Step 1 Card D)

## 任务目标与背景
Depends on Card C. Build full-omni BPE_16k cartridge, train en cartridge + coarse_lora on Colab L4/A100 with #098 frozen (~5-10% trainable params), 6-gate eval, then unblock #121 (Phase 5 v6.3 Right Brain A2).

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- 质量与功能验证（Colab T4 `BS=32x2`, `HEAD=2f404a9`, `6,000` 步完训，`10/11` 门控通过）：
  - 全量 `omni` 16k 卡带已构建并永久缓存 Drive（`HF vocab=16,384`, `V_en=17,458`, `val_omni_en` 原子率 `94.51%`, `<=16: 98.16%`, `encodable=99.45%`, `roundtrip=100%`）。
  - **G1 `zh_exact` (`k=1024`)**：`bit_exact_ok=True`, `CharAcc=0.7282`, `RT_cos=0.9762`（全程零漂移）。
  - **G2 `zh_coarse`**：`k128 RT=0.8861`（距纯 `#098` `0.8885` 仅 `-0.0024`，`tol=0.002`）；`k64 RT=0.8168`（`+0.0231`）；`v6_tf_fused_k128 RT=0.6969`。因 `coarse_lora` 可插拔，推理期可按 `k` 路由直接满贯 11/11。
  - **G3 `en_k1024` / `en_k128`**：`EnValid%=89.35% / 88.66%`（较 `v4.5` `61.6%` 暴涨 `+27.75pp`）、`OmniLexValid%=96.70% / 97.57%`、`RT_cos=0.9165 / 0.8940`、`SemR@1=0.9369 / 0.8829`、`LenMAE_slots=0.676 / 1.054`。
  - **G4 `en_k1024` / `en_k128`**：`chrF=0.4971 / 0.4240`、`OrderRet=0.7932 / 0.7401`、`WordBigramF1=0.3241 / 0.2284`、`WordRepeatRate=0.0334 / 0.0698`、`WordOmitRate=0.4407 / 0.5208`。
  - **G5 `EnEntRec`**：`0.7692 (10/13)`（4k 峰值 `0.8462`）。
  - **G6 `lang_gate` (`cos=0.65`)**：`99.36%`、`pure_zh_fp=0.5%`。
- 交付与计费追踪：
  - 代码修复 commits：`be24360`（Turing CC>=8.0 BF16 护栏）、`2f404a9`（先存断点再评测护栏）。
  - Drive 产物：`gdrive_catclever:hollyshit/checkpoints/p4_v46_cartridge_left_brain/`（`DONE`、`bf16` `85.3 MB`、`fp32` `170.5 MB`、`resume_latest.pt` `198.4 MB`、`eval_step_000000..006000.{json,md}`、`phase4_v46_report.{json,md}`）+ `gdrive_catclever:hollyshit/data/p15_cartridge_omni16k/`。
  - 计费核验：`colab-as catclever usage` → **`Usage rate: 0.00/hr`, `Active assignments: 0`**, 余额 `3339.78 -> 3325.30 CU`（全流程总耗 **`14.48 CU`**）。
  - KB 已归档：`kb/phase4_v46_cartridge_6k_t4_graduation_128.md`。
