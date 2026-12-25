---
id: streaming_contextual_expert_residency_018
title: Milestone 4（方向 1）：权重空间动态虚室 — 流式满血读题与微专家按需驻留
status: completed
priority: high
tags:
- milestone-4
- contextual-sparsity
- clustered-moe
- streaming-prefill
- vram-saving
- training-free
session: conversation://1201f567-cf0d-4ef8-a256-e9904c9f1955
---

# Milestone 4（方向 1）：权重空间动态虚室 — 流式满血读题与微专家按需驻留

## 任务目标与背景
《虚室生白》方向 1（权重空间动态虚室）：将仓库早期 `contextual_sparsity/`（Prefill 后物理切片释放显存）与 `clustered_moe/`（离线神经元均衡聚类微专家）合体升级，打穿 Peak VRAM 与多轮换话题墙，实现免训练同步降低静态权重峰值显存与常驻显存 35%–42%。

核心构想：
1. 离线按激活协方差/权重结构将中深层 FFN 聚为细粒度微专家簇（分片落盘 `.safetensors`），UMA 显存内仅常驻 `Attention + 浅/末保护层 + <5 MB 质心路由器`。
2. 流式满血读题（Streaming Dense Prefill）：Prefill 按层从 NVMe 直读（`F_NOCACHE`，严守墓地反模式 3：UMA 绝不留双份后备权重），执行 100% 满血 Dense Prefill（严守反模式 2，保住 Fictional ICL），当场依据当前 Prompt 激活热力图与任务自适应稀疏曲线仅截留 35%–40% 唤醒神经元驻留显存，未唤醒分片当层释放（`mx.clear_cache()`）。
3. 紧凑稠密答题与话题漂移热唤醒：Decode 原生运行于物理瘦身 60% FFN 的小稠密矩阵（无缝叠 PLD `L <= 5`）；多轮对话仅在质心路由器检测到跨领域语义漂移时从 NVMe 热唤入新微专家簇并驱逐冷簇。
4. 目标：`Qwen3-8B Q4` 峰值与常驻权重显存双双从 4.29 GB 降至 ~2.6 GB，免训练零常识坍塌。

交接备注：来自会话 1201f567-cf0d-4ef8-a256-e9904c9f1955 讨论立项，排在方向 2（dynamic_kv_cache_sparsity）之后启动。
参考知识库：kb/asymmetric_sparsity_architecture.md、kb/qwen3_structural_pruning_laws.md、kb/graveyard/prefill_pruning_and_delta_sparsity.md。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论（双轨验收 — 待公主最终验收确认）

### 1. 质量与实证验证（Quality & Empirical Verification）
- **CPU 单元测试（沙盒一次性跑通）**：
  - `.venv/bin/python -m py_compile` 全部 8 个新建文件 `0 errors`；
  - `tests/test_streaming_expert_core.py`：**17/17 passed in 0.114s**（含 `mlx.nn.Module` `dict`-backed 构造、`64` 对齐共激活聚类 SwiGLU 恒等性 `<1e-5`、`alpha_l` 缩放、`base_prior` 融合、`F_NOCACHE + os.pread` 二进制分片无损回读与跨轮决策单测）。
- **Metal 真机集成测试**：
  - `tests/test_streaming_expert_mlx.py`：**2/2 passed in 2.642s**（验证原生 4-bit 分片拼接 Bit-Exact 与 `Qwen3-1.7B` 冷启动 Peak/Active UMA 实降及热唤醒）。
- **`Qwen3-1.7B` v2 (`96×64` 共激活分片库，导出耗时 `6.5s`) 冒烟**：
  - `Peak UMA`：`1.670 → 0.824 GB (-50.7%)`（`keep=0.60`）/ `0.778 GB (-53.4%)`（`keep=0.50`），SSD 流式 I/O `49–55 ms`；
  - `ICL` (`keep=0.60`)：**`100.0% (23/23, 8/8 Exact, 0 loops)`**；`Multi-Turn Drift`：T2 `100% (2/2)`、T3 跨英考古 `100% (7/7)`、T5 跨轮回溯 `80% (4/5)`。
- **`Qwen3-8B` Q4 (`192×64` 共激活分片库，导出耗时 `26.9s`) 主战场 5 大套件终测**：
  - **显存与速度**：Full Q4 (`4.291 GB wt / 5.032 GB Peak UMA / 52.0 tok/s`) vs `keep=0.55` (**`3.233 GB wt / 3.482 GB Peak UMA (-30.8%, -1.55 GB) / 67.7 tok/s (+30.2%)`**, SSD `237 ms`) & `keep=0.45` (**`2.988 GB wt / 3.242 GB Peak UMA (-35.6%, -1.79 GB) / 73.4 tok/s (+41.2%)`**, SSD `279 ms`)；
  - **44 事实 Fictional ICL 盲测**：`keep=0.55` 达 **`97.7% (43/44, Dev 95.7%, Holdout 100.0%, 13/14 Exact, 0 loops)`**（100% 追平 Full Q4！）；`keep=0.45` 达 `90.9% (40/44, Holdout 100%, 0 loops)`；
  - **5 轮跨话题热唤醒 (`keep=0.55`)**：综合召回 **`95.5% (21/22)`**（T1 `5/5`、T2 `2/2`、T3 英考古 `6/7`、T4 代码推理 `3/3`、T5 跨轮回溯 `5/5`），全程 Peak UMA `3.43–3.57 GB`；
  - **`8K` 双虚室联动 (`streaming_expert 0.55 + kv_sparsity 0.20 + PLD`)**：Active UMA **`3.462 GB`**（较满血 `8K` `5.42 GB` 降 **`-1.96 GB / -36.1%`**）、Peak UMA **`3.980 GB`**（较满血 `8K` `6.56 GB` 降 **`-2.58 GB / -39.3%`**）、KV **`266.3 MB (-77.6%)`**、8K 虚构捞针召回 **`100.0% (7/7)`**、Decode **`55.6 tok/s` (`3.49×`)**；
  - **短 Prompt 零上下文 Open-Gen 防复读边界**：`keep=0.75` 达 **`0/6` 复读 (`Q81=False`, `D2=0.829 / D3=0.915`)**、`keep=0.65` 为 `1/6` (`62.9 tok/s`)、`keep=0.55/0.45` 为 `4/6`，明确短 Prompt 零上下文开放生成需锁定 `keep >= 0.75`。

### 2. 交付与环境留痕（Delivery Trace）
- **新增代码模块**：`streaming_expert/{__init__,clustering,store,exporter,engine,eval_streaming}.py`、`tests/test_streaming_expert_{core,mlx}.py`（零修改现有已跟踪文件）；
- **评测报告产物**：`streaming_expert/outputs/qwen3_8b_e192_coact_q4_full.md`、`streaming_expert/outputs/qwen3_8b_e192_opengen_boundary.md`、`streaming_expert/outputs/smoke_qwen3_1_7b_v2_e96_coact_q4.md`；
- **知识库沉淀**：`kb/streaming_contextual_expert_residency_findings.md`；
- **Git 状态**：待公主验收确认后统一关单并安排 `ops` 提交推送。

### 3. 正式关单与远端同步留痕（2026-12-25）
- **知识库同步**：已记录正向定论 `kb/streaming_contextual_expert_residency_findings.md`、负向墓地 `kb/graveyard/streaming_expert_multiturn_prefill_and_code_floor.md` 与运维手册 `kb/playbook.md`。
- **README 更新**：已全新重写项目根目录 `README.md`，纳入双虚室实证总表、诚实避坑边界与全套快速复现命令。
- **Git 提交与推送**：Commit **`1dda1bd`**（`18 files changed, +12790/-62`：`kv_sparsity/`、`streaming_expert/`、`self_speculative/engine.py`、`structural_pruning/gemma4_ffn_pruner.py`、`tests/test_{kv_sparsity,streaming_expert}_{core,mlx}.py`、`README.md`）已推送至 `origin/main`（`https://github.com/catclever/Illmined.git`），工作树干净。
