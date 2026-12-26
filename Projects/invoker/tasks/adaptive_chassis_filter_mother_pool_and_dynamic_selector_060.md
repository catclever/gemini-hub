---
id: adaptive_chassis_filter_mother_pool_and_dynamic_selector_060
title: 自适应机身滤镜真迹母库、开放需求动态选材与训练期闭环重加权原研
status: backlog
priority: medium
tags:
- gearbox
- chassis
- corpus
- dynamic-selection
- active-learning
- research
session: null
---

## 来源与动机（承接 `invoker #059` 与下游 `Cartridge #054` 实证复盘）
`invoker #059` 与下游 `Cartridge #054` 证实：单离合 `L0` 去温情机身滤镜（`0p_crisp_terse_t84`）配合早中层 `B1 (L6–L12)` 与深层书魂（`L18–L24`）可彻底突破暖男心理博主壳（`warm_shell 1.92 -> 0.17`、盲辨小王子 `0% -> 58%`、鲁迅冷峻白描 `rep4=0.0014`）。但同时暴露出现行 `Gearbox` 训练语料与蒸馏目标的三处结构性局限：
1. **一壳一套小考卷（30–50 题）**：现行 `0p_format` / `1p_embodied` / `3p_narrator` / `2p_direct` / `0p_crisp` 各自临时手写 14–22 条窄场景提问，跨场景泛化有限且每换一种机身滤镜需求就要重攒题库；
2. **同模自教师长度–暖壳回流相变**：当试图把自教师从 `t84` 放宽到 `t144` 以获得自然展开篇幅时，`Qwen3-8B` 自己从第 2–3 句滑回暖男/申论八股（`warm_shell 1.08 -> 1.83`），叠装卡带后诱发 `A1/A3` 排比循环（`LP rep4=0.197`）与原著词泄漏（`ent=17`）；
3. **长窗口下的 `80.7%` 裸模 KL 反向稀释**：现行死区掩码只覆盖起手前 12 token 与显式外壳词，窗口拉长至 96 token 时后段 80.7% 梯度反向拉回裸基座分布，且对比负样本被硬截断在 40 token。

本原研任务旨在构建**「大真迹母库 + 开放需求动态选材 + 训练期体检重加权闭环」**的通用机身滤镜生产线，摆脱固定死标签与自教师暖壳污染。

---

## 两阶段原研架构

### Phase 1（第一层 · 地基）：人类真迹大母库 + 去话题双索引 + 开放需求动态选材
1. **大规模真实人类母库构建（2,000–5,000 条，100% Route 2B 纯净，零 LLM 写正样本）**：
   - **正样本 $y^+$**：
     - 客观平实阐述（~35%）：抽自本地 `vault/corpora/tier_a_lit/negative_control_wikipedia.jsonl.gz` 与 `vault/corpora/tier_a/train_content.jsonl.gz`；
     - 多作者去风格化白话段落（~45%）：抽自 `vault/corpora/tier_a_lit/literary_passages_train.jsonl.gz`，**跨 ≥ 20 位现代白话作者均匀混采**并严格剔除评测目标作者（《小王子》、鲁迅），让个人文风在分布中互相抵消，仅保留多样真实人类节奏、篇幅与人称形态（40–220 字）；
     - 现代日常/两难人类真迹种子（~20%，可与 `#038` Route 2 联动复用）：补齐公版语料稀缺的当代闲聊与观点直白语境。
   - **逆向配问题 $x$（LLM 仅用于此步）**：为每条真迹 $y^+$ 逆向生成 1 句自然用户搭话/发问 $x$（严禁在 $x$ 中泄露风格词，防捷径作弊）。
   - **底座专属负样本 $y^-$**：喂给目标裸底座（如 `Qwen/Qwen3-8B`）自动生成 Markdown + 暖男 + 申论现行犯，母库本身模型无关、换底座（`Qwen3.5` / `Gemma 4`）直接复用。
2. **去话题连续双索引（拒绝死板硬标签，防止话题劫持语感）**：
   - **连续物理/结构特征向量**：自动计算 `avg_sent_len`、`total_chars`、`comma_per_sent`、`1p/2p/3p` 人称占比、问叹号密度、对白占比、暖男/端水/抽象词率；
   - **去话题隐空间语感向量**：提取 `L8–L12` 去实体残差表示，配合作者均衡 + 话题去重（防塌缩为内容聚类），可选用内网免费 L1 `lan_deepseek` 对 Top-K 候选做“仅看语感、盲于题材”的轻量精排。
3. **开放需求动态选材与保底配比**：
   - 输入任意自然语言机身要求（如 *“冷淡克制、自然 3–5 句、零说教、不用电报体”* 或 *“零比喻客观物理白描”*），自动映射为连续目标区间 + 软偏好向量，动态召回多样化真实训练子集；
   - **强制混入 `25%–35%` 客观科普/事实保底锚点池**，确保技术/科普零污染与 `WMT21 PPL = 1.0000`。
4. **收紧长窗口蒸馏目标（根治 `t144` 稀释与后段回流）**：
   - 扩展 `extra_sensitive_mask` 覆盖**起手前 12 token + 每个句末标点（`。！？`）后的 3–4 个句首 token + `<|im_end|>` 收尾位**；
   - 拆分敏感位与内部保义位 KL 权重（`L_KL = mean(KL_sensitive) + w_bg * mean(KL_interior)`, `w_bg ~ 0.25–0.35`），防止长窗口稀释脱壳梯度；
   - 解除对比负样本 `neg_ids[:40]` 硬截断，与完整 `kl_window` 拉齐。

### Phase 2（第二层 · 进阶）：训练期在线闭环体检与软权重补课
- 在训练中途检查点（如 Epoch 3、6），用当前 `L0` 软前缀在 10–12 道内部开发验证题上快速现跑一轮确定性物理体检（`avg_sent_len` 偏差、暖男/端水词抬头、`char_rep4` 复读苗头、科普串味、开场词多样性）；
- 根据体检偏差**平滑上调母库中对应纠偏样本的采样权重（Soft Reweighting / Hard-Example Injection）**继续训练，避免剧烈换批造成 `L0` 16-token 震荡，稳步收敛出兼顾自然篇幅与强破壳力的甜点滤镜。

---

## 必须遵守的既有红线与验收标准
- **严格单离合器契约**：产物必须为标准单文件 `gearbox_v2_clutch`（`CANONICAL_CLUTCH_NAME="P_prose"`, `[16, d_model]`, `fade_start_step=None`），严禁多 L0 软前缀叠加；
- **L0 能力边界**：只炼通用机身表达底盘（篇幅/节奏/人称/去壳度），严禁把具体书魂续写/文风压入 L0（参见 `graveyard/layer0_book_voice_overloading_and_static_early_steady_loop.md`）；
- **严禁压制动作动词**（`FORBIDDEN_L0_ACTION_VERBS_ZH`，避免 `#040 1p_dialogue` 截断下游 `ValueForest`）；
- **Route 2B 数据纯洁性**：正样本 100% 真实人类文本，严禁 LLM 合成正样本；
- **硬安全门禁与分层盲评**：`Qwen/Qwen3-8B`（8-bit MLX）上验证至少 2–3 款不同自由要求炼出的新滤镜（重点验证**“中短句自然展开 + 强破暖壳”**能否打破 `t84` vs `t144` 两难），须全部达成 `WMT21 PPL <= 1.02`、技术/代码题 `0%` 误触、`256-tok char_rep4 <= 0.02`、`TurnProbeIsolationSpec` 零漂移，且通过 `arcana.oracle.OracleClient`（L1 `lan_deepseek` 扫频 + 可选 L2 `frontier`）叠全栈书魂盲评验证。

> 来源上下文：由 `invoker #059` 结案及下游 `Cartridge #054` 实证复盘后，按公主需求新建为未启动 `backlog` 原研卡（保持空 `session`，待后续开窑认领）。
