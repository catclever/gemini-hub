---
title: Alchemy v2.1 双轨架构与三基座物理契约规范
date: '2026-11-21'
supersedes: Alchemy v2 (2026-11-19)
description: Alchemy v2.1 修订规范（2026-11-21）：Step0.5 预检→Step1 三基座平等量化对比→Go/No-Go→Step3
  主线；rel_jepa 移出关键路径改为 SubspaceBank(2+ΔK+门控) 并行研究线；语料 Tier-A/Tier-B 隔离；Soft Clamp
  禁用全局 softplus 托底；独立裁判；三基座物理契约与 MLX 精度红线。
domain: architecture-ops
---

# Invoker / Alchemy v2.1 架构决策与铁律档案

> 完整蓝图：`docs/alchemy_v2_blueprint.md`；修订依据：`docs/alchemy_v2_design_review.md`；语料清单：`docs/multi_translation_corpus_survey.md`。

## 1. 工作区与算力
- 统一根工作区 `/Users/kael/workbench/magician`；新工程仅限 `alchemy/{common,sae_forge,rel_jepa}/`，历史脚本原样保留。
- 64GB Mac（MLX 推理、基座摸底、rel_jepa PoC）+ Colab Pro（L4/A100，PP-MSAE 与元丹炉训练）。

## 2. 修订后路线图（v2.1）
- **Step 0.5 可行性预检**：核实三基座现成 SAE 仓库存在性/层覆盖/格式；在实际部署权重（MLX 8-bit/bf16）上实测 Base→部署 SAE 迁移 FVU；核实 mlx-lm 对 Qwen3.5（Gated DeltaNet）与 Gemma 4（PLE / layer_scalar）的支持与类级 Hook 可达性。
- **Step 1 三基座平等量化对比**：Qwen3-8B 先行搭评测框架，再接 Qwen3.5-9B / Gemma 4；扫描全部 full_attention 层（不预设 L19/L23 语义）；预注册协议与冠军判定规则（见 §5）。主力底座**由 Step 1 结果决定**，无默认偏置。
- **Go/No-Go 决策门**：现成 SAE + 三道滤网 + 修正钳制是否达标 → 达标走 Step 3-Lite（现成切片 + 元丹炉），不达标才自训 PP-MSAE。
- **Step 3 主线**：数据主路径 = 作者/译者 ID + 语义反聚类 + Tier-A 多译本对齐；PP-MSAE 按消融阶梯（BatchTopK → +分区 → +套娃 → +热启动）；激活在线流式生成，不落盘缓存（4096 维 bf16 = 8KB/token）；元丹炉按作者划分留出 15% 评测。
- **Step 2 rel_jepa = 并行研究线（不在关键路径）**：成功一级即为 Step 3 数据挖掘升级一级。

## 3. rel_jepa SubspaceBank（2 + ΔK + 门控）
- **起步 2+1 槽**：Slot0 Content（多译本同内容拉近）、Slot1 Style（同作者/同译者拉近）、SlotR Residual（不命名缓冲，吸收未归类方差）。全部有监督，起步不做 EM。
- **渐进生长 +ΔK**：新监督数据到位时（如同事件多评论 → Stance），冻结已有槽，append 新槽，以 HSIC/协方差正交逼其只学旧槽无法解释的残差。
- **单句存在门控 g_k(x)∈[0,1]**：无信号的句子在该槽静默，跳过对比项与 SIGReg。
- **验收 = 交叉检索矩阵**：Content 槽跨译本检索高 / Style 槽跨译本检索低；Style 槽作者归属准 / Content 槽作者归属近随机。
- **下游接口恒定**：Content → B_content；选定非内容活跃槽 → B_Δ。
- **禁止**：无监督自由竞争槽位（必塌缩为话题聚类）；rel_jepa 同时担任数据挖掘与评测裁判。

## 4. 三基座物理契约与红线
- Qwen3-8B：36 层 Dense GQA（d=4096），零架构暗礁；Qwen-Scope SAE。
- Qwen3.5-9B：32 层 3:1 混合（3×Gated DeltaNet + 1×Full Attention），**只挂 full_attention 层 Block 输出，严禁挂线性递归层**；Colab 需 causal-conv1d + fla。
- Gemma 4：5:1 滑窗/全注意力混合，layer_scalar 门控，E2B/E4B 含 PLE；社区 SAE decoderesearch/gemma-4-saes。
- 跨端精度：Colab bf16；MLX 仅 8-bit 或 bf16，**严禁 4-bit** 做 SAE 钳制。
- Attention Sink 过滤：剔除前 2 位控制 Token 及范数 > 同层中位数 5× 的离群点；保留句中标点与转折虚词。

## 5. 评测与钳制规范
- **Step 1 预注册指标**：中文重构（FVU、拼接 ΔCE、死/过密特征比）；风格特征产出量（三道滤网后数量与纯度）；α 扫描曲线（话题泄漏率、4-gram 复读率、作者归属得分）；通用能力损耗（困惑度、指令遵循）。冠军规则先定后跑。
- **Soft Clamp 禁令**：禁止对未激活特征使用 `α·softplus(c−f)` 全局托底（在稀疏特征的 ~95% 未激活位置退化为常数向量 = v1 RepE）。合法方案：A 仅放大已激活特征；B 门限邻域托底（θ−δ < z ≤ θ）；C 标点/虚词位置先验掩码。Step 1 须以 A/B/C/原公式四组对照。
- **独立裁判**：文体计量作者归属分类器（留出作者真实文本训练）+ 人工盲评 + LLM 盲评；与训练数据挖掘完全解耦。

## 6. 数据纯洁度与语料分级
- 正例 100% 真人文本，严禁 LLM 正向合成风格正例。允许例外：Logic 层 KL 蒸馏所用的 LLM 生成提问（属提示词，非风格正例）。
- **Tier-A（可复现主力）**：PKU Paraphrase Bank、圣经多译本（公版版本）、译者卒年 ≤1975 的公版文学多译本、NIST08/WMT21（仅评测）。
- **Tier-B（本地私有）**：仅限公主本人提供的本地文件，置于 gitignored `data/private_local/`；原文与对齐句对不进 Git、日志、公开数据集或发布权重的数据卡。Agent 不得从影子图书馆检索、爬取或下载任何内容。入库三检：译者署名核对版权页、标点 OCR 完整性（破折号/省略号/分号）、出版年份 < 2022。
- **语料用途分流**：圣经文白跨版本配对只用于 Content；Style 只用白话版本间配对与个人译者对照；NIST08/WMT21/《哀希腊》仅评测，绝不进训练；PAWS-X 中文训练集、Chinese-STS-B 为机翻，禁止混入。
