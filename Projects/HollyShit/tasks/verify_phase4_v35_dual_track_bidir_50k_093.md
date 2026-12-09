---
id: verify_phase4_v35_dual_track_bidir_50k_093
title: 实现并验证 Phase 4 v3.5 双轨短意群 + 双向并行 32-D Flow 左脑 50k 验毒实验
status: completed
priority: high
tags:
- phase4-v35
- dual-track
- bidir-32d-flow
- gate-verification
session: conversation://4d6d763b-01b8-44ce-bc58-54de7376ccf1
---

# 实现并验证 Phase 4 v3.5 双轨短意群 + 双向并行 32-D Flow 左脑 50k 验毒实验

## 任务目标与背景
实现并验证 Phase 4 v3.5「双轨短意群 + 双向并行 32-D Flow 左脑」50k 两臂对照验毒实验（`model/phase4_dual_track_bidir_v35_cuda.py`、`evals/verify_phase4_v35_bidir_50k.py` 与对应离线单测），100% 复用冻结的 Phase 1 v3 (`charencoder_pt_v3_best`, step=50,745) 与 Phase 2 v3 声带 (`translator_32d_best`, step=4,000)。

核心架构与验毒设计（已过 `kb_audit`）：
1. 双轨短意群输入：复用 `#092` 无损切分器 `split_into_micro_chunks(target=20, max=24)`，每拍由 `z_god_chunk_k` (`1x1024`) + 宏观罗盘 `z_god_macro` (`1x1024` + 因果 `beat_idx`，训练 20% macro dropout，无 oracle 总拍数) + 最近 96 字已说上文 `ctx_tokens` 条件驱动；评测时严格采用多拍自生成上文接力（零真值偷看）。
2. 纯净双向并行 32-D 流匹配引擎 `DualTrackBidirBrocaFlowV3`：
   - 6 层双向 Transformer (`d_flow=512, n_heads=8`) + `DualTrackChunkLengthPredictor`；
   - 100% 纯净全局 Rectified Flow + 50% Self-Conditioning（从标准高斯 $x_0 \sim \mathcal{N}(0, I_{32})$ 流向白化 32-D 字符坐标 $x_1$，彻底砍掉 `#091` 旧版 wave_2plus1 训练右侧未来真值泄漏与 `#092` 因果 AR 后验坍缩，12 步并行 ODE 推理）；
   - 严格对齐 `translator_32d_best` 原始字符 ID (`add_special_tokens=False`, `pad=256`)，保留 `#047` 物理 32-D 原型软吸引子残差，全程锁死 32 维字符子空间（KB #049）；
   - 端到端联合损失：`loss_x1` (1.0) + `0.5 * loss_adj` + `0.5 * loss_cos` + `0.75 * loss_trans_ce`（穿透冻结 `translator_32d_best` 算可微发声 CE，KB #050）+ `0.5 * loss_gate` + `0.1 * loss_len`。
3. 两臂 50k 对照（`corpus_planb_50k.jsonl`, 1,000 Unseen Val: 694 Short<=32, 306 Long 33-88，Colab L4 ~1.8 CU）：
   - Arm 1 `cplus_bidir_clean`（`cavity_aug_prob=0.0`，严控变量单挑 `#091` `flat_zgod`）
   - Arm 2 `cplus_bidir_cavity`（`cavity_aug_prob=0.30`，30% 训练步对 `z_god_chunk` 施加 `alpha ~ U(0.85, 1.00)` 球面微扰，测试抗右脑漂移漏斗）
   - 同步评估 `cplus_chunk_only` (`macro_drop`)、5 组 Role-Swap、Cavity `alpha=1.0..0.55` 与同一批 12 句真机样例。
4. 放行 1.6M 正式左脑训练的 3 条硬门槛：`Long 33-88 CharAcc >= 25%` & `BigramF1 >= 38%`；`Overall CharAcc >= 38%` (Ora `>= 44%`) & `BigramF1 >= 46%`；`RT z_god >= 0.82` & `NonStutter >= 97%`。

参考知识库文档：`kb/phase2_v3_seal_and_phase4_gate3_ablation_091.md`、`kb/phase4_v3_cplus_causal_50k_verification_092.md`、`kb/graveyard/grave_causal_ar_flow_exposure_bias_collapse_092.md`、`kb/049.md`。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论 (Dual-Track Verification)

### Track 1 — 质量与实测证据
- **本地离线单测（Single-Run 复用，7/7 PASS，0 errors）**：
  - `tests/test_phase4_dual_track_bidir_v35.py`：4/4 PASS (`0.051s`) — 画布掩码零串扰 (`< 1e-5`)、空上下文/`macro_drop` 数值安全、冻结声带梯度流与纯 32-D 输出、双长度模式 ODE 采样。
  - `tests/test_verify_phase4_v35_bidir_50k.py`：3/3 PASS (`1.344s`) — CLI 契约、球面空腔扰动范数守恒、双臂端到端迷你管线与报告/门禁自检。
- **Colab L4 50k 两臂实测（`holly_p4_v35`, `steps=10000`, `seed=42`, `corpus_planb_50k.jsonl`, 1,000 Unseen Val）**：
  - `cplus_bidir_clean`：`CharAcc 33.8% / 41.7% Ora`, `Short 40.7%`, `Long 17.7%`（相对 `#091` `11.9%` 提升 `+49%`）, `Long BigramF1 0.302`, `BigramF1 0.401`, `UnigramF1 0.636`, `OrderRet 0.631`, `RT z_god 0.748/0.635`, `Train[:200] 46.8%`, `Cavity85 0.261`, `NonStut 98.8%`。
  - `cplus_bidir_cavity` (`30%` 球面扰动)：`CharAcc 31.7% / 41.6% Ora`, `Short 38.7%`, `Long 15.7%`, `BigramF1 0.396`, `RT z_god 0.751/0.640`, `Cavity85 0.314`（空腔稳健性 `+20%`，`a=0.55` 翻倍 `0.055 -> 0.111`）, `NonStut 98.7%`。
- **3 道硬门槛裁决 — NO-GO（成功拦截 1.6M 盲目扩训）**：
  - Gate 1 (`Long >= 25%` / `LongBigram >= 38%`): 17.7% / 30.2% (FAIL)
  - Gate 2 (`Overall >= 38%` / `Bigram >= 46%`): 33.8% / 40.1% (FAIL)
  - Gate 3 (`RT z_god >= 0.82` & `NonStut >= 97%`): 0.748 / 98.8% (FAIL)
  - 真机样例揭示：即便 12–16 字未见非模板短句（`BIOS set up.`、Role-Swap）也输出字符汤，说明需先做“墙 A（`K=1/4/8` 带宽扫频）vs 墙 B（预训练 LM 先验 `z_god` 解码上限探针）”的双墙解耦诊断。

### Track 2 — 交付与算力轨迹
- **Git Commit**: `6d41132` 已推送至 `origin/main`（4 files: `model/phase4_dual_track_bidir_v35_cuda.py`, `evals/verify_phase4_v35_bidir_50k.py`, `tests/test_phase4_dual_track_bidir_v35.py`, `tests/test_verify_phase4_v35_bidir_50k.py`）。
- **PVE & Colab 闭环**: `DONE_VERIFIED_STOPPED 2026-12-08T02:12:01Z`，**0 active sessions / 0.00 CU/hr**，余额 `1242.64 CU`（全程两臂总消耗仅 **`3.17 CU`**）。
- **产物与知识库**: Drive `gdrive_catclever:hollyshit/evals/p4_v35_bidir_50k/`；已沉淀 `kb/phase4_v35_dual_track_bidir_50k_093.md`。
