---
id: verify_phase4_v3_cplus_causal_50k_092
title: 实现并验证 Phase 4 v3 方案 C+（双轨短意群 + 因果 32 维连续流左脑）50k 对照实验
status: completed
priority: high
tags:
- phase4-v3
- scheme-cplus
- causal-32d-flow
- ablation
session: conversation://4d6d763b-01b8-44ce-bc58-54de7376ccf1
---

# 实现并验证 Phase 4 v3 方案 C+（双轨短意群 + 因果 32 维连续流左脑）50k 对照实验

## 任务目标与背景
实现并验证 Phase 4 v3「方案 C+：双轨分层思维 + 短意群因果 32 维连续流左脑」50k 对照验证器（`evals/verify_phase4_v3_cplus_50k.py` + `tests/test_verify_phase4_v3_cplus_50k.py`），100% 复用已封板的 Phase 1 v3 (`charencoder_pt_v3_best`, step=50,745) 与 Phase 2 v3 声带 (`translator_32d_best`, step=4,000)。

核心架构与对照要求：
1. 无损短意群切分器 `split_into_micro_chunks(text, target_max_chars=20, hard_max_chars=24)`：按自然标点/短语边界将长句无损拆分为 `<=24` 字短意群（`"".join(chunks) == text`），每个短拍对应 1 个 `1024-D z_god_chunk`，并由整句 `z_god_macro` 充当宏观罗盘。
2. 严格因果 32 维连续声带左脑 `CausalBrocaFlowLeftBrainV3`：
   - 6 层因果 Transformer (`d_flow=512, n_heads=8`) + KV-Cache 快速增量滚动生成；
   - 条件输入：`z_god_chunk` (4 意图 token) + `z_god_macro` (2 宏观 token + 节拍进度 `(k, M)`，训练时 20% macro dropout 以同时兼容独立短拍调用) + `ctx_tokens`（对话上文 + 前序已生成短拍）；
   - 自注意力严格因果掩码（仅看 `<BOS>` 与已生成的 `(y_{<i}, x_{1,<i})`，训练注入 0.05 32-D 前缀抖动 + 15% token embedding dropout 抑制曝光偏差，彻底杜绝旧版 Wave Flow 右侧未来真值泄漏与双向同义词相位撞车）；
   - 严格工作在 32 维字符子空间 (`h_sub`)：遵循 Graveyard #036 与 KB #049/#050，由因果隐状态 `c_i` 预测白化 32 维先验锚点 `mu_i` + 3 步在轨残差流精修 (`OnPolicyResidualRefiner32D`)，端到端联合监督：白化 32-D 坐标 MSE + 物理 32-D 单位方向余弦 + 相邻差分 `dx` + 冻结 `Translator32D` 可微发声交叉熵 + 独立终止门 `stop_gate` BCE（推理发声 100% 经由冻结 `Translator32D`，无离散分类头旁路）。
3. 同场双臂 50k 严格同口径评测（`corpus_planb_50k.jsonl`，1,000 Unseen Val: 694 Short<=32, 306 Long 33-88）：
   - Arm 1 `causal_full_flat`：单向量整句 `z_god` + 因果 32-D 左脑（单独剥离“消灭双向 NAT 同义词撞车”的净收益，直比 `#091` `flat_zgod` 32.30% CharAcc / 40.13% BigramF1）；
   - Arm 2 `cplus_dual_track`：完整方案 C+（`z_god_macro` + `<=24` 字 `z_god_chunk` 多拍自回归接力滚动，前拍自生成文本喂入下一拍上文，拼接整句后在相同 1,000 条 Unseen Val、5 组 Role-Swap、Cavity `alpha=1.0..0.55` 及 `macro_drop` 独立短拍模式上全方位对比 `#091`）。

参考知识库文档：`kb/phase2_v3_seal_and_phase4_gate3_ablation_091.md`、`kb/graveyard/grave_holo_unfold_dpi_bottleneck_091.md`、`kb/049.md`、`kb/phase_4_v2_phase_5_v4_k_4_050_051.md`、`kb/plan_b_32d_translator_and_broca_flow_verification_074.md`。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论 (Dual-Track Verification)

### Track 1 — 质量与实测证据
- **本地离线单测（Single-Run 复用，7/7 PASS，0 errors）**：
  - `tests/test_phase4_causal_broca_v3.py`：4/4 PASS (`0.122s`) — 无损切块、严格零未来泄漏 (`< 1e-5`)、KV-Cache 数值等价 (`< 1e-5`)、纯 32-D 输出与冻结声带梯度流。
  - `tests/test_verify_phase4_v3_cplus_50k.py`：3/3 PASS (`6.00s`) — CLI 契约、多拍自生成上文接力、端到端双臂迷你管线。
- **Colab L4 50k 双臂实测（`holly_p4_cplus`, `steps=10000`, `seed=42`, `corpus_planb_50k.jsonl`, 1,000 Unseen Val）**：
  - `causal_full_flat`：`CharAcc 22.9% / 25.0% Ora`, `Short 30.1%`, `Long 6.4%`, `BigramF1 0.257`, `UnigramF1 0.427`, `OrderRet 0.602`, `RT z_god 0.581/0.380`, `Train[:200] 29.5%`, `Cavity a=0.85 0.165`。
  - `cplus_dual_track`：`CharAcc 25.3% / 30.0% Ora`, `Short 32.3%`, `Long 9.2%`, `BigramF1 0.296`, `UnigramF1 0.477`, `OrderRet 0.620`, `RT z_god 0.619/0.433`, `Train[:200] 28.6%`, `Cavity a=0.85 0.203`。
  - `cplus_chunk_only`：`CharAcc 24.2%`, `Short 31.1%`, `Long 8.4%`, `BigramF1 0.284`, `RT z_god 0.609`。
- **科学结论**：1) C+ 双轨短意群切分本身全面优于整句单向量（`+5.0 pp Ora / +44% Long / +3.9 pp BigramF1`）；2) 纯 Teacher-Forced 因果 AR-Flow 存在严重后验坍缩（`ce=0.0110` 却丢弃 `z_god`，`RT z_god` 跌至 `0.58–0.62`）与单字曝光偏差脱轨，全面弱于 `#091` 双向并行 Flow（`32.3% CharAcc / 0.401 BigramF1 / 0.811 RT z_god`）。下一步应将 **C+ 双轨短意群** 与 **`#091` 双向并行 32-D Flow** 嫁接。

### Track 2 — 交付与算力轨迹
- **Git Commit**: `0bc3ae7` 已推送至 `origin/main`（4 files: `model/phase4_causal_broca_v3_cuda.py`, `evals/verify_phase4_v3_cplus_50k.py`, `tests/test_phase4_causal_broca_v3.py`, `tests/test_verify_phase4_v3_cplus_50k.py`）。
- **PVE & Colab 闭环**: `DONE_VERIFIED_STOPPED 2026-12-07T11:15:35Z`，**0 active sessions / 0.00 CU/hr**，余额 `1245.81 CU`（全程总消耗仅 **`3.01 CU`**）。
- **产物与知识库**: Drive `gdrive_catclever:hollyshit/evals/p4_v3_cplus_50k/`；已沉淀 `kb/phase4_v3_cplus_causal_50k_verification_092.md` 与 `kb/graveyard/grave_causal_ar_flow_exposure_bias_collapse_092.md`。
