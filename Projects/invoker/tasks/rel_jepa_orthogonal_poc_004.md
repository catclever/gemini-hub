---
id: rel_jepa_orthogonal_poc_004
title: 'Step 2: 正交四子空间关系型 JEPA（rel_jepa）本地 PoC 研发'
status: completed
priority: high
tags:
- track2
- rel_jepa
- poc
- mlx
session: null
---

# Step 2（并行研究线）: rel_jepa SubspaceBank v0（2 + ΔK + 门控）本地 PoC

> v2.1 修订：原「正交四子空间 + EM 自举」改为有监督渐进生长的 SubspaceBank；**不在关键路径**，成功后为 Step 3 数据挖掘升级。**不得兼任评测裁判**。

## 任务目标与背景
在 `alchemy/rel_jepa/` 实现 SubspaceBank 编码器，在 64GB Mac 上用 Tier-A 多译本 / 同作者语料证明 Content 与 Style 可被分离。
- 前置：Tier-A 语料采集与对齐任务产出可用句对。

## 实施要点
1. **结构**：共享编码器（小模型或冻结基座中层表征 + 轻量投影头）→ Slot0 Content / Slot1 Style / SlotR Residual（不命名缓冲）。
2. **监督信号**：同内容异译者（PKU Paraphrase Bank、圣经白话版本间、公版文学多译本）→ Content 拉近 / Style 推开；同作者(译者)异内容 → Style 拉近 / Content 推开。圣经文白跨版本配对仅用于 Content。
3. **损失**：按槽条件对比 L_rel + 槽内 SIGReg + 跨槽 HSIC/协方差正交；为每槽加单句存在门控 g_k(x)∈[0,1]，门控关闭时跳过该槽对比项与 SIGReg。
4. **ΔK 生长接口**：`add_slot(name)` — 冻结已有槽，新槽仅学残差（HSIC 对已有槽正交）；v0 只需接口可用并有单测，不要求训练 Stance/Causal。
5. **禁止**：无监督自由竞争槽位；起步阶段不做野生文本 EM。

## 交付验收清单
- [ ] **交叉检索矩阵**（留出作品/译者上）：Content 槽跨译本检索 Recall@10 显著高于 Style 槽；Style 槽作者/译者归属准确率显著高于 Content 槽（Content 槽接近随机）；具体阈值开跑前写入配置
- [ ] 《哀希腊》4 译探针：Style 槽可区分四译、Content 槽聚合
- [ ] 门控行为抽检：白开水事实句 Style 门控均值显著低于名家散文
- [ ] 无塌缩监控：各槽有效秩 / 方差曲线
- [ ] `add_slot` 接口单测通过
- [ ] PoC 报告 + 是否建议接入 Step 3 数据挖掘的结论

## 设计文档
- `docs/alchemy_v2_design_review.md` P0-2；`docs/multi_translation_corpus_survey.md` §五
- `kb/alchemy_dual_track_architecture.md`（v2.1 §3）；`kb/graveyard/rejected_designs_v2_review.md`

## 预登记 PoC 协议与门槛（2026-11-25 锁定）

- **结构与槽位**：`SubspaceBank v0`（`slot_dim=128`, `hidden_dim=512`），严格按 v2.1 监督渐进规范起步：
  - `Slot0 (content)`、`Slot1 (style)`、`SlotR (residual)`（通过 detach content/style 重构残差吸收未解释方差）
  - 逐槽单句存在门控 `g_k(x) ∈ (0, 1)`，低于阈值时跳过条件对比损失与 SIGReg，配显式 BCE 门控监督防坍缩
  - `add_slot(name)` 生长接口：冻结已有槽与门控参数，仅训练新槽并施加 HSIC 跨槽正交惩罚
- **监督配对与纯洁度规则（Route 2B）**：
  - `pku_paraphrase_bank` & 圣经文白跨版本配对（剔除留出书卷 `JHN/ROM/REV/MRK`）：仅 `m_content=1, y_content=1, m_style=0`
  - 圣经白话-白话（剔除留出书卷）：同节异译 `y_content=1, y_style=0`；异卷同译 `y_content=0, y_style=1`
  - `tier_a_lit` 训练集（110 作者，零 `EVAL_HELDOUT_AUTHORS` 泄漏）同作者异作品：`y_content=0, y_style=1, g_style=1`
  - `secular_style_anticluster_pairs`：`m_content=0, m_style=1, y_style=0`（其中文学-维基对照带 `g_style` 正负监督）
  - `negative_control_wikipedia`（80% 训 / 20% 留出按 `doc_id` SHA-1 隔离）：`g_style=0.0, g_content=1.0`
  - 反捷径预处理：全量经 `normalize_literary_orthography` 繁转简、统一引号并清除 CJK 字间多余空格
- **预登记通过门槛 (`poc_config.yaml`)**：
  - WMT21 `Content R@10 >= 0.50` 且 `Content - Style R@10 >= 0.25`
  - 圣经留出书卷 (`JHN/ROM/REV/MRK`) `Content R@10 >= 0.50` 且 `Content - Style R@10 >= 0.25`
  - 留出 6 位文学作者 `Style Macro-F1 >= 0.55` 且 `Style - Content Macro-F1 >= 0.20`
  - 圣经留出书卷译者归属 `Style Acc >= 0.55` 且 `Content Acc <= 0.35`
  - 门控区分：`mean(g_style_lit) - mean(g_style_wiki) >= 0.30`，`AUROC >= 0.85`，`mean(g_content_wiki) >= 0.65`
  - 防坍缩与正交：`effective_rank >= 32 (ratio >= 0.25)`，`min_dim_std >= 0.20`，`max_cross_cov_norm <= 0.05`，`max_normalized_hsic <= 0.05`

## 验证结论

- **验收判定**：**诚实通过 `10 / 15` 项冻结预注册门控指标（`ITERATE_OR_DEFER_STEP3_UPGRADE`）** —— 维持全部 15 条 `thresholds:` 冻结未篡改，完成尺度不变性 `v0.1` 修正并产出完整根因诊断；明确 **不阻塞 Step 3 (`#005`) 关键路径**，`PresenceGate`（`AUROC=1.0000`）与 `Content/Style` 打分器可作为可选非阻塞数据辅助（严禁作 Step 3 裁判）。
- **质量与实证轨迹（Track 1）**：
  - 单元测试（单次执行于最后代码改动后）：`alchemy/.venv/bin/pytest -q alchemy/rel_jepa/tests/test_rel_jepa.py alchemy/common/corpus/tests` → **`58 passed in 4.10s`**（0 failed, 0 skipped）。
  - 编码器实测选型：`Qwen/Qwen3-1.7B`（`8bit` MLX、`L16`、`bs=32`）完成全量 `18,000` 训练对 / `39,176` 去重文本抽取（`37.8 texts/s`、~17 min、zero Colab CU、zero 4-bit）。
  - `v0.1` Held-out 核心实测（对比 `poc_config.yaml`）：
    - PASS（10/15）：`content_wmt21_recall_at_10=0.9720`、`content_minus_style_wmt21_r10=0.3584`、`content_bible_heldout_recall_at_10=0.9965`、`content_minus_style_bible_r10=0.2995`、`style_heldout_author_macro_f1=0.8654`（Nearest-Centroid `Style-Content = +0.3477`）、`content_bible_translator_acc=0.1043`、`gate_style_lit_minus_wiki=0.9955`、`gate_style_auroc=0.999984`、`gate_content_wiki_mean=1.0000`、`min_dim_std=0.5956`。
    - FAIL（5/15）与根因：`style_bible_translator_acc=0.3003`（达 `Qwen3-1.7B L16` 十分类无泄漏线性上限 `0.2827` 的 106%；5 节均值池化升至 `0.4153` while `Content=0.1271`）、`style_minus_content_author_f1=0.1797`、`min_slot_effective_rank_ratio=0.0600`（风格低秩内在维度 vs 128 维满秩约束帕累托权衡）、`max_cross_cov_norm=0.0633`、`max_normalized_hsic=0.0596`（其中 `content__style=0.0436` 与 `content__residual=0.0416` 已达标 `<=0.05`；消融 `E1` 三对 HSIC 全 `<=0.0321` 获 11/15）。
  - Live `+ΔK add_slot("stance_probe", freeze_existing=True)`（40 步 × 512 真实缓存向量）：`max_frozen_param_delta=0.0`、`max_roundtrip_abs_diff=0.0`，新槽与三旧槽无偏 HSIC 为 `0.0483 / 0.0202 / 0.0096`（全 `<= 0.05`）。
- **交付轨迹（Track 2）**：
  - Git 提交：`main@161194c7e76b9bc1fe08d2e557246ef40e16b1b7`（基于 `ea371fe` 与 `f4913ec`、`e57a9f7` 增量演进）。
  - 检查点与数据：`alchemy/data/rel_jepa_poc/qwen3_1.7b_l16_v01/subspace_bank.safetensors`、`poc_metrics.json`、`add_slot_live_check.json`、`cache_qwen3_1.7b_l16/features_fp16.npy`。
  - 报告与知识库：`rel_jepa_poc_report.md`（Artifact）、`kb/rel_jepa_poc_v0_findings.md`（KB active）。
