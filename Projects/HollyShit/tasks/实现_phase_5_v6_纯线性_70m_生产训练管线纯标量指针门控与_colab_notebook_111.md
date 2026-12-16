---
id: 实现_phase_5_v6_纯线性_70m_生产训练管线纯标量指针门控与_colab_notebook_111
title: 实现 Phase 5 v6 纯线性 70M 生产训练管线、纯标量指针门控与 Colab Notebook
status: completed
priority: medium
tags: []
session: conversation://65b02f14-c057-4f1a-b740-e0ebab41e207
---

# 实现 Phase 5 v6 纯线性 70M 生产训练管线、纯标量指针门控与 Colab Notebook

## 任务目标与背景
落地 Phase 5 v6 (`gated_deltanet_ptrgen`, `d_model=512`, ~70M 纯线性 0% Transformer 右脑) 1.6M 底座 + 中英 CoT 正式生产训练管线与 Colab Notebook：
1. 在 `model/phase5_v6_reasoning_deltanet.py` 升级：
   - `LatentPromptPointerHeadV6` 新增 `pure_scalar_gate: bool = False`（生产档启用 `True`，仅输入 `[level_emb, ptr_max_prob, ptr_entropy, sink_prob, top1_top2_margin]`，消除实体向量过拟合，保持历史 `14/14` 测试 100% 兼容）；
   - 强化 CUDA BF16 数值护栏（关键状态矩阵与指针 softmax 严守 `_fp32_guard`），新增 `export_phase5_v6_safetensors` 与 `load_phase5_v6_planner` 生产导出/加载工具。
2. 新建 `training/train_phase5_v6_reasoning_cuda.py`（严格零 `evals.` 反向引用 `#108`，单向导入 `training.infra.bicameral_runtime_utils`）：
   - 双源混采：`70-75%` 既有 `omni_knowledge_corpus.jsonl` + `corpus_planb_50k.jsonl` (`need_think=False`，支持中文过采样拉向 ZH:EN ≈ 55:45) + `25-30%` `reasoning_cot_v6.jsonl` (`need_think=True`，兼容统一 JSONL Schema)；
   - 严格 Val-1000 去重、`#039` 纯 Prompt `FrozenKnowledgePool`、`#098` `g_mean/g_std` 坐标锁、`Principal-128` QR 基、BF16 + 异步预取吞吐优化、`--save_every 500` 原子滚动断点、`10k/25k/50k/75k/100k` 里程碑闭环中英品鉴 + `#107` 严苛五门基准评测。
3. 新建 `notebooks/HollyShit_Phase5_v6_Reasoning_1p6M.ipynb` 与 `tests/test_train_phase5_v6_reasoning.py` 完成全链路 CPU 单元测试与 BF16/续训/导出验证。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量验证（双轨实证）
- **零倒挂依赖检查**：`rg -n "from evals\.|import evals\.|from experiments\.|import experiments\." model/ training/ scripts/build_phase5_v6_reasoning_corpus.py` 返回 **0 匹配**（`ZERO_INVERTED_IMPORTS_OK`）。
- **合并后规范单元测试（单次执行）**：
  - 命令：`.venv/bin/python -m unittest tests/test_phase5_v6_reasoning_deltanet.py tests/test_train_phase5_v6_reasoning.py -v`
  - 结果：**`Ran 20 tests in 14.569s — OK`**（`20/20 PASS`，覆盖 `pure_scalar_gate=True` 零实体向量依赖与 BF16 安全、`d_model=512 (4/4/4)` **`68,566,517` (`68.57M`)** 参数且 0% Transformer 自注意力、双源 72% Base + 28% CoT 混采、`#039` 纯 Prompt 池隔离、3 步端到端 CPU 训练 + 原子续训 + `#098` `g_mean/g_std` 锁定 + `.safetensors` 导出重载 + Colab Notebook JSON 契约）。

### 2. 交付跟踪
- 更新文件：`model/phase5_v6_reasoning_deltanet.py`、`tests/test_phase5_v6_reasoning_deltanet.py`
- 新增文件：`training/train_phase5_v6_reasoning_cuda.py`、`notebooks/HollyShit_Phase5_v6_Reasoning_1p6M.ipynb`、`tests/test_train_phase5_v6_reasoning.py`
- 即将提交推送至 `origin/main` 并派发 `colab` 子代理在云端构建 `reasoning_cot_v6.jsonl` 与启动正式训练。
