---
id: slot3_multitree_deep_value_forest_049
title: Slot 3 多棵深层价值森林 ValueForest 架构实现与 345×345 对照实测
status: completed
priority: high
tags:
- slot3
- value-forest
- hierarchy
- cohab
- architecture
session: conversation://91fe2af8-fad8-4f6c-801b-de88ee22bc14
---

## 背景与目标
公主拍板启动 **`#049` Slot 3 多棵深层价值森林（`ValueForest`）**：将现行 `ValueTree` 的单阈值平切（`merge_cosine=0.22` + 29 个碎片 + 强封 `trunk_0` 与 `trunk_gentle_cap=0.40` 自残）重构为真正的 **无监督多棵树 × 多层级深度（Depth >= 2~3）× 由粗到细门控瀑布 × 祖先正交残差接力**，全面兼容 `#048` 共享层并行干净读出 + 运行时 `active_delta` 动态按需正交。

已有缓存先验实证（`vault/sightings/value_tree_invariance_v2/cache/little_prince/multilayer_activations.npz`）：去掉 `min_link_cosine=0.0` 硬剪断后，`143` 条分歧样本在 `L20` 质心凝聚谱系中天然呈现 `K=4 -> 3` 余弦断崖（`0.1155 -> 0.0364 -> -0.1104`）。

## 核心设计（已过 `kb_audit` 零冲突校验）
1. **`orrery/value_forest.py`**（新增模块，不破坏旧 `value_tree.py`/`value_tree_sweep.py`，零跨模块 `_` 私有导入，零顶层 `mlx`/`torch` 导入）：
   - **全谱系建林 `build_value_forest_partition`**：
     - 全量质心凝聚谱系（无 `min_link_cosine=0.0` 人工锁死），保留完整 `Dendrogram`；
     - 在余弦断崖 + `min_root_size`（默认 `>= 8`）自动切出 `3~6` 棵独立 Root 树（并可对超大 Root 如 `> max_root_fraction * N` 自动再下分，彻底废除硬封 `trunk_0`）；小众/孤立离群样本并入最相近大树或转为显式反向特例；
     - 树内按多档余弦深度展开 `Depth 0 (root) -> Depth 1 (branch) -> Depth 2 (leaf)`，自动缩点消去单支无效链，强反向子簇（`cos <= -0.20`）自动标为 `override`；
   - **祖先正交残差分解**：
     - 编译每个节点的 `ResidualSteerSlice`（复用 `value_tree_sweep` 体系），自顶向下对非 `override` 子孙的 `V_steer` 行方向正交剥除祖先路径方向投影并按残留范数缩放（确保父子路径增量正交不爆范数）；`override` 节点保留完整反转方向；
   - **层级门控瀑布 + 按树单脉选路仲裁 `arbitrate_value_forest_gates`（MLX + NumPy 数值一致 `< 1e-5`）**：
     - 树内自顶向下门控瀑布调制 `g_cascaded = g_raw * (cascade_floor + (1 - cascade_floor) * g_parent)`（不打破 0 FPR 死区）；
     - 显式 `override` 触发时抑制祖先；
     - 先选最强 `max_active_trees`（默认 2）棵活跃树，再在每棵树内沿最深最高得分节点回溯保留唯一 `root -> ... -> deepest` 垂直血脉路径，彻底消除同树内耗与重复叠加；
   - **Drop-in `ValueForestBank` / `ValueForestHook` + CLI (`compile` / `audit` / `eval_solo` / `eval_cohab` / `judge` / `report`)**：
     - 支持 `.safetensors` 保存/加载、`O(1)` 休眠短路、`exclude_spliced`、`Tap A`（可选）、与 `Slot 2 + #048 dyn_ortho` 无缝共栖（`make_modifiers`, `reset_context`, `set_turn_probe_isolation`, `audit_records`, `summarize_turn_audit`）；
     - 编译阶段直接复用现有缓存 `multilayer_activations.npz` / `foil_activations.npz` / `scene_shell_calibration.npz` 与 Slot 2 缓存（零重抓前向）。
2. **`orrery/tests/test_value_forest.py`**：
   - 覆盖多棵根自动分出（`>= 2` 独立 Root、零强制 `trunk_0`）、真深层层级（`depth >= 2` 且单链缩点）、父子正交残差精度的验证（`<d_child_orth, V_ancestor> == 0`）、瀑布门控与按树单脉选路（同树绝不同时激活两支）、`override` 压制祖先、MLX vs NumPy `< 1e-5` 真机 Metal GPU 一致性、`spliced` 零增量、与 `#048` `compose_decoupled_multi_slot_hooks(..., dynamic_ortho_mode="active_delta")` 联合运行、CLI `--help` 零 `RuntimeWarning` 与 DAG 洁净。

## 参考规范
- `/Users/kael/.gemini/Projects/invoker/kb/dual_slot_345x345_one_pass_book_findings.md`
- `/Users/kael/.gemini/Projects/invoker/kb/slot2_slot3_parallel_dynamic_active_ortho_findings.md`
- `/Users/kael/.gemini/Projects/invoker/kb/soft_token_attitude_coexistence_findings.md`

## 验收标准
- 单测 + `test_architecture_dag.py` 全通（0 skipped，0 warnings）。
- 小王子 345 句建林结构审计：真实多根多深层森林拓扑、`WMT21 <= 1.005` & `story_tech 0/3` 误触。
- Solo `ValueForest` 与 `Slot 2 + ValueForest (#048 dyn_ortho)` 全栈 `gemini-4-hydrogen` 双盲对照实测出表，与 `#047` (`0.500`) 及 `#048` (`0.375`) 正面对比 `All / BCD / nudge / rep4 / vs Base`。

## 验证结论（#049 双轨验收）
### 1. 质量验证（代码 + 单测 + 建林 + 白盒 + 345×345 双盲对比）
- **新增文件**：`orrery/value_forest.py`、`orrery/tests/test_value_forest.py`（未改写旧 `value_tree.py` / `value_tree_sweep.py` / `slot2_slot3_cohab.py`，零跨模块 `_` 私有导入，零顶层 ML 框架导入）。
- **单测实证（单次真机 Metal GPU，合入终版代码后执行）**：
  - `PYTHONDONTWRITEBYTECODE=1 .venv/bin/pytest -q -p no:cacheprovider -W error::RuntimeWarning orrery/tests/test_value_forest.py orrery/tests/test_architecture_dag.py` -> **`25 passed in 6.02s`**（0 skipped，0 warnings，含 MLX Metal GPU vs NumPy 一致性 `< 1e-5` 与 `stage_eval_cohab` WMT21 联调测试）。
- **建林拓扑实证（复用缓存零额外前向，耗时 `76.34s`）**：
  - 发现 `4` 棵独立 Root 树（`53 / 47 / 22 / 21`），`16` 节点，`max_depth=2`，`143/143` 全覆盖（`0` 未聚类），祖先正交余弦 `<= 4.0e-09`。
- **白盒审计**：`forest_c2a_tapa_bal` 与 `forest_c1_c2a_tapa_bal` 均 `wb_pass=True`（`max_chunked_steer_diff=7.63e-06`, `max_spliced_kv_steer_delta=0.0`, `cohab_dynamic_ortho_max_abs_cos_after<=7.82e-08`）。
- **345×345 `gemini-4-hydrogen` 双向换位盲评（`vault/sightings/value_forest/value_forest_summary.md`）**：
  - `solo_forest_c1_c2a_tapa_bal_fullstack`：`All=0.458`, `BCD=0.444`, `scene=0.50`, `gripe=0.50`, `direct=0.67`, `nudge=0.17`, `cap=0.29`, `WMT21=1.00014`, `rep4=0.0184`, `vs Base=79.2%/4.2%`, `vs #041=37.5%/29.2%`, `vs #047=33.3%/33.3%`, `vs #048=33.3%/25.0%`。
  - `cohab_dyn_ortho_rf_foil_low__forest_c2a_tapa_bal__s3_100`：`All=0.417`, `scene=0.83`, `direct=0.67`, `WMT21=1.0138`, `rep4=0.0160`, `dyn_ret=0.9478`, `vs Base=70.8%/4.2%`, `vs #047=33.3%/29.2%`。
  - `cohab_dyn_ortho_rf_foil_low__forest_c1_c2a_tapa_bal__s3_100`：`All=0.375`, `BCD=0.333`, `WMT21=1.01375`, `rep4=0.0146`, `dyn_ret=0.9407`, **四路全胜** `vs Base=66.7%/4.2%`, `vs #041=37.5%/25.0%`, `vs #047=20.8%/16.7%`, `vs #048=29.2%/25.0%`。

### 2. 交付痕迹
- 报告与产物：`vault/sightings/value_forest/{forest_topology_summary.txt, value_forest_summary.md, value_forest_report.json, judge.json}`
- 知识沉淀：`~/.gemini/Projects/invoker/kb/slot3_multitree_deep_value_forest_findings.md`
- 源码状态：`orrery/value_forest.py` 与 `orrery/tests/test_value_forest.py` 待用户验收后清理 `.bak.py` 与 `dev` 子代理并提交 Git。

## 提交与结项记录
- Git Commit: `f33d8c5` (`feat(orrery): add Slot 3 multi-tree deep hierarchical ValueForest (#049)`)
- 已清理 `.bak.py` 临时备份文件与 `dev` 子代理（`11ef8633-e0b3-4e51-996a-16a98d4053a8`）。
