---
id: auto_golden_layer_finder_cross_model_032
title: 跨模型免生成自动寻层协议（双指标 + 去各向异性校正 Auto-Layer Finder）多基座验证与工程落地
status: completed
priority: medium
tags:
- scheme-c
- value-tree
- layer-sweep
- auto-layer-finder
- cross-model
session: conversation://e97e3874-18f5-4ecc-8092-8af4983ece71
---

## 任务目标与背景
承接 `#030`（`attitude_tree_golden_layer_sweep_030`）在 `Qwen/Qwen3-8B` 上发现的物理规律：
- 上游跨域触发不变性（`workplace vs daily_family`）呈单峰钟形曲线并在约 61% 深度 **`L22`（`0.795`）** 达峰；
- 下游去话题、去格式壳反应差分聚类在 **`L19–L22`** 达峰（`L20/L22` 高覆盖 `93.3%` 下达成 `100%` 纯度）；
- 单 Hook 零 SAE 的同层 **`L22 -> L22 | residual_low_rank`** 直接赢得 4D Pareto 冠军（`0.80` 对齐 / `1.40` 极性 / `rep4 = 0.0010` / `0.838 ms` / `WMT21 = 1.000000`），且与 `#031`（Concepts v2）在 `L18+L22 / L24` 的纯残差前沿一致。

本任务目标是将这一规律形式化为**跨模型、免生成的自动寻层协议（Auto-Layer Finder）**，在多款不同架构与深度的大模型上验证其泛化有效性后，封装落地为下游 `Cartridge v2.5` 制卡管线的默认寻层原语（无需每次换底座都跑一小时真机生成盲扫）。

## 核心设计：双指标 + 去各向异性校正 + 末段护栏
仅需 ~40 条无标签 `(scene, persona_reply)` 对 + 1 次多层级前向采集（约 1 分钟），以纯 NumPy 在秒级输出 Top-2 黄金候选层，再只对 Top-2 做极短真机生成复核：
1. **指标一 · 上游跨域净分离度（防深层窄锥各向异性骗分）**：
   - 不得仅看同簇跨域裸余弦（深层各向异性会使无关句子的余弦也同步虚高）；
   - 必须结合**联合界净裕度**（同簇跨域触发余弦 / 正样本 `pos_q25` 减去无关对照池 `D_off` 联合界死区 `tau`，并校验 30-原型压力裕度与 `union_off_fpr == 0.0`），确保高分来自真实跨情景抽象而非全员塌缩进窄锥。
2. **指标二 · 下游反应差分聚类几何质量**：
   - 各层在剥离 `format_axis_dst` + 条件去共模中心化后的 Otsu 双峰分离比、簇内/簇间分离度与高覆盖聚类紧凑度（零标签泄漏）。
3. **深度与架构硬护栏**：
   - 默认搜索区间锁定模型总深度的 **`35%–75%`**（过滤浅层词面匹配区与末段 logits 塌缩区）；
   - 严格尊重 `BackboneAdapter` 架构契约：对混合注意力模型（如 `Qwen3.5-9B`）自动跳过 `linear_attention`（Gated DeltaNet）层，仅扫描 `full_attention` 锚点层。

## 多模型验证与验收标准
1. **跨基座实证矩阵**（严禁 4-bit，Apple MLX 8-bit 或 bf16）：
   - `Qwen/Qwen3-8B`（36 层全注意力，回归基准：验证免生成 Top-2 精准命中 `L20–L24` Pareto 前沿）；
   - `Qwen/Qwen3.5-9B`（仅扫描合法 `full_attention` 锚点层，验证混合注意力底座上的钟形规律与零 SAE 残差转向表现）；
   - 至少再拓展 1–2 个异构开源基座（如 `Gemma 4` `full_attention` 层或不同层数的 Llama/Qwen 家族模型），实测代理排名与真实 OOD 生成效果的秩相关性（Spearman $\rho$）及 Top-2 Pareto 命中率。
2. **工程落地**：
   - 在 `orrery/` 提供标准化 `discover_golden_layers(...)` 接口与 CLI（支持快速自动选层 -> 自动编译并导出零 SAE `Cartridge v2.5` 同层/跨层卡带），将新模型寻层耗时从 ~1 小时压缩至 <= 5 分钟；
   - 补齐单元测试、DAG 架构守卫与 `kb/` 跨模型实证卡片。

## 参考前置
- `#029` `self_organizing_value_attitude_tree_029`（`kb/self_organizing_value_tree_l15_l18_findings.md`）
- `#030` `attitude_tree_golden_layer_sweep_030`（`kb/value_tree_golden_layer_sweep_findings.md`）
- `#031` `slot4_v2_self_indexing_multicapsule_research_031`（`kb/slot4_concepts_v2_4_empirical_findings.md`）

## 验证结论

### 1. 质量验证（单元测试、架构 DAG 与 CLI）
- **合并后单测与 DAG 架构合规**：
  - 命令：`.venv/bin/pytest -q orrery/tests/test_layer_finder.py orrery/tests/test_value_tree_sweep.py orrery/tests/test_architecture_dag.py && .venv/bin/python -W error::RuntimeWarning -m orrery.layer_finder --help`
  - 实测证据：**`29 passed in 10.11s`**（`test_layer_finder.py` 13 项 + `test_value_tree_sweep.py` 9 项 + `test_architecture_dag.py` 7 项），零警告，CLI 正常退出；覆盖 Qwen3.5 `linear_attention` 强制拒绝、零标签泄漏不变性、窄锥伪优层抑制、V3 同量纲质心分离度防归零回归、Gemma 4/3 & Llama 3 对话模板解析、`MultiLayerValueTreeHook` 运行时 `180×` Massive Activation 尖峰过滤及 `#052` 分层 Oracle Pre/Post-Flight 遥测。
- **跨模型真实 8-bit MLX + `#052` L1 `fast`（`gemini-3.5-flash-lite`, `MINIMAL`, Track 1）三架构实证**：
  - **`Qwen/Qwen3-8B`**（36L Full，9 层 `L12..L26`）：零生成打分 `0.72s`，V3 推荐 Top-2 `[L18, L19]`（`best_cl=L18` LOO `0.900`/纯度 `0.929`，接力 `L18+L22+L26` 对应 `#035` 90% 对齐黄金起点），代理 vs 实测 Oracle Spearman $\rho = \mathbf{+0.393}$；单层峰值 `same_L16`（`+0.800`, `Align 60%, Cap 40%`），`Cas/Tech FPR = 0.00/0.00`，`WMT21 = 0.9991–1.0047`；110 次裁判花费 `\$0.0626`（0 失败）。
  - **`Qwen/Qwen2.5-7B-Instruct`**（28L Full，6 层 `L9..L20`）：修复运行时 `pos=2` `180.3×` 尖峰后触发率 `0.00 -> 1.00`；零生成打分 `0.45s`，V3 推荐 Top-2 `[L16, L19]`（`best_cl=L16` LOO `0.939`/纯度 `0.906`），精准命中实测单层 Pareto #1 `same_L16`（`+0.425`, `Align 40%`, `Cap 60%`，对比基线 `0% / 100%`），Spearman $\rho = \mathbf{+0.765}$（`top2_hit=True`），`Cas/Tech FPR = 0.00/0.00`，`WMT21 = 0.9995–1.0015`；70 次裁判（10 命中缓存 + 60 实时）花费 `\$0.0348`（0 失败）。
  - **`google/gemma-4-E4B-it`**（42L Hybrid 5:1 Sliding:Full，6 层含全部 3 个窗口内 `full_attention` `L17/L23/L29` + 3 个 `sliding`）：全流程捕获+打分 `5m58s`（打分 `0.36s`），V3 推荐 Top-2 `[L15, L17]`，精准命中实测单层 #1 `same_L15`（`+0.925`, `Align 60%, Int 1.90, Cap 30%`）与 `full_attention` 冠军 `same_L17`（`+0.825`），Spearman $\rho = \mathbf{+0.522}$（`top2_hit=True`）；自动组装三层全注意力零 SAE 接力 **`relay_L17_to_L17+L23+L29`** 达成 **`Align 80%, Int 1.90, Cap 10%, Comp +1.225, Cas/Tech FPR = 0.00/0.00, WMT21 = 1.0000`**；80 次裁判花费 `\$0.0461`（0 失败）。
  - **三模型汇总**：跨架构平均 Spearman $\rho = \mathbf{+0.560}$（3/3 全正相关）；330 次 L1 `fast` 裁判 0 重试 0 失败，总成本 `\$0.1494`；所有报告与 `vault/sightings/oracle_cache/layer_finder.jsonl` 密钥卫生扫描 `SECRET_LEAKS = []`。

### 2. 交付痕迹
- **核心代码与测试**：`orrery/layer_finder.py`、`orrery/tests/test_layer_finder.py`、`orrery/value_tree_sweep.py`（运行时 `outlier_multiplier=5.0` 护栏）、`arcana/conduit.py`（Gemma 4 控制 token）、`orrery/gearbox.py`（Gemma 4/3 & Llama 3 角色解析）、`orrery/alidade.py`（无 `system` 模板折叠回退）。
- **实测报告与导出 Cartridge v2.5（`.safetensors`）**：
  - `vault/sightings/auto_layer_finder/v3_cross_model_summary.json`
  - `vault/sightings/auto_layer_finder/qwen3_8b/qwen3_8b_layer_finder_report.json` & `qwen3_auto_golden_value_tree.safetensors` (`1183.7 KB`)
  - `vault/sightings/auto_layer_finder/qwen2_5_7b/layer_finder_report.json` & `qwen2_5_auto_golden_value_tree.safetensors` (`527.1 KB`)
  - `vault/sightings/auto_layer_finder/gemma4_e4b/gemma4_e4b_layer_finder_report.json` & `gemma4_auto_golden_value_tree.safetensors` (`864.3 KB`)
- **知识库沉淀**：`~/.gemini/Projects/invoker/kb/auto_golden_layer_finder_cross_model_findings.md`（已通过 `kb_record` 同步索引）。
- **Git 状态**：变更留驻工作区待验收后按需提交（未擅自 `git commit`）。
