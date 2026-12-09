---
id: verify_phase4_v4_anchor_flow_50k_094
title: 实现并验证 Phase 4 v4（K=4 纯语义槽 + 4 轮锚点结晶 + 32-D 专名指针）50k 验毒实验
status: completed
priority: high
tags:
- phase4-v4
- k4-semantic-slots
- anchor-locking-flow
- span-pointer
session: conversation://4d6d763b-01b8-44ce-bc58-54de7376ccf1
---

# 实现并验证 Phase 4 v4（K=4 纯语义槽 + 4 轮锚点结晶 + 32-D 专名指针）50k 验毒实验

## 任务目标与背景
实现并验证 Phase 4 v4 原生双脑左脑（`K=4` 有序纯语义槽 + 4 轮置信度锚点分步结晶 32-D Flow + `A_active` 32-D 专名指针 + 新三联语义验收尺）50k 两臂机制验毒实验（`model/phase4_v4_anchor_flow_cuda.py`, `evals/verify_phase4_v4_anchor_50k.py` 与对应离线单测），100% 复用冻结的 Phase 1 v3 (`step=50,745`) 与 Phase 2 v3 声带 (`step=4,000`)。

四大核心设计（已过 `kb_audit`）：
1. `K=4` 有序纯语义槽（`4 × 256 = 1024-D` 紧凑瓶颈）：从冻结 P1 v3 `P_perp(h)`（两遍 float64 正交投影严格剔除 32-D 字符子空间 `W_sub`，零拼写泄漏 `< 1e-5`）提取 4 段有序意群语义槽，与 `z_god_chunk` + `z_god_macro` 联合条件驱动每拍 `<=24` 字短意群。
2. 4 轮置信度锚点分步结晶（`AnchorLockingBrocaFlowV4`，MaskGIT-Flow）：训练采用 30% 全掩码 (`r=1.0`，杜绝 `#092` 后验坍缩) + 70% 随机余弦比例掩码填空 (`r in [0.15, 0.95]`) + 冻结声带端到端可微 CE (`#050`)；推理 4 轮由高置信核心实词向虚词逐轮锁定，彻底消除一步并行同义词撞车与左到右因果脱轨。
3. 位置不变 32-D 原字指针（`ExactSpanPointer`）：对严格锁定为真实输入上文/知识池的 `A_active`（最高 192 字，绝不左截断头部专名，且严禁将模型自生成前拍塞入 `A_active`，遵守踩坑库闭环铁律与 `#040` 无绝对位置捷径规范），通过带 `sink_logit` 的内容指针在 32 维空间按需吸取专有名词/数字/代码坐标。
4. 两臂 50k 对照（`v4_k4_anchor_clean` vs `v4_k4_anchor_cavity` 30% 球面空腔扰动，含 1-round vs 4-round 同权重消融）+ 全新三联验收尺：语义保真与 1,000 句盲池 Top-1 语义找回率 `R@1 >= 85%`、`RT z_god >= 0.85`、Role-Swap 语义与词序判别、流畅度 `NonStutter >= 99%` 与上下文实体保真度 `EntityRecall`。

参考知识库文档：`kb/modular_bicameral_architecture.md`、`kb/phase4_v35_dual_track_bidir_50k_093.md`、`kb/graveyard/grave_causal_ar_flow_exposure_bias_collapse_092.md`、`kb/graveyard/lookback_pos_emb_shortcut_and_st_jacobian_trap.md`、`kb/049.md`。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### Track 1：质量与消融实测证据
1. **本地 CPU 单测（Part A + Part B，变更前/合入前单次通过）**：
   - `HF_HUB_OFFLINE=1 PYTHONPATH=. .venv/bin/python -m unittest -v tests/test_phase4_v4_anchor_flow.py`：**5/5 PASSED (`0.221s`)**
   - `HF_HUB_OFFLINE=1 PYTHONPATH=. .venv/bin/python -m unittest -v tests/test_verify_phase4_v4_anchor_50k_task_094.py`（双导入覆盖）：**3/3 PASSED (`2.494s`)**
2. **Colab A100-SXM4-40GB 50k 两臂对比实测（`steps=10000`, `batch=128`）**：
   - 零泄露验证：`max_slot_subspace_leak = 5.36e-07` (`< 1e-5`)
   - **`v4_k4_anchor_clean` (4-round)**：`CharAcc=57.2%` (`66.8%` Ora, `Long=41.4%`, `BigramF1=0.620`), `RT z_god=0.864/0.802`, `Val-1000 Sem R@1=95.4%`, `EntityRecall=50.0%`, `NonStut=97.8%`, `Cavity85=0.404`
   - **4-round vs 1-round 消融**：4-round (`57.2% / Bigram 0.620 / RT 0.864 / SemR@1 95.4% / Ent 50.0%`) 全指标优于 1-round (`55.6% / Bigram 0.602 / RT 0.849 / SemR@1 93.3% / Ent 47.2%`)
   - **`v4_k4_anchor_cavity` (4-round)**：`CharAcc=48.9%` (`66.4%` Ora), `BigramF1=0.610`, `RT z_god=0.865/0.802`, `Sem R@1=94.7%`, `Cavity85=0.498`, `NonStut=97.6%`（`val_oracle=66.4%` 暴露出 `AnchorV4ChunkLengthPredictor` 直接读取未归一化球面缩放向量导致 `len_loss=0.2764` 未收敛）
   - **未达标的 3 项具体缺陷**：`NonStut=97.8% < 98%/99%`；长难未见中文句（33–48字）与 Role-Swap (`70.0%`) 仍出现局部错字汤；`EntityRecall=50.0%` (`mean_p_copy=0.120`)。

### Track 2：交付与算力追踪
- **GitHub Commit**：`3cd1c6c` (`main`, 4 files: `model/phase4_v4_anchor_flow_cuda.py`, `evals/verify_phase4_v4_anchor_50k.py`, `tests/test_phase4_v4_anchor_flow.py`, `tests/test_verify_phase4_v4_anchor_50k.py`)
- **Drive 归档**：`gdrive_catclever:hollyshit/evals/p4_v4_anchor_50k/`（含 `phase4_v4_anchor_report.md/.json`、`p4_v4_anchor_run.log`、双臂 194.8 MB `.pt`）
- **Colab 自动停机核验**：`/root/p4_v4_anchor.status = DONE_VERIFIED_STOPPED 2026-12-08T11:10:02Z`，`Active assignments: 0`, `Usage rate: 0.00/hr`，余额 `1226.52 CU`（累计消耗 `16.12 CU`）。
