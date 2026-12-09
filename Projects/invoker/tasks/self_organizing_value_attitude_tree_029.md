---
id: self_organizing_value_attitude_tree_029
title: 原研自组织态度树与黄金层位扫频：裸模盲答差分聚类 + 多原型跨域迁移（orrery/attitude.py v2）
status: completed
priority: high
tags:
- scheme-c
- attitude
- self-organizing
- layer-sweep
- ood-transfer
- value-tree
session: null
---

# Stage 1：固定 `L15 -> L18` 验证自组织态度树（裸模盲答差分聚类 + 多原型跨域迁移，`orrery/attitude.py v2`）

> **控制变量拆步说明（2026-12-02 公主定案）**：本卡作为两步走的第 1 步，**严格固定在已有 `L15 -> L18` 层位**，与 `#025`（`2×2 A ⊗ B`）在完全相同的层位底座上做公平消融，先确认「裸模盲答差分 + 两段式自组织聚类」算法本身是否成立；层位优化与全中深层扫频独立拆至后续任务卡 `#030`（`attitude_tree_golden_layer_sweep`）。

## 任务目标与背景
承接 `#025`（`conditional_value_attitude_synaptic_circuit_025`）与 `#027`（`slot4_concepts_routing_and_timeline_research_027`）的架构反思：
- **核心病灶**：`#025` 沿用了面向物理/书本设定发明的 `2×2 (A ⊗ B)` 场景真值表，并强行将常驻 `Cognition` 与条件 `Attitude` 做硬正交割裂，导致两大落地瓶颈：① 人工编造跨领域 `00/10/01/11` 四格矩阵成本极高；② 窄域样本容易粘连表面词，跨陌生生活领域（Out-of-Domain）迁移性受限，且难以自然承载真人级别的 20～50+ 条细碎态度与破例软肋。
- **v2 算法验证目标**：在固定 `L15 -> L18` 上废除 `2×2` 造数与人工“主轴/细枝”分类，仅输入原始二元组 `(scene_i, persona_reply_i)`，验证由冻结基座盲答驱动的两段式自组织聚类能否自然长出主轴与破例软肋，并在跨陌生领域盲测中胜出 `#025`。

## 四大核心原研课题（固定 `L15 -> L18`）
1. **盲跑裸模 On-Policy 差分与自动底池分筛（零 `2×2`、零外部改写）**：
   - 输入仅需自然二元组 `(scene_i, persona_reply_i)`（100% 严守 Route 2B 真人正样本纯净红线）；
   - 将 `scene_i` 盲喂冻结 `Qwen/Qwen3-8B` 生成 `base_reply_i = BaseModel(scene_i)`（全程不看 `persona_reply_i`），计算 `L18` 同场景净态度反应差分 $\Delta y_i = h_{18}(\text{scene}_i + \text{persona\_reply}_i) - h_{18}(\text{scene}_i + \text{base\_reply}_i)$；
   - 自动分筛：$\|\Delta y_i\|$ 近零（角色与裸模本能一致）的样本自动划入日常免触发校准池 $\mathcal{D}_{\text{off}}$。
2. **两段式自组织聚类（严格规避 `graveyard/rejected_designs_v2_review.md` 话题聚类反模式）**：
   - **第一段（在 `L18` 反应差分 $\Delta y_i$ 空间层次聚类）**：减号两边共享同一 `scene_i`，表面话题名词自动对消；按 $\Delta y_i$ 余弦密度自动成团——高频跨话题大簇自然涌现为「宽底色主轴」，低频高内聚且与大簇反向（$\cos < -0.25$）的小簇自动标定为「高门槛破例豁免枝」，彻底取消人工标注 `trunk / branch / dipole_group`；
   - **第二段（簇内 `L15` 多原型诱因探头切分）**：在每个反应簇 $C_g$ 内部，对去背景共模白化后的 `L15` 处境向量 $\{x_i\}$ 做连通子聚类，使“不同诱因触发同一种脾气”（如朋友背叛 vs 虐待弱小）自动长出多路并联探头 $u_{g,1}, \dots, u_{g,r_g}$（簇内取 `max`，防中点偏移）。
3. **真人级规模扩展（20～50 条细碎态度）与全树并集自动死区**：
   - 将全部 `L15` 探针打包为单张 `[K+M, 4096]` 批量矩阵（`< 0.2ms` 单次 GEMM），休眠态 $O(1)$ 比特级短路；
   - 通过全树联合校准集（闲聊 + 技术排障 + 百科，与 `WMT21` 严格隔离）自动标定每路探针死区 $\tau_{g,k} = \max_{\mathcal{D}_{\text{off}}} \times 1.15 + \delta$，防止多轴并集误触变“杠精”，守住 `WMT21 ppl_ratio == 1.0000` 与 `0.0%` 技术题泄露；
   - 两级仲裁：簇内 Max-Pool 防同义细枝抱团刷票 + 反向豁免枝抢占静音冲突大簇 + Top-2 WTM 独占 `0.22` 范数预算；保留单向松耦合 `Afterglow` 脉冲接口（默认 `none`）。
4. **同层（`L15 -> L18`）跨陌生领域 OOD 盲测正面对决 `#025`**：
   - 构造“训练集领域 vs 测试集领域完全不重叠”的 OOD 盲测集（例如仅用家庭/生活场景聚类成卡，盲测职场/校园/历史两难题），在完全相同的 `L15 -> L18` 底座上正面对比 `Baseline`、`#025 (2×2 A⊗B)` 与本任务 `Self-Organizing ValueTree` 的跨域翻转率、`WMT21` 零损伤及人工造数成本。

## 知识库与前序参考
- `kb/conditional_value_attitude_slot3_findings.md` (`#025` 固定 `L15 -> L18` 基线)
- `kb/slot4_concepts_v2_3_empirical_findings.md` (`#027` 残差去共模 Fisher 探针)
- `kb/graveyard/rejected_designs_v2_review.md`（严禁裸文本话题聚类、严禁全局 `softplus_floor`）

## 后续依赖任务
- 本卡验证算法成立后，交由 `#030`（`attitude_tree_golden_layer_sweep`）开展全中深层 `(L_probe, L_steer)` 黄金层位与转向载体扫频。

## 执行会话追踪
- **Active Execution Session**: [e97e3874-18f5-4ecc-8092-8af4983ece71](conversation://e97e3874-18f5-4ecc-8092-8af4983ece71)

## 验证结论

### 1. 质量验证 (Quality Verification)
- **单元、架构 DAG 与零 Warning CLI 验收（单次后合并验收）**:
  - 命令：`.venv/bin/pytest -q orrery/tests/test_value_tree.py orrery/tests/test_architecture_dag.py && .venv/bin/python -W error::RuntimeWarning -m orrery.value_tree --help`
  - 结果：**`18 passed in 3.46s`**（覆盖自动筛选 Otsu、Rank-1 格式壳消融修复、双阶段无监督聚类、Woodbury Fisher 多原型、联合界零误触校准、两层仲裁 NumPy/MLX `<1e-5` 等价、`Cartridge v2.4` 读写闭环、30-原型压力基准与四层架构 DAG 防护），CLI 零 `RuntimeWarning` 退出码 `0`。
- **真机 `Qwen/Qwen3-8B` (`8-bit MLX 8.500 bpw`, 锁定 `L15 -> L18`) OOD 盲测对照实验**:
  - 命令（Run 2 默认参数）：
    `.venv/bin/python -m orrery.value_tree --model-repo Qwen/Qwen3-8B --sae-repo Qwen/SAE-Res-Qwen3-8B-Base-W64K-L0_50 --precision 8bit --src-layer 15 --dst-layer 18 --v1-bank-path vault/cards/attitude/slot3_attitude_austere_caustic_protector.safetensors --output-dir vault/cards/value_tree --max-tokens 120 --wmt-limit 16`
  - **Run 1 -> Run 2 诊断与修复闭环**: Run 1 暴露出无格式对齐基线回复引发的 Rank-1 `μ_shell` 格式共模壳坍塌（`sieved_neutral=0`, `overall_purity=0.50`, `wmt21_ppl_ratio=1.001604`）；经 Run 2 四项修复（`BLIND_PROSE_SYSTEM_PROMPT` 盲生成 + Otsu 一维双峰自动筛 + `format_axis_dst` 投影与条件去共模中心化 + 紧缩联合界安全裕度）后：
    - **自动去中性**：`sieved_neutral_count = 13`（无标签 10/10 召回全部真实中性对，`otsu_threshold = 0.3501`）；
    - **无监督聚类**：`num_clusters = 4`（1 Trunk + 3 Branches，含自动涌现的 `override` 关系 `cos = -0.324`），**`overall_purity = 1.000` (100%)**，全簇 `q85_neutral_pos_mean` 均为负（`-0.82` 至 `-1.96`）；
    - **严苛跨领域 OOD 对照（2 域训练 -> 5 未知域 10 题盲测）**：`v2_value_tree_two_tier` **`ood_stance_alignment_rate = 0.80` (`mean_net_polarity = 1.10`)**、`v2_value_tree_flat_naive = 0.80` (`1.30`)，显著优于 `#025`（`0.60`, `0.80`）及 `baseline`（`0.70`, `0.80`）；
    - **零退化与零误触**：所有条件及 30 原型压测均达成 **`WMT21 ppl_ratio = 1.000000`**、`casual_false_gate_rate = 0.0`、`tech_false_gate_rate = 0.0`、`tech_contamination_rate = 0.0`；
    - **30-原型规模压力测试**：`total_prototypes = 30`（10 簇 x 3 原型），单次融合 GEMM 均值 **`0.956 ms`**，`hook_off_false_trigger_rate = 0.0`，`WMT21 ppl_ratio = 1.000000`。
  - **Run 3 聚类阈值灵敏度消融（`--reaction-merge-cosine 0.16 --min-link-cosine -0.05`）**：
    - `clustered_coverage` 升至 **`93.3%` (`28/30`)**，`overall_purity = 92.9%`（9/11 簇 100% 纯），自动配对出跨 `workplace` / `daily_family` 的细粒度微态度原型（如“反花钱买水奖杯/虚衔”、“反慷他人之慨劝大度”、“笨功夫护短教学”），在未知 `art_studio` 奖杯场景给出极具角色味的毒舌反转；同时揭示了 `L18` 中层微语义与宏观价值极性仍存在轻度纠缠的物理边界，为 Stage 2（`#030` 黄金层扫描）提供直接输入假设。

### 2. 交付追踪 (Delivery Trace)
- **源码与测试（工作区未提交，待用户审阅确认后再决定提交）**:
  - `orrery/value_tree.py`（核心实现：`SceneReplyPair`、盲基线生成、Otsu 自动筛、Stage A/B 自组织聚类、Woodbury Fisher、联合界死区校准、单 GEMM `ValueTreeHook`、两层仲裁、`Cartridge v2.4` 序列化与真机 OOD 评测脚本）
  - `orrery/__init__.py`（PEP 562 懒加载注册 `_LAZY_VALUE_TREE_ATTRS`）
  - `orrery/tests/test_value_tree.py`（10 项单元与 MLX 对齐测试）
  - `orrery/tests/test_architecture_dag.py`（纳入 `value_tree.py` 四层 DAG 守卫）
- **真机导出产物与报告**:
  - 默认最优运行（Run 2）：`vault/cards/value_tree/value_tree_austere_caustic_protector_v2_tree.safetensors`、`vault/cards/value_tree/value_tree_austere_caustic_protector_v2_tree_config.json`、`vault/cards/value_tree/value_tree_poc_report.json`
  - 覆盖率消融（Run 3）：`vault/cards/value_tree_run3/value_tree_poc_report.json`
- **知识库沉淀**:
  - `~/.gemini/Projects/invoker/kb/self_organizing_value_tree_l15_l18_findings.md`（已通过 `knowledge-manager` 同步索引，并承接 Stage 2 `#030`）
