---
id: drift_arena_deltanet_surprise_switch_and_live_demo_154
title: drift_arena Phase B：窄感知 + Surprise 误差脉冲 + GatedDeltaNet 生态擦写小架构与同屏实时对战看板
status: backlog
priority: high
tags:
- drift-arena
- gated-deltanet
- ecological-heuristics
- live-demo
- standalone-ready
session: null
---

### 背景与前置依赖
承接 `drift_arena` Phase A（需在非平稳环境与 `#147` 防作弊裁判台就绪后顺序执行），构建消费级本地机器毫秒级运行的**三层认知解耦轻量架构**，并提供直观处刑巨无霸大模型的 **Split-Screen 同屏实时对战看板**。
- **必读知识库参考**：
  - `model/phase5_v6_reasoning_deltanet.py` & `kb/phase5_v6_scheme_b_109b_multihop_breakthrough.md`（纯线性 `0% Transformer` `GatedDeltaNet` 状态更新内核）；
  - `code_anchor/protocol.py` & `kb/p1_ug_role_frame_prototype_verification_133.md`（`K_e = 4 × 256-D` 结构槽隔离思想）；
  - `kb/phase5_v63_right_brain_baseline_audit_149.md`（**关键墓地警示**：`GatedDeltaNet` 隐状态 $h_t$ 本身携带高信噪比判别力，严禁在 $h_t$ 后接重型连续 Flow + 噪声 Top-1 Scorer 读出头把判别力丢掉，必须采用直接结构化/轻量门控读出）；
  - **可拆仓薄封装原则**：通过单一 `drift_arena/core/deltanet_kernel.py` 薄适配层封装（或内聚极简纯 PyTorch `GatedDeltaNet` 核心算子），确保需要对外开源时 `drift_arena/` 可脱离母仓一键独立打包。

### 核心交付要求
1. **三层物理隔离认知解耦引擎 (`drift_arena/agent/`)**：
   - **层 1（无历史窄感知器）**：每步仅将当前单轮观测提纯为结构化线索槽特征，**物理切断历史上下文输入**，根除感知层面的前摄脑补；
   - **层 2（底层客观约束与 Surprise 预测误差脉冲器）**：显式维护预期状态与客观反馈残差 $e_t = \|\Sigma_{t+1}^{\text{obs}} - \hat{\Sigma}_{t+1}\|$ 及在线波动率比值（Surprise Spike Detector），绝不允许用语言概率掩盖客观预测失败；
   - **层 3（$O(1)$ `GatedDeltaNet` 状态流 + 生态节俭启发式重置门控）**：平时低误差态屏蔽 70% 随机伪相关噪声、仅累积高诊断力线索；当底层 Surprise 脉冲突破阈值时，瞬间触发 **Delta 硬擦除门控（Fast-and-Frugal State Reset）** 清空过期信念，2~3 步内锁定新规则（遵循 `#149` 采用直接轻量读出头）。
2. **四方盲测硬核成绩单**：
   - 在 `Blind_Heldout_Rule_Families` 上同台对比：`认知解耦小架构` vs `推理大模型 (<think>)` vs `B_EnumSearch` vs `B_SlidingWindowStats`（汇报累积得分、规则切换恢复步数 Adaptation Lag、95% Bootstrap CI、单步延迟 `<15ms` 与算力/Token 成本比）。
3. **Split-Screen 同屏实时对战看板 (`drift_arena/live_demo.py`)**：
   - 单命令启动可视化同屏演示（支持实时推理或真实评测轨迹回放对比）：左屏滚动推理大模型数千字 `<think>` 被旧上下文锚定带偏现场，右屏实时绘制 **Surprise 预测误差脉冲 → 状态擦除门控亮起 → 极速收敛新规则** 的同步对比曲线。

### 验收标准（0-CU 本地验证）
- 单元测试验证无历史窄感知物理隔离（改变历史不改变单步感知帧输出）、Surprise 脉冲触发硬擦除门控行为、MPS/CPU 单步推理延迟 `< 15ms`；
- 在严格盲测集上显著击败 `B_EnumSearch`、`B_SlidingWindowStats` 与上下文累积型 LLM 基线，并跑通同屏对战 Demo。
