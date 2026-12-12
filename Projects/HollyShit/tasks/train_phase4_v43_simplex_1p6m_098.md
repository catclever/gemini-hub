---
id: train_phase4_v43_simplex_1p6m_098
title: Phase 4 v4.3 纯 z_god 概率单纯形左脑 1.6M Omni 正式训练与毕业封板 (#098)
status: completed
priority: high
tags:
- phase4
- pure-zgod
- v4.3
- simplex-flow
- 1.6m-omni
- production
session: conversation://4d6d763b-01b8-44ce-bc58-54de7376ccf1
---

# Phase 4 v4.3 纯 z_god 概率单纯形左脑 1.6M Omni 正式训练与毕业封板 (#098)

## 任务目标与背景
Formal 1.6M Omni production training of Phase 4 v4.3 Pure-z_god Non-AR 8,000-D Probability Simplex Flow Left Brain (SimplexFlowBrocaV43, n_layers=8, d_flow=512, ~60.3M params):
- 100% pure z_god input (uses_h_perp_slots=False, zero h_perp), frozen P0 v4 & P1 v3 (online BF16 encoding on Basic_ZH/chunked_mixed_omni.parquet with strict exact-string deduplication against corpus_planb_50k Val-1000).
- 4 production upgrades: (1) token-bounded lossless micro-chunking (split_into_micro_chunks_by_tokens, max_chunk_tokens=12, max_canvas_len=16); (2) 4-state UTF-8 Viterbi legal readout (decode_simplex_utf8_viterbi) guaranteeing 100% valid UTF-8 sequences; (3) l_ref +-1 training jitter (25% prob) paired with decoupled valid_gate_head + 0.20*loss_ce_tail; (4) dual eval reporting 1-sample AND K=4 frozen P1 v3 Round-Trip reranking.
- 100,000 steps (effective batch 256, cosine LR 4e-4 -> 2e-5, warmup 2,000), atomic 3,000-step Drive rolling resume, 5-min PVE keepalive, mid-run Val-1000 scorecard + 12 examples every 25,000 steps, and final safetensors export to Drive checkpoints/p4_v43_simplex_1p6m/.

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 中途诊断与 v2 稳定化重启记录 (2026-12-10)
- **v1 Step 25,000 异常熔断**：
  - v1 在 `step 21,500 -> 26,000`（`lr=3.64e-4 -> 3.46e-4`）发生 8 层无 QK-Norm / 无界 AdaLN BF16 注意力 logit 六阶发散（`loss: 0.2606 -> 1.0260`, `ce_v: 0.1809 -> 0.7438`, `ce_t: 0.0001 -> 0.0640`），且误用 P0/P1 孤立单子句表 `chunked_mixed_omni.parquet`（无 `prompt` 与文档边界，`EntityRecall` 降至 `14.4%`）；已在 Step 26,000 立即停机止损，并将 v1 日志归档至 `archive_v1_diverged_step25k/`（`K=4` P1 重排器本身验证有效：`CharAcc 33.7% -> 35.2%`, `BigramF1 0.421 -> 0.459`, `RT 0.866 -> 0.894`, `Sem R@1 96.5% -> 97.6%`）。
- **v2 修复落地 (`Commit a701350` -> `origin/main`)**：
  1. `SimplexFlowBrocaV43(..., stabilize_bf16=True)`（默认 `False` 保持 `#097/#099` 100% 权重兼容）：新增 `StabilizedBidirBrocaBlock`（FP32 per-head QK-Norm + `0.5*tanh` 有界 AdaLN scale + `sigmoid` 残差门控 + `cond_norm/kv_norm`）与对数域 `log_softmax + logaddexp` 指针概率融合（消除 `clamp(1e-7)` 零梯度悬崖）。
  2. 优化器与学习率：`lr=2.5e-4 -> 1.5e-5`（`warmup=2500`），`AdamW(betas=(0.9, 0.98), eps=1e-6)`，`l_ref_jitter_prob=0.10`，新增 `--first_eval_step 10000` 提前验收门禁与非有限 Loss 快速熔断。
  3. 语料与实体窗口对齐：主语料切换至 8 领域有据配对语料 `omni_knowledge_corpus.jsonl`（589 MB，长 `target` 按句界无损切分为 `<=88` 字多轮段并携带 `prompt + prior_turns`，严格剔除 Val-1000）+ `20%` 去重 `corpus_planb_50k.jsonl`；训练端 `active_ids` 对齐评测端 `112 head + 80 tail` 窗口；修正 `K=4` `n_utf8_repairs` 仅统计胜出候选。
  4. 单测闭环：`HF_HUB_OFFLINE=1 PYTHONPATH=. .venv/bin/python -m unittest tests.test_phase4_v43_simplex_flow tests.test_phase4_v43_utf8_and_prod tests.test_train_phase4_v43_simplex_1p6m tests.test_verify_phase4_v43_50k` -> **`18/18 PASSED` (`9.035s`)**。

## 验证结论 (Step 100,000 毕业封板, 2026-12-11)
- **质量验证（双轨实证）**：
  - 本地离线回归单测：`HF_HUB_OFFLINE=1 PYTHONPATH=. .venv/bin/python -m unittest tests.test_phase4_v43_simplex_flow tests.test_phase4_v43_utf8_and_prod tests.test_train_phase4_v43_simplex_1p6m tests.test_verify_phase4_v43_50k` -> **`18/18 PASSED` (`9.035s`)**；
  - Step `100,000` 全量未见 Val-1000（严格去重 `1,668` 条重合串，100% 纯 `z_god`，拍内非自回归，5/5 门禁双模式全过 **GO**）：
    - `1-sample`: `CharAcc = 69.5% / 85.6% Ora`, `Short = 74.9%`, `Long = 57.0%`, `BigramF1 = 0.847 (Long 0.802)`, `OrderRet = 0.890`, `RT z_god = 0.979/0.971`, `Sem R@1 = 98.6%`, `EntityRecall = 73.0%`, `LenMAE = 0.52`, `NonStut = 99.2%`, `UTF-8 Repairs = 18`；
    - `K=4 rerank`: **`CharAcc = 71.4%`**, `Short = 76.7%`, **`Long = 59.4%`**, **`BigramF1 = 0.871 (Long 0.833)`**, **`OrderRet = 0.905`**, **`RT z_god = 0.986/0.981`**, `Sem R@1 = 98.7% (R@5=100.0%, MRR=0.993)`, **`Role-Swap = 60% Pair / 70% Sent / 80% Disc (+0.0181)`**, **`EntityRecall = 77.9%`**, **`LenMAE = 0.49`**, `NonStut = 99.1%`, **`UTF-8 Repairs = 12`**；
    - `Cavity85 (200 Val)`: `RT = 0.903`, `Sem R@1 = 98.0%`, `BigramF1 = 0.524`, `NonStut = 99.3%`（`alpha=0.55`: `Sem R@1 = 91.0%`, `NonStut = 99.7%`）。
- **交付轨迹**：
  - GitHub `origin/main`: `709121b` -> `a701350`（未触碰 `training/core` 与 `#099` 并行文件）；
  - Google Drive 毕业权重与报告：`gdrive_catclever:hollyshit/checkpoints/p4_v43_simplex_1p6m/phase4_v43_simplex_1p6m.safetensors` (`290.95 MB`)、`phase4_v43_simplex_1p6m_config.json`、`phase4_v43_1p6m_report.md/.json`；
  - 算力止损核验：`DONE_VERIFIED_STOPPED 2026-12-11T15:54:08Z`，`Active assignments: 0`，`Usage rate: 0.00/hr`，余额 `1075.33 CU`；知识库已归档 `kb/phase4_v43_simplex_1p6m_graduation_098.md`。
