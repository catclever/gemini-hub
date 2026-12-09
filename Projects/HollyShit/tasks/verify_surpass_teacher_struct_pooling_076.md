---
id: verify_surpass_teacher_struct_pooling_076
title: 超越五师句向量结构化池化（Multi-Moment / Role-Query + 正交分舱）快测实验
status: completed
priority: high
tags:
- phase1-v2
- plan-b
- pooling
- surpass-teacher
- eval
session: 6e45ffe9-30c2-4d54-88b7-3eefd7da8f9a
---

# 超越五师句向量结构化池化（Multi-Moment / Role-Query + 正交分舱）快测实验

## 任务目标与背景
Design, implement, and execute Quick Test (`evals/verify_surpass_teacher_struct_pooling.py` + `dev_tests/test_surpass_teacher_struct_pooling.py`) on frozen P1 v2 `step_16000` (`992-D` semantic complement) comparing arithmetic Mean Pooling (`s_pool`/`z_god`) and offline `BAAI/bge-large-zh-v1.5` / `thenlper/gte-large-zh` teachers against three non-commutative structural pooling heads (`MultiMomentPoolingHead`, `RoleQueryAttentionHead`, `HybridRoleMomentHead`) trained purely self-supervised on `corpus_planb.jsonl` `train` split (non-flipped span swaps, negation flips, ternary ordered semantic landmarks, positive token-dropout InfoNCE + VICReg whitening), evaluated on unseen `val` perturbations + unseen Hard Adversarial Triplets + Plan B ordered-slot reconstruction A/B probe.

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量与功能验证 (Quality & Functional Verification)
- 语法编译检查：`PYTHONPYCACHEPREFIX=/tmp/pycache python3 -m py_compile evals/verify_surpass_teacher_struct_pooling.py dev_tests/test_surpass_teacher_struct_pooling.py` 退出码 `0`。
- 单测执行（复用 `dev` 沙盒单次执行实证）：`PYTHONPATH=/Users/kael/workbench/HollyShit .venv/bin/python3 -m unittest dev_tests.test_surpass_teacher_struct_pooling_task_076 -v` 实测 **`Ran 4 tests in 1.975s — OK`**（4/4 全部通过，覆盖 992-D 正交补空间零泄露校验、无倒字正序词块互换与极性翻转生成器、三类池化头 MPS/BF16 梯度安全及小批量收敛分离度）。
- 端到端实测结果（基于 `charencoder_pt_v2_step_16000` + 本地离线 `BAAI/bge-large-zh-v1.5` & `thenlper/gte-large-zh`）：
  1. **零参数原生态探针**：992-D 补空间 1 阶斜率矩 `m1(h_perp)` 在 12 组未见主宾互换句对上将余弦从 `z_god` 的 `+0.9883` 直接压至 **`+0.0529`**（32-D 泄露上限仅 `5.78e-6`）；
  2. **正面超越大厂教师**：在 12 道未见「魔鬼对抗三元组」盲测上，`BAAI/bge-large-zh-v1.5` 胜率仅 **`8.3%` (1/12)**、`thenlper/gte-large-zh` 仅 **`16.7%` (2/12)**、`P1 z_god` 仅 **`8.3%` (1/12)**；而自监督 1,000 步的 `MultiMoment` / `HybridRoleMoment` 达到 **`66.7%` (8/12)**（合体向量 `α=0.40/0.50` 达 **`50.0% ~ 66.7%`**），在 300 条未见 `val` 上保持 **`100.0%`** 语义检索的同时将 900 选 1 硬干扰检索从 **`53.7%` 提升至 `98.3%`**；
  3. **方案 B 左脑指路增益**：参数对齐的有序槽位探针 `B1 (+RoleStruct)` 相比 `B0 (MeanPoolOnly)` 在未见主宾互换句对上的生成轨迹区分度提升 **`+77.4%`**（`0.0496 -> 0.0880`）。

### 2. 交付与环境流向 (Delivery & Environment Trace)
- 新增独立验证脚本与单测：[verify_surpass_teacher_struct_pooling.py](file:///Users/kael/workbench/HollyShit/evals/verify_surpass_teacher_struct_pooling.py)、[test_surpass_teacher_struct_pooling.py](file:///Users/kael/workbench/HollyShit/dev_tests/test_surpass_teacher_struct_pooling.py)（零改动生产模型与训练代码，零触碰用户运行中的 Colab 训练会话）。
- 实验报告产物：`report_076.md` / `report_076.json`（位于当前会话 `scratch/surpass_teacher_076/`），并已沉淀至知识库 `kb/surpass_teacher_noncommutative_pooling_verification_076.md`。

## 复盘更正（用户评审后）
- 结论降级：「超越老师」不成立。训练目标由手写规则 + 强制负余弦定义，且测试动词与生成器同源，66.7% 偏乐观；双重否定、被动/话题化、换主宾+改写均未覆盖。
- 唯一可靠结论：实验一（零参数）证明 `h_tokens` 保留语序、算术平均将其抵消。
- 训练出的三个池化头从未落盘（脚本无 `torch.save`），按用户决定废弃。
- 已记入 graveyard：`graveyard/rule_defined_struct_pooling_forced_repulsion_trap_076.md`。

- 按用户指令已彻底清理删除未提交脚本 `evals/verify_surpass_teacher_struct_pooling.py`、`dev_tests/test_surpass_teacher_struct_pooling.py` 及 `scratch/surpass_teacher_076/` 临时报告产物。
