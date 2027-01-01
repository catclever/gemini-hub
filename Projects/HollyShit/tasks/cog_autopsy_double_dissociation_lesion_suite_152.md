---
id: cog_autopsy_double_dissociation_lesion_suite_152
title: cog_autopsy Phase B：逐层正交子空间提取、双分离激活损伤手术（Lesioning/Patching）与一键出图管线
status: backlog
priority: high
tags:
- cog-autopsy
- lesioning
- mechanistic-interp
- standalone-ready
- zero-cu
session: null
---

### 背景与前置依赖
承接 `cog_autopsy` Phase A（需在其刺激集与外显扫描器完成后顺序执行），直接掀开开源大模型残差流做神经科学式**双分离探针与因果子空间损伤手术（Double Dissociation & Causal Subspace Lesioning）**，把外显相变断崖与内部表征覆写机制串成完整实锤链条。
- **必读知识库参考**：`kb/p1_token_role_linear_probe_079.md`（跨构式线性探针反转诊断）、`kb/p1v3_crosslingual_proposition_probe_132.md`（T5 逐层跨句式探针）、`kb/graveyard/grave_parametric_r1024_manifold_denoiser_and_product_vq_139.md`（MPS↔CPU `float64` 分离转换铁律）。
- **隔离红线**：保持 `cog_autopsy/` 100% 零母仓代码依赖（严禁导入 `model/` 或 `training/`）。

### 核心交付要求
1. **逐层正交双子空间提取器 (`cog_autopsy/subspace/`)**：
   - 在完全不相交词汇划分（Disjoint-Vocab Split，杜绝词汇记忆泄漏）下，从残差流 $L_0 \dots L_N$ 提取并正交化两组低维投影子空间：
     - **$U_{\text{surf}}$（表层捷径子空间）**：编码相对位置相位与局部高频词共现先验（句式内高分、跨句式反转方向）；
     - **$U_{\text{struct}}$（抽象结构子空间）**：跨主动/被动/从句翻转与零词汇重叠依然保持不变的真实角色/信念绑定方向。
   - **数值安全红线（`#139`）**：SVD / 正交投影涉及 `float64` 时，严禁在 Apple MPS 张量上耦合调用 `.to(device='cpu', dtype=torch.float64)`，必须先 `.cpu()` 再在纯 CPU 上转型计算。
2. **双分离因果干预引擎 (`cog_autopsy/lesion/`)**：
   - 基于 PyTorch Forward Hooks 实现两项反向手术：
     - **损伤手术 A（切除 $U_{\text{surf}}$）**：零化关键层表层共现投影，量化原本 `>90%` 顺先验题的失明崩塌幅度；
     - **激活嫁接手术 B（回补 $U_{\text{struct}}$）**：在 `<15%` 的反先验崩塌区，仅在目标层注入无先验冲突同构句的低维 $U_{\text{struct}}$ 激活，量化外显决策翻转恢复率，精确定位“真实结构信号在第几层被统计先验覆写淹没”。
3. **一键出版级相变与损伤出图 CLI (`cog_autopsy/cli.py`)**：
   - 单条命令输入 HF 模型名，输出双联核心图（左：SNR 相变断崖与 CoT 劫持曲线；右：逐层双分离探针与因果切除/回补翻转热力图）及完整 Markdown/JSON 拆解报告。

### 验收标准（0-CU 本地验证）
- 单元测试覆盖正交性校验（$\|U_{\text{surf}}^\top U_{\text{struct}}\|_F < 10^{-5}$）、Hook 挂载/卸载零状态残留、MPS/CPU `float64` 安全转型及零母仓依赖静态检查；
- 本地实测开源模型产出完整相变+双分离手术图表与可复现报告。
