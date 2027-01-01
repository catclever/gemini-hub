---
id: cog_autopsy_snr_stimuli_and_phase_cliff_151
title: cog_autopsy Phase A：零依赖包骨架、2×2×SNR 零字袋捷径心理物理学刺激集与外显相变/CoT劫持扫描器
status: backlog
priority: high
tags:
- cog-autopsy
- psychophysics
- standalone-ready
- zero-cu
session: null
---

### 背景与孵化隔离规范（摆法 A — 随时可一键拆仓开源）
在 `HollyShit/` 顶层建立完全自包含的平行独立子包 `cog_autopsy/`（大模型心理物理学信噪比相变与认知解剖台 Phase A），面向开源社区一键复现。
- **零母仓依赖硬红线**：`cog_autopsy/` 内部**严禁 `import model.*`、`training.*`、`evals.*` 或 `experiments.*`**；同时 `model/` 与 `training/` 严禁反向引用 `cog_autopsy/`。自带独立 `README.md` 与 `pyproject.toml` 依赖说明，确保随时可原样拷出 `git init` 独立开源而不泄露母仓架构。
- **来源上下文**：源自主架构脑暴（认知解剖祛魅流），承接并泛化 `kb/encoder_compositional_meaning_probe_077.md`、`kb/causal_llm_teacher_compositional_probe_078.md` 与 `kb/p1v3_crosslingual_proposition_probe_132.md`（参考实现 `experiments/zgod_chomsky_129/p1v3_crosslingual_proposition_probe.py`）。

### 核心交付要求
1. **2×2×SNR 心理物理学对立刺激矩阵生成器 (`cog_autopsy/stimuli/`)**：
   - 构建双任务族：**族 A（命题角色与句法反转绑定）** 与 **族 B（多主体嵌套信念归属 ToM）**；
   - 四象限因子设计：`[顺统计先验 vs 逆统计先验] × [常规表层语序 vs 被动/跨从句反转构式]`，叠加连续信噪比干扰阶梯 $\gamma \in [0, 1]$（嵌套深度与同域干扰子句负载）。
2. **墓地防作弊自检门禁（融合 `kb/graveyard/ranking_data_lexical_overlap_shortcut_080.md` & `rule_defined_struct_pooling_forced_repulsion_trap_076.md`）**：
   - 正负对立项必须严格保持 **`100%` 字面词袋重叠**（Unigram/Bigram 词袋余弦差 `< 1e-6`）；
   - 内置零参数词袋基线 (`B_BagOfTokens`) 与表层首尾位置启发式基线 (`B_SurfacePosRule`)，强制校验其在全 SNR 梯度上的平衡准确率恒等于 `50.0%`（零捷径泄漏）。
3. **外显相变断崖与 CoT 先验劫持扫描器 (`cog_autopsy/scanner/`)**：
   - 支持一键接入本地 HuggingFace Causal LLM（及可选 `<think>` 开关对照）；
   - 拟合心理物理学 S 型相变曲线 $P(\text{correct} \mid \gamma)$，自动标定**表征脱钩相变阈值 $\gamma^*$**、反先验系统性倒置率（`< 15%` 区间）及 **CoT 先验劫持膨胀指标（Prior-Hijacking Ratio：开启 `<think>` 后在 $\gamma > \gamma^*$ 区间的错误合理化率与 Token 消耗增幅）**。

### 验收标准（0-CU 本地验证）
- `pytest tests/test_cog_autopsy_stimuli.py` 全绿：验证 100% 词袋平衡、`B_BagOfTokens` / `B_SurfacePosRule` 恒为 `50.0%`、以及 `0` 母仓内部模块导入（AST import 静态扫描守卫）；
- 本地跑通至少 1~2 个开源模型（如本地缓存的 `Qwen2.5` / `Qwen3` / `Gemma-3`）并产出结构化 JSON 相变报告。
