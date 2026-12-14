---
id: train_phase5_v5_right_brain_1p6m_101
title: Phase 5 v5 纯 z_god 双速右脑 1.6M 全量 100k 正式训练管线构建与 Colab 启动
status: in_review
priority: high
tags:
- phase5
- v5
- 1p6m
- training
- colab
session: conversation://65b02f14-c057-4f1a-b740-e0ebab41e207
---

# Phase 5 v5 纯 z_god 双速右脑 1.6M 全量 100k 正式训练管线构建与 Colab 启动

## 任务目标与背景
构建并启动 Phase 5 v5 纯 `z_god` 双速右脑 (`DualRateMambaPlannerV5`: `d_mamba=768, cond_dim=768, 4+4+4 layers, K=4 modes, Principal-128`) 1.6M 全量 `100,000` 步正式训练管线，无缝对接冻结 `#098` 100k `SimplexFlowBrocaV43` (`phase4_v43_simplex_1p6m.safetensors`) 与冻结 Phase 1 v3 (`charencoder_pt_v3_best`)：
1. 加固 `AdaLNFlowResBlockV5` (`0.5*tanh` 有界缩放 + `sigmoid` 残差门控) 与 `ClauseMambaBlockV5` (`dt` 限幅)，新增 `load_phase5_v5_right_brain` `.safetensors` 生产加载器（参考 `kb/phase4_v43_simplex_1p6m_graduation_098.md`、`kb/phase5_v5_pure_zgod_right_brain_exploration_099.md`、`kb/pytorch_amp_fp16_and_mps_layernorm_gotchas.md`）。
2. 新建 `training/train_phase5_v5_right_brain_cuda.py` 与 `tests/test_train_phase5_v5_right_brain.py`：支持 `omni_knowledge_corpus.jsonl` + 20% `corpus_planb_50k.jsonl` 严格 Val-1000 去重、多句 (`S=1..4`) 多拍 (`<=12 token`) 在线采样、扁平有效行 BF16 P1 v3 在线编码、锁定 `#098` `g_mean/g_std` + `float64` `Principal-128` 基底缓存、`scheduled_cavity_rollout_prob=0.30`、`save_every=500` 滚动断点、`10k/25k/50k/75k/100k` 真实 `#098` 左脑双脑闭环里程碑评测及统一 `.safetensors` 导出。
3. 提交推送 `#100` + `#101` 至 `origin/main`，并通过 `colab` 子代理在 PVE 启动 `100,000` 步 Colab 无人值守训练守护（Drive 输出 `gdrive_catclever:hollyshit/checkpoints/p5_v5_right_brain_1p6m/`）。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

---

## 阶段性构建与测试凭证（已推送 `origin/main`，正在启动 Colab 100k 训练）
1. **质量与功能验证（单次执行复用 `dev` 沙盒实测）**:
   - 离线联合单元测试：`HF_HUB_OFFLINE=1 PYTHONPATH=. .venv/bin/python -m unittest tests.test_phase5_v5_pure_zgod_right_brain tests.test_train_phase5_v5_right_brain -v` -> **`10/10 PASSED in 4.470s` (`0 errors`)**（覆盖有界 AdaLN `0.5*tanh` / Mamba `dt` BF16 AMP 反向、`turn_ends_at_last_sent` 截断掩码、`OmniHierarchicalChainSampler` Val-1000 去重与 `#039` 纯 Prompt KB 池、扁平有效行编码等价性 `< 1e-5`、真实 `#098` `phase4_v43_simplex_1p6m.safetensors` 加载与 `0.0` 白化坐标锁定、500 步断点续训及 `.safetensors` 往返加载）。
   - 语法编译检查：`.venv/bin/python -m py_compile model/phase5_v5_pure_zgod_right_brain_cuda.py tests/test_phase5_v5_pure_zgod_right_brain.py training/train_phase5_v5_right_brain_cuda.py tests/test_train_phase5_v5_right_brain.py` -> `exit 0`。
2. **Git 交付凭证**: Commit `8f16974` (`feat(phase5): add v5 1.6M 100k right-brain production trainer & BF16/loader hardening (#100, #101)`), 已推送至 `origin/main` (`6a125b8..8f16974`)。

## Live 训练启动与断连排查记录 (2026-12-13)
- **断连根因与零 rclone 改造**: 定位 Colab 容器内运行 `curl rclone.org | bash` / `rclone` 触发 ~50s 容器强杀；升级 PVE 驱动（`/root/pve_p5_v5_drive_manifest.py`、`vm_run_p5_v5_1p6m.py`、`pve_p5_v5_1p6m_driver.sh`），改为 PVE 解析/每 15 分钟自动刷新 `pydrive_token.json` + Colab VM 内纯 Python Google Drive v3 API（`403` 指数退避 + resumable 分块续传）。
- **上线遥测 (`holly_p5_v5_1p6m`)**:
  - 账户/实例：`catclever` | `gpu-l4-s-ass1a0-2jlz61kz90rxj`（NVIDIA L4, 22.03 GiB VRAM）| `Repo HEAD=8f16974` | `micro_bs=32 x grad_accum=4`
  - 数据锁定：`omni_jsonl=1069131 | train_50k=48296 (chained_50k=20542) | val=1000 | dedup_removed=4820`
  - 坐标对齐：`[WHITENER] Left-Brain coordinate lock OK (format=safetensors) | Principal-128 EVR=78.7% PR=71.94 ortho_err=1.33e-15`（`principal_basis_v5.pt` 已同步 Drive `169vqqtXFqqBNSj0Xxps2M4EOz5dehTCw`）
  - 训练进展（持续运行 90 分钟无断连）：
    - `step 1/100000`: `loss_total=62.5466 | micro_flow=33.3161 | macro_flow=32.4394 | beat_stop=0.9978 | turn_stop=0.7513 | sel=2.4160 | mode_ent=1.376`
    - `step 300/100000`: `loss_total=14.8374 | micro_flow=6.6937 | macro_flow=6.4756 | beat_stop=0.7668 | turn_stop=0.5095 | sel=1.9534 | mode_ent=1.384`
    - `step 400/100000`: `loss_total=13.8076 | micro_flow=6.1314 | macro_flow=5.8015 | beat_stop=0.6600 | turn_stop=0.4773 | sel=2.1684 | mode_ent=1.374 | lr=4.00e-05 | 0.08 steps/s (5011.4s)`

## `#103` 无损热路径提速上线与 `step 2000 -> 2100+` 热接续记录 (2026-12-13)
- 在 `step 2000/100000`（`loss_total=9.9521`）断点落盘后，于同一台热 L4 实例（`gpu-l4-s-ass1a0-2jlz61kz90rxj`）执行内核热重启切换至 `HEAD=efe7809`（零数据重下、零步数损耗，直接 `[RESUME] Loaded phase5_v5_1p6m from step 2000/100000`）。
- **同卡端到端吞吐跃升 `3.27x`**：
  - 优化前 (`step 1900 -> 2000`): `1248.5s / 100 steps`（`12.49 s/step`，`0.080 steps/s`，单日 ~6,900 步）
  - 优化后 (`step 2000 -> 2100`): **`382.1s / 100 steps`（`3.82 s/step`，`0.262 steps/s`，单日 ~22,600 步）**
  - `step 2100/100000`: `loss_total=9.6683 | micro_flow=4.0535 | micro_nce=2.8145 | macro_flow=4.1650 | macro_nce=1.7227 | beat_stop=0.3989 | turn_stop=0.3941 | sel=2.1295 | mode_ent=1.361 | lr=2.10e-04 | 0.26 steps/s`

## Step 10,000 里程碑诊断与主动停机转入推理架构重设计 (2026-12-14)
- **运行截止状态**: 在 A100 (`0.46–0.47 steps/s`) 上推进至 `step 13,000+/100,000` (`loss_total=7.9649`)，产出并同步 `eval_step_010000.md/.json` 与 `resume_phase5_v5_1p6m.pt` (`1,138.9 MB`) 后，按用户指令主动释放 A100 停止计费，转入推理与序列审题架构设计。
- **Step 10k 关键诊断结论**:
  1. 流形与节拍边界健康：`wht_rms=1.0000`、`H_mode=1.382`、`beat_F1=0.911`、`turn_F1=0.807`、`NonStut=99.3%`、`AdjBeatEcho=0.8%`、`UTF-8=100.0%`。
  2. **核心架构瓶颈暴露**：当前右脑将整个 Prompt 截断为末尾 `96` 字并压扁为**单一静态 `1024-D` 池化向量 `ctx_z_raw`** + 无权均值 `kb_mean`，`macro_stream`/`micro_stream` 从全零隐状态起步且规划期无动态 Cross-Attention，导致具体实体与约束条件被指令文体淹没（如 `#3` 新闻改写丢失“公司 X/环境保护”具体事实，`EntityRecall=9.8%`），且无显式/内隐推理步（Reasoning Beats）与推理链语料支撑。
