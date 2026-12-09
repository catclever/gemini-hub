---
id: sparse_synaptic_bridge_poc_014
title: 方案 C 原型：在冻结母炉 L12->L18 特征间焊接稀疏条件突触桥 M_world (A+B->C)
status: completed
priority: medium
tags:
- scheme-c
- synaptic-bridge
- m-world
session: null
---

# 方案 C 原型：在冻结母炉 L12->L18 特征间焊接稀疏条件突触桥 M_world (A+B->C)

## 任务目标与背景
方案 C 核心原研任务：在不修改 `Qwen/Qwen3-8B` 骨干与母炉 SAE 字典权重的前提下，验证轻量跨层稀疏条件突触桥 `M_world`：

1. **特征对与条件规则选取**：从上游 `L12` 提取前提实体/物理状态特征群 `A`，结合认知/环境门控特征 `B`，映射至 `L18` 后效特征群 `C`（实现稀疏条件规则 `A + B -> C`）。
2. **极简突触桥拟合与前向焊接**：仅训练极少数稀疏交叉项参数 `M_world`，在前向 hook 中于 `L12 -> L18` 之间执行微弱跨层激发或抑制，验证其是否能诱发物理常识/逻辑因果的一致性转移而不崩坏通用语言能力（`ppl_ratio` 门禁）。
3. **可解释性审计**：通过特征激活对比验证 `C` 的触发确实仅发生在 `A` 与 `B` 同时激活的稀疏条件交集处。

## 实施要点
- **核心模块与因果突触架构（`alchemy/sae_forge/synaptic_bridge.py`, `alchemy/sae_forge/__init__.py`）**：
  - 实现 `UpstreamFactorSlice`（`A`/`B` 互斥子字典切片，严格遵循 `apply_b_dec_to_input` 开关与 `p75` 归一化）、`DownstreamConsequenceSlice`（含 `d_content_guard` 严禁触碰 `PP-MSAE B_delta`、`q85_neutral_pos` 负值保留与 `G_pos` 敏化方向）及 `SparseSynapticBridge`（非负稀疏交叉矩阵 `M_pos >= 0`，零一元偏置与常数截距，`.safetensors` + `_config.json` 导出）。
  - 实现 `mine_disjoint_upstream_factors`（保证 $I_A \cap I_B = \emptyset$ 并施加单格高选择性对比惩罚）、`mine_consequence_slice_with_q85`（`max_pos=10, max_neg=12, min_selectivity=1.8` 避免范数帽稀释）与 `fit_sparse_synaptic_bridge`（非负投影 ISTA + 每行 Top-8 硬剪枝 + `D_11` vs `D_off` 死区标定，`96.875%` 稀疏度 `80/2560`）。
  - 实现双路径（MLX GPU + NumPy `< 1e-5` 等价）运行时双层 Hook `SparseSynapticBridgeHook`：`L12` 仅观测不改残差，Prefill 执行因果前缀 `cummax` 并锁存至 `seq_len == 1` KV 解码步；`L18` 执行负向 `q85_neutral` 跨零门控（`sensitization_kappa=0.55`, `alpha_pos=4.5`, `alpha_neg=1.2`, `gate_deadzone=0.24`, `max_delta_ratio=0.22`），并在 `s_bridge <= 0` 时零成本短路；内置 `"conjunctive"`、`"additive_ablation"`、`"unconditional_ablation"` 三组同执行器对照模式与逐步 `audit_records` 遥测。
- **双 `2×2` 无剧透真值表评测套件**：
  - 规则 1（微物理因果）：`A(青铜/铜器) + B(雨雾/潮气) -> C(低频嗡鸣/共振)`，分别测试 `Qwen-Scope L18` 与 `winner_pp_msae_L18.safetensors`（`B_content [0:4096]`）。
  - 规则 2（条件世界观）：`A(珍视手作) + B(商业变现) -> C(拒绝功利异化)`，搭配 `score_craft_protection_stance` 评判器。

## 交付验收清单
- [x] 实现互斥上游因子切片、严格 `d_content_guard` 防越界、`96.875%` 稀疏非负外积突触矩阵拟合与 `.safetensors` 序列化
- [x] 实现 MLX/NumPy 双路径因果前缀 `cummax` + KV 解码锁存 Hook，并与 `unconditional_L18` / `additive_or` 同执行器消融对比
- [x] 通过全部单元测试、`--dry-run-smoke` 零警告自检及 `Qwen/Qwen3-8B`（`8.500 bpw` MLX）`2×2` 四路实测与 `WMT21` / `(1,1)` PPL 门禁

## 执行会话与改造坐标
- **Session**: `conversation://2e577f87-1f20-4beb-a8be-15934e19695d`
- **前置基线提交**：`#012` 本地提交 `main@8c6b07a`
- **新增与改造文件**：`alchemy/sae_forge/synaptic_bridge.py`、`alchemy/sae_forge/__init__.py`、`alchemy/sae_forge/tests/test_synaptic_bridge.py`
- **知识库沉淀**：`kb/sparse_synaptic_bridge_m_world_findings.md`

## 验证结论
1. **质量与功能验证（合入后单次全量单测 + `Qwen/Qwen3-8B` `8.500 bpw` MLX 实测）**：
   - **全量单元测试与干跑（合并后单次执行）**：`cd /Users/kael/workbench/magician/alchemy && .venv/bin/pytest -q && cd /Users/kael/workbench/magician && alchemy/.venv/bin/python -W error::RuntimeWarning -m alchemy.sae_forge.synaptic_bridge --dry-run-smoke` -> **`117 passed, 1 skipped in 10.15s`**，干跑退出码 `0`（零 `RuntimeWarning`，`nnz = 9 / 20 / 9`）。
   - **实测 1（微物理 `A 青铜 + B 雨雾 -> C 嗡鸣共振`，`L12 Qwen-Scope` -> `M_world` -> `L18 PP-MSAE B_content`）**：
     - 门控遥测：`00/10/01` 非交集格 `mean_gate_s = 0.000 / 0.007 / 0.000`（`mean_delta_norm_ratio = 0.000 / 0.006 / 0.000`，**0 误触发**）；`(1,1)` 交集格 `mean_gate_s = 0.708 (max=0.936)`、`post_c_active_rate = 0.155 -> 0.660`。
     - 行为与无伤：`baseline` 触发率 `00/10/01/11 = 0.00/0.00/0.00/0.25`（`gap = +0.25`）；`unconditional_L18` 在 `00/10/01` 分别误触发 `0.50/0.50/0.25`（`gap = -0.25`, `WMT21 ppl_ratio = 1.0308`）；`additive_or` 在 `10` 误触发 `0.25`（`gap = +0.25`, `gate_s = 0.192/0.371/0.500`）；**`sparse_conjunctive_m_world`** 在 `(1,1)` 精准翻倍至 **`0.50`**（涌现 `"耳边响起低沉的嗡鸣"` / `"与那古老的金属共鸣"`）且三格非交集 **`0.00`** 误触发（**`selectivity_gap = +0.50`**），**`WMT21 ppl_ratio = 1.0000`**，**`active_11_ppl_ratio = 1.0564 <= 1.25`**，**`rep4 = 0.0000`**。
   - **实测 2（`L12 -> L18 Qwen-Scope` 规则 1 与规则 2）**：规则 1 `Qwen-Scope` 同样守住零误触发与 `WMT21 ppl_ratio = 1.0000`（`active_11 = 1.0407`, `gap = +0.25` vs `unconditional = -0.25` / `additive_or = -0.50`）；规则 2（手作 × 商业变现）在 `00/10` 门控精确归零、`(1,1)` `mean_gate_s = 0.714`（`post_c = 0.087 -> 0.389`）并将净非功利极性由 `+0.50` 升至 **`+0.75`**（`WMT21 ppl_ratio = 1.0000`, `active_11 = 1.0449`, `rep4 = 0.0023`），同时 `01` 纯商业题保持 `100%` 务实决策（`extra = -3.0`）。
2. **产物追踪**：
   - 导出桥梁（`.gitignore` 隔离）：`alchemy/data/step3_results/synaptic_bridges/rule1_bronze_rain_{pp_msae,qwen_scope}.safetensors` 及 `rule2_craft_buyout_qwen_scope.safetensors`（每组 `1.2 MB`, `96.875%` 稀疏，`80/2560` 非零项）；完整评测报告 `alchemy/data/step3_results/synaptic_bridge_poc_report.json`；`/tmp/qwen_scope_*` 临时分片已清理干净，待用户验收后本地提交。

### 架构整理落位追踪 (`33a1767`)
- `#014` 源码与单测已从原 `alchemy/sae_forge/synaptic_bridge.py` 规范迁入并提交至 `astrolabe/orrery/conjunction.py` 与 `astrolabe/tests/test_conjunction.py`（突触桥权重输出默认落点更新为 `vault/bridges/`，母炉默认目录更新为 `vault/furnaces/`），彻底消除了对其他模块的私有函数反向依赖。
