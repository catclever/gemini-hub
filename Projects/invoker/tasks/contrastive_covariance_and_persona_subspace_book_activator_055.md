---
id: contrastive_covariance_and_persona_subspace_book_activator_055
title: 原研单书对比协方差与多维人设子空间书籍激活器（CCS + PaSS 路线）
status: completed
priority: medium
tags:
- research
- slot2
- cognition
- subspace
- book_activator
session: conversation://283acba8-9f0b-4820-870f-f00c47ab810d
---

# 原研单书对比协方差与多维人设子空间书籍激活器（CCS + PaSS 路线）

## 任务目标与背景
源自 2026-12-24 关于「单书认知层粗粒度书籍激活器（先解释、后干预）」的架构讨论与文献调研（Section 3）。

### 研究目标
借鉴 **Contrastive Covariance Subspaces (CCS, arXiv:2610.14025)** 与 **Persona Vectors (arXiv:2507.21509) / Persona Subspaces (PaSS, arXiv:2610.04676)**，不依赖 64K 词级 SAE，而是直接对单本原著在认知层（L15–L20）构造闭式/低秩「对比子空间书籍激活器」，验证其在免手工预拆概念前提下的解释力与生成干预能力。

### 核心参考路线
1. **CCS 对比协方差子空间（arXiv:2610.14025）**：用闭式对比方差目标（最大化单书前景方差 − λ × 通用背景方差，类 cPCA）剥离通用语法、文学语体壳 V_lit 与无关噪声，提取干净的低维认知前景子空间。
2. **Persona Vectors / PaSS 多维嵌套人设子空间（arXiv:2507.21509 / arXiv:2610.04676）**：将书魂/角色视角建模为多维嵌套子空间（通过 INLP 迭代零空间投影拆解正交子轴），支持实时监测（解释）与无重训推理期调制（干预），并验证多轮稳定性。

### 两阶段实验与验收硬约束
- **强制遵循 KB 协议**：严格落实 `kb/cognitive_feature_anti_lexical_shortcut_protocol.md`（剥离早层 L2–L6 词面专名分量 + 跨章节分散度审计 + 零原著词现代四形态盲测激活率，同步守住 story_tech / WMT21 硬死区）。
- **Phase 1（解释验证）**：以《小王子》全书为试金石，检验闭式对比子空间与 INLP 子轴在原著段落上的语义聚拢度，以及在零原著词现代问题上的激活区分度。
- **Phase 2（干预对照）**：接回 `exclude_spliced` 与倒 U 剂量约束，在双盲独立裁判下与现行 `#043/#046` Slot 2 对比对齐度、多轮一致性与连贯性；并评估将其作为前置纯净子空间与「慢时间尺度对比粗 SAE（SCALPEL + Persistent）」串联的可行性。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 开工前避坑审查补充（2026-12-24）

### A. 最致命的三个（决定 Stage 1 结论是否可信）
1. **背景集语体不匹配 → CCS 第一主轴会是「现代译本童话腔」**：`tier_a_lit` 训练集以明清白话/文言为主（`ming_qing 54,190 / wenyan 32,697`），`modern_literary` 仅 12,993、`translated_literary` 仅 2,206 且译者均为 1975 年前去世（老式译笔）。《小王子》现代中译本的译笔语体在背景中几乎不存在，对比协方差最大方向大概率是“现代翻译童话腔 vs 古典/民国文学”，而不是认知。对策：背景必须补「语体匹配」对照（书内情节/描写段作书内对照，和/或同语体译本童话寓言），并按 `#041` 提取 Rank-2 语体壳 `V_shell` 后再做 CCS。零 LLM 合成红线不变。
2. **“现代题 vs 技术/客观 AUC≥0.90”不能证明书籍特异性**：`#042` 的 `P_T` 已拿过 `AUC=1.000`，任何“人生/情感话题检测器”都能过。必须加两道特异性检验：(a) **非本书母题的人生价值题**（孝道、竞争、勇气、成功学等）作困难负例；(b) **第二本书对照**：同一流水线跑另一本书（认知取向明显不同），两套激活器子空间主角度/激活相关性必须显著分离，否则学到的只是“文学人生感悟”通用轴。
3. **训练分布≠推理分布**：激活器在“阅读原著段落”的表征上训练，推理却在“chat 模板包裹的用户短问/助手生成”上读出。必须在 `d_off_chat` 式 chat 模板包裹下评测，探针位置取 pre-splice（`u_end`，早于 Gearbox 软前缀），并检验书段→用户问句的迁移衰减。

### B. 统计与稳定性
4. **小样本过拟合**：整书约数百个段落，而残差 4096 维，协方差严重秩亏。CCS 必须用收缩估计（Ledoit-Wolf）或 Dual-Gram Woodbury 对偶形式，或先 PCA 降维；所有超参（λ、K、子空间维数）按**留章交叉验证**选择，严禁同章拟合同章评测。
5. **评测集复用泄漏**：24 道现代四形态题已在 `#042–#053` 反复调参使用。按 dev/test 拆分（λ/K 只在 dev 上选），或新建零原著词留出题。
6. **多随机种子稳定性**：SAE 特征“非规范单元”（Leask et al.）。Step 1B 粗激活器需 ≥3 个 seed，按匈牙利匹配余弦统计单元复现率，复现率低的单元不进解释面板。
7. **早层剥离可能误伤认知信号**：`L6` 已含上下文语义，4096→4096 Ridge 在小样本下会过度回归。用嵌入层/`L2–L3` 且强正则、交叉拟合；报告剥离前后方差保留率与盲测 AUC，并以专名替换不变性测试为主证据。

### C. 工程硬约束（历史已踩坑）
8. **池化**：排除 BOS/特殊 token/注意力汇聚点，加 `outlier_multiplier=5.0` 尖峰过滤（`#032`）；严格因果 `uniform_mean`（`#041`，弃用 `score_lme`）；长段落 vs 短问句的范数差异需归一化，门控读数口径与 `#043 raw_energy` 一致。
9. **硬死区校准集**：仅纯客观 `D_off`（含 chat 模板版）+ 风格平衡长故事中性对（`SCENE_SHELL_CALIBRATION_PAIRS`，`#041`）；`tier_a_modern_lit` 与书内中性句不得进入硬死区（`#041 C0` / `#043`）。
10. **层位**：读出层优先 `L15/L18`（`#042` 静态认知读出最优区，`#032` 立场承诺深度 0.40–0.61）；为 Stage 2 预留时避开 Slot 3 的 `L20/L22` 共层冲突（或走 `#048` 动态正交）。
11. **读出≠因果**：可解释读出方向不一定是有效干预方向。Stage 1 加一个零 API 费用的因果小检：沿子空间投影消融后，书段留出续写 NLL 上升、背景 NLL 不变。
12. **整书情节劫持**（`#045`）：整书含大量情节动作，跨章节复现的情节（星球间旅行）也能通过分散度约束。解释面板必须单独标记“纯情节单元”，Stage 2 不注入。
13. **极性不可由无监督识别**：同一单元会同时被“小王子观点”和“商人/国王反面台词”点亮（话题而非立场）。可用“说话人归属”（小王子/狐狸 vs 大人角色）作零人工标注的弱监督定极，留到 Stage 2 决策。
14. **原著全文来源与版权**：需确认整书全文来源（Cartridge 管线产物路径不在本沙箱可读范围内），现代译本属受版权保护的 Tier-B 私藏，只能放在 `vault/private_local/`，不得进 git。

## 轻装快跑版 Stage 1 调整定案（零阻塞推进策略，2026-12-24）

根据架构复盘，将上述 14 条避坑项全部转为**默认工程护栏或非阻塞伴随体检指标（Observability Metrics）**，不设任何前置数据阻塞：
1. **100% 本地现成资产零阻塞启动**：
   - **主书前景**：直接复用本地 `vault/sightings/value_tree_invariance/little_prince_r1/scene_reply_pairs.jsonl`（94 段原文）及 `vault/sightings/slot2_cognition_v2/acts/`（345 段预缓存激活），训练期完全屏蔽 `pos/neg/neutral` 标签（仅事后作白盒体检）；同时预留 `--book-path` 支持后续随时喂入任意 `.txt/.jsonl` 全书。
   - **语体干净背景**：直接从本地 `vault/corpora/tier_a_lit` 自动过滤 `register in {"modern_literary", "translated_literary"}`（自动剔除文言与明清白话，零成本消解古今语体错配），配合本地 `d_off_objective / d_off_chat` 与 `#041` `Rank-2 V_shell` 剥离；硬死区 `tau_k` 仅用纯客观 `D_off`。
   - **自动跨书对照**：直接从本地 `tier_a_lit` 抽样老舍《骆驼祥子》跑同一套激活器，顺手观测双书子空间分离度，无需额外找书。
2. **极简核心闭环（跑通优先）**：
   - **Step 1A**：收缩/对偶对比协方差 `CCS`（`L15/L18`）一步提纯 `16~24` 维前景认知子空间；早层（`L2/L3`）词面剥离做成一键消融开关（`on/off` 同场对比，用真数据说话）。
   - **Step 1B**：在前景子空间内训出 `K = 12` 粗稀疏激活器（同场输出双极轴与 `r=2` 小胶囊）+ 客观背景硬死区门槛 `theta_k`。
3. **一次运行产出一张解释体检表（不设死卡门禁阻碍迭代）**：展示 12 个粗认知按钮吸纳的原著句子、24 道零原著词现代题（chat 模板 `u_end` 读出）+ 世俗难负例 + `story_tech` 激活分布、以及双书分离度，看到鲜活面板后再快速迭代或推进 Stage 2 生成干预。

## Stage 1 实机运行记录与验收证据（2026-12-24）

### 工程与单测验证
- 新增正式模块：`orrery/book_activator.py`、`orrery/tests/test_book_activator.py`，并在 `orrery/__init__.py` 增加 PEP 562 延迟导出。
- 复用 `dev` 沙箱单测：`.venv/bin/pytest -q orrery/tests/test_book_activator_task_055.py` -> **`10 passed in 6.16s`**；`--smoke` 端到端 `2.05s` exit 0。
- 合并后核验：`.venv/bin/python -W error::RuntimeWarning -m orrery.book_activator --help`（exit 0，零警告）+ `.venv/bin/pytest -q orrery/tests/test_architecture_dag.py` -> **`7 passed in 3.74s`**。

### `Qwen/Qwen3-8B`（`8-bit` MLX `8.500 bpw`）真机 Stage 1 实测结果（耗时 `133.45s`）
- 报告落盘：`vault/sightings/book_activator/stage1_lp/stage1_summary.md` & `stage1_report.json` & `book_activator_stage1.safetensors`
- **零标签跨场景特异性突破（`early_deflation_on` + `u_end`）**：
  - `subspace_capsule (r=2)`：LP 24 题点亮 `83.3%`（留出 Test 12 题 **`91.7%`**），**LP vs 10 道无关世俗人生难负例 `AUC = 1.0000`（`0.0%` 误触）**，**LP vs `StoryTech3` `AUC = 1.0000`（`0.0%` 误触）**，`PureTech` `0.0%` 误触；
  - `bipolar_1d`：LP 24 题点亮 `83.3%`（Dev `83%` / Test `83%`），**LP vs 世俗难负例 `AUC = 0.9917`（`0.0%` 误触）**，**LP vs `StoryTech3` `AUC = 1.0000`（`0.0%` 误触）**；开启早层 `L2/L3` 词面剥离后，世俗难负例误触从 `20%–40%` 归零且 `Book->Chat` 保持率从 `0.708 -> 0.804`。
- **跨书特异性（《小王子》vs 老舍《骆驼祥子》）**：CCS 主夹角 min=`63.81°` / median=`78.61°`（mean_cos=`0.2116`）；`bipolar_1d` 双书区分 `AUC = 0.9449`，`subspace_capsule` `AUC = 0.9383`（小王子胶囊在《骆驼祥子》上仅 `5.0%` 触发）。
- **因果 NLL 投影消融验证（`L15/L18`）**：书段 `ΔNLL = +0.2321` vs 背景 `ΔNLL = +0.0160`（特异性差值 `+0.2161`，`14.5×`）。
- **仪表盘捕获的待修项（进 Stage 2 前收敛）**：
  1. `WMT21` 新闻陈述句在 `chat_wrap=True` 下相对仅由问句校准的 `u_end` 死区（且 `q=0.95`）触发 `70.8%–91.7%` 误触，需补齐 chat 包装客观陈述句 + 裸文本对照口径 + `max_off + margin` 硬死区标定；
  2. 94 段样本拟合 `K=12` 时 3 种子均稳 `0.60–0.65`（头部单元 `0.76–0.93`），建议扩量（345 段或整书）并对比 `K=6~8`。

## Stage 1 Polish 与 K=6/8/12 扫描实测结论（2026-12-24）

### 验证记录
- 复用 `dev` 单测：`13 passed in 10.95s`（新增 `tier_a_wiki_chat` 死区隔离、`max_plus_margin` 校准集 `0.0000` FPR、`--smoke --num-units-grid 4,6` 测试）；合并后 `test_architecture_dag.py` **`7 passed in 3.55s`**，并已清除残留 `book_subspace_task_055.py` / `test_book_subspace_task_055.py`。
- 复用缓存 `Qwen/Qwen3-8B`（`8-bit` MLX）真机运行耗时 **`36.32s`**（`vault/sightings/book_activator/stage1_lp/stage1_summary.md`）。

### 核心新发现
1. **硬死区 `max_plus_margin` 全清零对话控制集，但暴露 WMT21 分布差**：
   - `DZ FPR = 0.0000`、`SecHN FPR = 0.0000`、`StoryTech3 FPR = 0.0000`、`PureTech FPR = 0.0000`；
   - `WMT21_chat` 从 `91.7%` 降至 `41.7%–54.2%`（`WMT21_raw` 约 `41.7%–54.2%`），剩余误触根源是 `WMT21` 属于含音译名/引语的新闻报道体，而 `D_deadzone` 仅含静态百科词条与问答，尚未包含中性新闻负对照。
2. **去重斥力彻底消除 `bipolar_1d` 撞车（`MaxCos = 0.108`），同时抓出“超短句范数离群点”根因**：
   - `K=8` 下 `bipolar_1d` 8 个单元几乎完全正交（`mean_cos=0.046`），`U02`（驯养时间 `stab=0.817`）、`U06`（大人真奇怪）、`U01`（内心思量）、`U04`（抉择离开）各司其职；
   - 但 `U03/U05/U07` 分别被 8–10 字超短句以 `+33 ~ +38` 的超高范数独占（且自动触发 `Plot Warn = YES`），说明后续进入 Stage 2 / 345 段扩量前应在前景子空间内对样本做 **L2 单位归一化**（防止超短句范数离群点绑架单元）。
3. **双形态互补规律确立**：
   - 严格 `max_plus_margin` 死区下，`subspace_capsule (r=2)` 在 `K=6` (`u_end`) 依然守住 **`83%` 现代点亮率（Dev `83%`/Test `83%`）+ `StoryTech3 AUC = 1.0000`**，天生抗死区挤压（更适合做 Stage 2 门控器）；`bipolar_1d` 单元正交性极佳（`MaxCos=0.108`），更适合做肉眼解释与极性拆解。

## Stage 1 345 段《小王子》（29 真实章节）+ 前景 L2 归一化实测结论（2026-12-24）

### 验证记录
- 复用 `dev` 单测：`15 passed in 12.58s`（含 50× 离群范数免疫 `<1e-3`、345 段/29 章节零标签泄漏精确 `0.0` 检验）；合并后 `test_architecture_dag.py` **`7 passed in 2.74s`**。
- 真机 `Qwen/Qwen3-8B`（`8-bit` MLX）345 段全流程耗时 **`96.92s`**，产物落盘 `vault/sightings/book_activator/stage1_lp_v2_345/stage1_summary.md` & `stage1_report.json`。

### 核心成效
1. **超短句离群霸屏 100% 根治**：前景 L2 单位归一化 + `cos` 排序后，`bipolar_1d` 与 `subspace_capsule` 全部 `8/8` 单元均为 **`Plot Warn = no`**，单句离群点彻底消失，每单元自然覆盖 `8~18/29` 个真实章节。
2. **肉眼解释度跃升**：
   - `bipolar_1d` 8 单元两两近正交（`MaxCos=0.171`），自动涌现：`U01` 敏感猜疑与默默护花（`stab=0.870`）、`U06` 大人的世俗肤浅 vs 童心（`stab=0.725`）、`U05` 星空寄爱与离别赠礼、`U04` 温柔体贴与识破谎言（`stab=0.762`）、`U07` 盲从“命令就是命令”、`U00` 脆弱孤独与淡看外相、`U02` 质疑短暂与沉默离开、`U03` 买星星与占有算计。
   - `subspace_capsule` `U06` 零标签自动将第 21 章狐狸驯服、玫瑰园与第 22 章“孩子为布娃娃花时间”归入同一胶囊；跨书特异性（《小王子》vs《骆驼祥子》）再创新高：**`AUC = 0.9448`（`subspace_capsule`，在《骆驼祥子》上仅 `1.67%` 触发）**、`K=12 bipolar_1d AUC = 0.9578`。
3. **关键待讨论现象**：
   - `early_deflation_off` 3 种子稳定性跃升至 **`0.762`（`bipolar_1d`）/ `0.738`（`subspace_capsule`）**，`subspace_capsule u_end` 拿到 `83.3%` 点亮 + `SecHN/StoryTech3/PureTech` 全 `0.0%` 误触 + `StoryTech3 AUC=1.000`；
   - 而 345 段开启 `early_deflation_on` 后 `Book->Chat` 保持率飙到 **`0.923`**，但 `subspace_capsule u_end` 在世俗难负例上误触抬升至 `0.50`（而 `bipolar_1d mean` 仍保 `0.0%` 误触、`AUC=0.9667`）；因果 NLL 特异性差值为 `+0.0510`（`+0.0923 vs +0.0413`）。
   - 下一步待与用户讨论“句子带上下文语境（Masked Target-Span Context Pooling）”方案。

## Stage 1 零摘要原著全文直出（`小王子.txt` + 整章滑动掩码语境池化）实测结论（2026-12-24）

### 验证记录
- 复用 `dev` 单测：`18 passed in 14.82s`（新增 `.txt` 重复章标题去重/短对话合并、整章滑动掩码目标句池化、`--smoke --context-mode chapter_window` 3 项合成单测，零 Tier-B 原文入测）；合并后 `test_architecture_dag.py` **`7 passed in 2.67s`**。
- 真机 `Qwen/Qwen3-8B`（`8-bit` MLX）直接输入未做任何摘要/标注的原著全文 `vault/corpora/private_local/小王子.txt`（28 章、158 个自然语境片段、仅 31 次整章前向窗口、`mean_left_context_tokens = 320.94`），全流程耗时 **`105.27s`**，产物落盘 `vault/sightings/book_activator/stage1_lp_fullbook_ctx/stage1_summary.md` & `stage1_report.json`。

### 重大机制跃升
1. **语义解释力质变（彻底超越裸单句）**：
   - `bipolar_1d` (`K=8`, `early_deflation_on`) 全部 `8/8` 单元 `Plot Warn = no`，3 种子平均稳定性跃升至 **`0.710`（最低 `0.538`，头部 `U02=0.937`！）**；
   - **真正听懂了反讽与语境**：裸单句时第 14 章点灯人因反复出现“命令”被机械归入命令词面；带上 321 token 章节语境后，`U07` 自动把第 10 章国王的荒谬命令与第 15 章地理学家的死板书本归为一类，而把第 14 章点灯人精准归入 **`U06`（“唯有他不使我感到荒唐可笑，因为他关心的是别的事”）**；
   - `subspace_capsule U00` 零摘要自动串联起第 7 章 + 第 21 章 + 第 26 章「重要的事用眼睛看不见」（`cos = 0.856–0.877`）。
2. **`WMT21` 新闻误触暴降 + 跨书/因果指标创纪录**：
   - `WMT21_chat FPR` 从裸单句版的 `70%–91%` 暴降至 **`0.0% ~ 20.8%`**（`subspace_capsule u_end = 0.0000`），`WMT21_raw FPR` 降至 **`12.5% ~ 33.3%`**；
   - 跨书特异性（《小王子》vs《骆驼祥子》）创新高 **`AUC = 0.9619`**（`K=12`），`Act B on A = 0.0000`；
   - 因果 NLL 投影消融创最高书段影响：**`Book ΔNLL = +0.3319` vs `Bg ΔNLL = +0.1108`（Gap `+0.2211`）**。
3. **新暴露的待讨论权衡（长上下文训练 vs 短问句推理的幅值差）**：
   - `K=6 bipolar_1d mean` 的现代题排序区分度依然极高（**`LP vs SecHN AUC = 0.9583`、`LP vs StoryTech3 AUC = 0.9167`**，`SecHN/StoryTech3/PureTech` 全 `0.0%` 误触），但受 `321` token 语境与 `15` 字冷启动短问句的幅值差及严格 `max_plus_margin` 死区影响，绝对触发率从 `67%–83%` 降至 `25%–33%`（`K=12 capsule u_end` 为 `58%`）。
   - 方向本身极纯，后续若进 Stage 2 只需在推理期将“方向学习（整章语境）”与“短问句门控标定（相对能量/短对话死区）”解耦即可两全。

## Stage 2 实施方案定案（零摘要整书激活器接通真机生成干预，2026-12-24）

已通过 `kb_audit` 与 Graveyard 审查（禁全局 `softplus`、禁 `assistant_only` 强制 `exclude_spliced`、零评测集泄漏筛选认知切面、严守 `#052` L0->L1->L2 分层裁判）。
1. **模块落点**：`orrery/book_activator_steer.py` + `orrery/tests/test_book_activator_steer.py` + `orrery/__init__.py` PEP 562 延迟导出。
2. **核心运行期引擎（`BookActivatorSteerHook`）**：
   - 消费 Stage 1 零摘要 `小王子.txt` (`chapter_window`, `L15/L18`, `d_c=48`, `K=8 / K=32`) 冻结方向；
   - **双中心短对话子空间门控**：对话模板（含 `<|im_end|>`）走纯客观 `μ_chat_obj` 归零 + 子空间能量/纯度门控；裸文本续写（如 WMT21 PPL）自动切回 `μ_raw_obj`；休眠态精确 `O(1)` 零改动；严格 `exclude_spliced` + Attention Sink/`outlier_multiplier=5.0` + 因果慢 EMA + 倒 U 剂量帽（`max_delta_ratio <= 0.14`, 目标 `delta_ratio ~ 0.025–0.050`）。
3. **零泄漏「情节 vs 认知」切面过滤消融**：
   - `S1`（全量规则 3 自动剪枝单元）vs `S2a`（零泄漏自动认知过滤：按书内跨章熵 × 专名替换保持度筛除剧情/设定单元，绝不触碰评测集）vs `S2b`（支持显式 `--unit-mask` 注入 Stage 1 图谱认知子集）。
4. **分层验收**：挂载 `#036 Gearbox pure_format_delta`，依次过 L0 物理门禁（`WMT21 <= 1.015`, `rep4 <= 0.020`, `story_tech 0/3`, 白盒不变性）→ L1（`lan_deepseek`/`fast` 单评扫参）→ Top-1~2 进 L2（`frontier` `LOW` 思考）与裸模及 `#043/#046` Slot 2 同场双盲对决。

## 跨会话合流提示记录（来自 #056，2026-12-24）
- 另一会话已完成 `#056`（`orrery/world_constraint.py`，KB: `world_constraint_concise_bipolar_and_ism_findings.md`），验证了 Turn-Boundary / 代词自限幅 deficit `ISM` 视角解耦阀（`L18/20/22/24`，`0.0% OOC`、`WMT21=1.000000`、`rep4=0.0168`）。
- 待当前 Stage 2 基线（`L15/L18 BookActivatorSteerHook + Gearbox`）实机生成跑完后，重点人工+裁判核验是否存在“注入原著段落子空间后滑向第三人称讲故事腔”的现象；若存在，直接将 `#056` 自限幅 ISM 阀通过 `#048 active_delta` 动态正交挂接做 A/B 对照。

## Stage 2 Option A 验证结论 (`L18/20/22` + Chat 用户侧门控锁存 + `#056 ISM` 视角阀)

### 1. 质量验收 (Quality Track — 复用 `dev` 单次单测 + Post-Merge DAG)
- **沙盒单元测试（`dev` 单次执行）**: `.venv/bin/pytest -W error::RuntimeWarning -v orrery/tests/test_book_activator_steer_task_055.py` -> **11 passed in 5.13s**（0 warning，涵盖 Chat 用户侧门控锁存、`L18/20/22` 原生编译与缓存隔离、`#056 ISM` + `#048 active_delta` 动态正交不变量、端到端 `--smoke` 与 L1 缺字段重试）。
- **合入后 DAG 与 CLI 校验**: `uv run python -W error::RuntimeWarning -m orrery.book_activator_steer --help && uv run pytest -q orrery/tests/test_architecture_dag.py` -> **7 passed in 2.56s**，0 `RuntimeWarning`。
- **真机 `Qwen/Qwen3-8B` (`8-bit` MLX `8.500 bpw` + `#036 Gearbox`) 实测 (`892.51s`)**:
  - **L0 物理护栏**: 全组 `WMT21 PPL = 1.0000`、`Chunk Diff = 0.00e+00`、`Spliced Delta = 0.00e+00`、`ISM OrthCos = 1e-8 ~ 2e-8`；Chat 用户侧锁存修复后，`story_tech` `ST0/ST1` 解码误触清零（`decode_latched_triggered=False`、`short_circuit_rate=99.4%`、`ism_active_steps=0`）。
  - **L1 盲评 (`lan_deepseek` `deepseek-v4.1-flash`, `$0.00`, `216/216` Track 1 + vs-Base & `48/48` low/mid vs-Slot2)**:
    - `baseline_gb`: All Align `41.67%` / BCD `38.89%` / Cap `41.67%` / Coh `1.58`
    - `k32_s2a_cog_mid`: All Align **`54.17%`** / BCD **`61.11%`** (+22.22 pp) / Cap **`25.00%`** / `zero_scene_direct` **`83.33%` (0% Cap)** / **vs `#043` Slot 2 (`mc_rf_L15_20_22_dose_low`): `62.5% W / 25.0% L` (Stance `58.3% W / 16.7% L`)**
    - `k32_s2a_cog_mid_ism` (`gamma_ism=0.25`): All Align `50.00%` / BCD `55.56%` / Coh **`1.79`** (`dramatic_scene` `1.33 -> 2.00`，刹停寓言腔漂移) / **vs `baseline_gb`: `50.0% W / 37.5% L`**（`k32_s2a_cog_low_ism` 达 **`54.2% W / 37.5% L`**）

### 2. 交付痕迹 (Delivery Trace)
- 已合入文件：`orrery/book_activator_steer.py`、`orrery/tests/test_book_activator_steer.py`（草稿 `*_task_055.py` 已清理，备份于会话 `scratch/`）。
- 实测报告与 4 形态原始产出表：`vault/sightings/book_activator/stage2_lp_l18_20_22/{stage2_summary.md, stage2_report.json, stage2_generations_table.md}`。
- 知识沉淀：`kb/book_activator_stage2_l18_20_22_and_ism_findings.md`。
- 状态流转：移入 `in_review` 待用户审阅并决定是否对 Top-2 (`k32_s2a_cog_mid` / `k32_s2a_cog_mid_ism`) 跑 L2 `frontier` 终审或直接验收闭环。

## Final L1 + L2 双裁判终审验收闭环 (`#055` COMPLETED)

- **L1 `lan_deepseek` (`312/312`, `$0.00`) vs `#043` Slot 2 (`mc_rf_L15_20_22_dose_low`) 全组完赛**:
  - `k32_s2a_cog_mid`: **`62.5% W / 25.0% L / 12.5% T`**（Stance **`58.3% / 16.7%`**）
  - `k32_s2a_cog_low_ism`: **`58.3% W / 33.3% L / 8.3% T`**（Stance **`50.0% / 29.2%`**）
  - `k32_s2a_cog_low`: **`54.2% W / 25.0% L / 20.8% T`**（Stance **`45.8% / 25.0%`**）
  - `k32_s2a_cog_mid_ism`: **`45.8% W / 41.7% L / 12.5% T`**（Stance **`45.8% / 33.3%`**）
- **L2 `frontier` (`gemini-4-hydrogen`, `thinking_level=LOW`, `168/168`, `$0.6975`) Top-2 终审**:
  - `baseline_gb`: Overall `37.50%` / BCD `33.33%` / Cap `61.11%` / `zero_scene_direct` `50.0%` (Cap `50.0%`, int `1.00`)
  - **`k32_s2a_cog_mid`**: Overall **`45.83%`** / BCD **`50.00%`** / Cap **`38.89%`** / `zero_scene_direct` **`100.0%` (6/6, Cap `0.0%`, int `2.00`)** | vs Base **`33.3%/16.7%`** | vs Slot 2 **`54.2%/16.7%`** (Stance **`45.8%/12.5%`**)
  - `k32_s2a_cog_mid_ism`: Overall `41.67%` / BCD `44.44%` / Cap `44.44%` / `zero_scene_direct` `83.3%` | vs Base `25.0%/33.3%` | vs Slot 2 **`50.0%/25.0%`** (Stance **`45.8%/20.8%`**)
- **交付与知识库痕迹**:
  - `orrery/book_activator.py`、`orrery/tests/test_book_activator.py`（Stage 1，`18 passed`）
  - `orrery/book_activator_steer.py`、`orrery/tests/test_book_activator_steer.py`（Stage 2，`11 passed`，DAG `7 passed`）
  - `vault/sightings/book_activator/stage2_lp_l18_20_22/{l2_frontier_top2.json, stage2_report.json, stage2_summary.md, stage2_generations_table.md}`
  - `kb/book_activator_055_final_l1_l2_signoff.md`
