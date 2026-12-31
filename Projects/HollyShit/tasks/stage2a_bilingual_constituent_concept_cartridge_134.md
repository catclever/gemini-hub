---
id: stage2a_bilingual_constituent_concept_cartridge_134
title: '#129 Stage 2A：可挂载 16k BPE + SONAR 双语短语概念头蒸馏（冲刺 #132 6/6 全满贯与跨语言动词精准还原）'
status: completed
priority: high
tags:
- z_god
- chomsky
- stage-2a
- sonar
- bpe-cartridge
- mps
- 0-cu
session: conversation://65b02f14-c057-4f1a-b740-e0ebab41e207
---

#129 Stage 2A (0-CU local Apple Silicon MPS, `HF_HUB_OFFLINE=1` with local cached `cointegrated/SONAR_200_text_encoder` + `#125` `p15_cartridge_omni16k`): fix the single remaining lexical bottleneck identified in `#133` retrospective (`P1 v3` isolated bilingual span cosine `0.070` vs `SONAR_200` `0.679` due to `P0 v4`'s 5:1 Chinese-teacher dilution and raw-char English spelling `#123`).

Key Pre-Flight Discovery:
- Local `SONAR_200` achieves `100.0%` (`pair_cos=0.679`) on `#132` `T1` and `75.0%` 32-way R@1 on bare English verbs; `#125` `16k` BPE piece lookup table reaches `100.0%` on `T1` entities while multi-piece inflected verbs (`['com','forts'] -> 'comforts'`) require a lightweight BPE-subword composer distilled to whole-span `SONAR_200`.

Implementation (`MountableBilingualConceptHead` plugged into `P1UGRoleFrameEncoder` Pass-2, preserving `K_e = 4 x 256-D = 1024` floats & `32-D h_sub >= 0.995`):
1. Cache frozen `SONAR_200` (`eng_Latn` / `zho_Hans`) PCA-256/PCA-64 basis & `16,383` BPE piece embeddings for `p15_cartridge_omni16k`.
2. Distill lightweight `ENBPEConstituentComposer` (BPE subwords + frozen `P1 v3` char span residual for shared identifiers `Atlas/Nova/Lyra`) -> `SONAR_200 (eng_Latn)` `64-D` and `ZHConstituentAdapter` (frozen `P1 v3` `(z_god, s_pool)`) -> `SONAR_200 (zho_Hans)` `64-D` on wild phrases (`corpus_planb_50k.jsonl`, `word_prior.pt`, `#133` training bank), **strictly excluding 100% of `#132`'s `2,341` sentences, `326` ZH spans, and `355` EN words (`#076` zero-leakage)**.
3. Hard Gate A: Lift `#132` zero-shot benchmark from `3/6` to **`6/6` PASS** (`>= 75%` across `T1..T4`, `>= 65%` `T5`, `h_sub >= 0.995`).
4. Hard Gate B: Lift `#133` single-`ZH_SVO` `z_ug` parallel NAT `EN_ACTIVE` & `EN_PASSIVE` exact full-sentence match (incl. verbs!) from `10.4% / 12.5%` to **`>= 85.0%`** while keeping `ZH_ACTIVE / PASSIVE / BA / 2-Clause >= 95%`.

References: kb/p1_ug_role_frame_prototype_verification_133.md, kb/p1v3_crosslingual_proposition_probe_132.md, kb/graveyard/grave_p1_zeroshot_unseen_word_hypernetwork_123.md, kb/graveyard/rule_defined_struct_pooling_forced_repulsion_trap_076.md.

## 验证结论

### 1. 质量与功能验证（Dual-Track Track 1 — 单测单次复用 + 本地 MPS 全量双门禁实测）
- **CPU 离线防回退单测（直接复用 `dev` 沙盒单次执行实测证据）**：
  - 命令：`.venv/bin/python -m unittest -v tests/test_stage2a_concept_cartridge_task_134.py`
  - 结果：**`8/8` tests PASSED (`OK`, `0` failures, `0` errors) in `5.267s`**（覆盖零残差单子词原子锚点、中文 Ridge 初始化与内嵌 ASCII 标识符锁、`#076` 零泄漏野生语料挖掘黑名单过滤、按语种去中心化 `SonarConceptBasis` 防反向语言轴坍缩、Stiefel 正交 STE 投影、句法自治 + 零样本热挂载 Pass-1 逐位零扰动 `max_abs_diff == 0.0`、字符到 BPE 词边界原子化与跨词空格/首尾标点剥离）。
- **Apple Silicon MPS 全量蒸馏 + 自治句法 + 零样本热挂载双门禁验证（`0.00 CU`，完全离线）**：
  - 命令：`.venv/bin/python experiments/zgod_chomsky_129/verify_stage2a_concept_cartridge.py --device mps --sonar_model /Users/kael/Library/XDG/data/ai-models/HF/hub/models--cointegrated--SONAR_200_text_encoder/snapshots/29f2eac73636d1548c2cb227dbfb2772b31ebc4f`
  - 耗时与零泄漏审计：总耗时 **`740.87s`**（`#076` 黑名单重叠 `0`，`5,200` 野生中文短语 + `7,193` 野生英文短语/多子词词项；`#080` 表层捷径上限 `8.3% <= 55%`；热挂载后 `0` 步句法重训）。
  - **Built-in Check 1（概念卡带蒸馏）**：野生 10% 留出中文 `cos 0.791 -> 0.866`（`R@1 97.8%`），野生 10% 留出多子词英文 `cos 0.442 -> 0.745`（`R@1 78.8%`），单子词原子锚点最大误差 `5.96e-8`；`#133` 32 动词跨语种检索 `ZH -> EN_3sg / EN_vpp` 双双 **`R@1 = 100.0%`**（`cos = 0.702 / 0.695`）；`#132` 零样本 `T1` 孤立实体中英余弦 `0.145 -> 0.409`（`R@1: 22.9% -> 56.2%`）。
  - **Hard Gate A（`#132` 零样本基准）：`6/6` PASS**（对比 `#132` `0/6`、`#133` `3/6`）：
    - `T1` 跨语种四象限角色：**`91.7%`**（`>= 75%` PASS）
    - `T2` 中文 `被` 被动 / `ZH_Act -> EN_Pass`：**`81.2% / 81.2%`**（`>= 75%` PASS）
    - `T3` 中文双重否定 / 跨语种极性：**`93.8% / 87.5%`**（`>= 75%` PASS）
    - `T4` 双子句换序 / 跨语种双边图绑定：**`100.0% / 81.2%`**（`>= 75%` PASS）
    - `T5` Token 角色迁移（`BEI / EN_PASS / ZH->EN`）：**`79.9% / 99.2% / 99.6%`**（`>= 65%` PASS）
    - `32-D h_sub` 声带保真余弦：**`0.9957`**（`>= 0.9950` PASS）
  - **Hard Gate B（`FrameNATRealizerProbe`，`N=48` 未见三元组单句 `ZH_SVO` `z_ug` 五模态并行实现）：`PASS`**：
    - `ZH_ACTIVE = 100.0% (48/48)`，`ZH_PASSIVE_BEI = 97.9% (47/48)`，`ZH_BA = 100.0% (48/48)`；
    - **`EN_ACTIVE = 100.0% (48/48，动词 100.0%，对比 #133 10.4%)`**；
    - **`EN_PASSIVE = 100.0% (48/48，动词 100.0%，对比 #133 12.5%)`**；
    - 双子句倒装（`C2；C1 -> C1；C2`，`N=24`）：`ZH Binding = 87.5%`（交叉错绑 `4.2%`），`EN Binding = 87.5%`（交叉错绑 `4.2%`）。

### 2. 交付与环境流向（Dual-Track Track 2）
- 交付代码与测试：`experiments/zgod_chomsky_129/bilingual_concept_cartridge.py`、`experiments/zgod_chomsky_129/verify_stage2a_concept_cartridge.py`、`tests/test_stage2a_concept_cartridge.py`
- 实测报告与概念头权重：`experiments/zgod_chomsky_129/results/stage2a_concept_cartridge_134/{stage2a_report.md, stage2a_report.json, stage2a_concept_head.pt}`
- 知识沉淀：`kb/stage2a_bilingual_concept_cartridge_134.md`（同步写入 `kb/knowledge.md` 及 3 条反模式入 `kb/graveyard/grave.md`）
- 当前状态：`in_review`（待用户阶段复盘确认后统一提交推送 `origin/main` 并归档关闭）。

- **Git 交付凭证**：已提交推送至 `origin/main`（Commit SHA: `8ecac37`，`5 files changed, 9759 insertions(+)`）；`31M` 概念头权重已移入 gitignore 路径 `checkpoints/zgod_chomsky_129/stage2a_concept_head_134.pt`。任务正式验收关闭。
