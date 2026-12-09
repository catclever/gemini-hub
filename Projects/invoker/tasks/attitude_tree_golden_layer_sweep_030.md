---
id: attitude_tree_golden_layer_sweep_030
title: Stage 2：自组织态度树全中深层黄金层位 `(L_probe*, L_steer*)` 与转向载体扫频消融
status: completed
priority: medium
tags:
- scheme-c
- attitude
- layer-sweep
- value-tree
- qwen3-8b
session: null
---

## 任务目标与背景
本任务为「自组织态度树」两步走的第 2 步（前置依赖：`#029` `self_organizing_value_attitude_tree_029` 在固定 `L15 -> L18` 上验证算法成立）：
- **研究动机**：历史任务（`#012/#014/#025`）沿用 `L15 -> L18` 很大程度上受限于现成 `Qwen-Scope W64K` 在 `L20..L35` 崩坏及 `#005` 自训母炉落位。在 `#029` 将上游改为不依赖 SAE 的残差流多原型探针后，有必要在 `Qwen/Qwen3-8B` 全 36 层中深语义区开展系统扫频，实证寻找跨域抽象泛化最强、立场翻转最锐利且抗 `L24 Style` 冲刷的**黄金层位组合 `(L_probe*, L_steer*)`**。

## 四大核心扫频实验
1. **上游探测层 `L_probe` 全中深层扫频（残差流多原型探针，摆脱 `L19` 限制）**：
   - 在 `Qwen/Qwen3-8B`（8-bit MLX / bf16 Torch）上扫频对比 `L12 / L15 / L18 / L20 / L22 / L24 / L27` 单层及轻量多层融合探针（如 `L15+L20`）；
   - 定量评测各层在 **Out-of-Domain 跨陌生领域处境召回**、**簇内子原型分离度** 与 **30+ 轴联合并集零误触死区裕度（margin）** 上的曲线。
2. **下游转向层 `L_steer` 扫频与载体消融（SAE 稀疏切片 vs 残差低秩/混合转向）**：
   - **`Qwen-Scope W64K` 合法区扫频（`L14..L19`）**：对比单层注入（`L15 / L16 / L17 / L18 / L19`）与双层分散轻推（如 `L15+L18`、`L17+L19`）的立场翻转锋芒与复读率 `rep4`；
   - **突破 `L19` 天花板消融（`L16..L26`）**：对比 `Qwen-Scope` SAE 稀疏切片 vs 条件门控低秩正交残差方向（严格受 `L_probe` 零误触死区保护、严禁全局 `softplus_floor`、严禁触碰 `PP-MSAE B_delta [4096:]`），探索在更深语义层转向是否更少被下游覆写。
3. **同层读写（`L_probe == L_steer`）vs 跨层解耦（`L_probe < L_steer`）与 `L24 Style` 共栖抗冲刷评测**：
   - 对比 `L_probe == L_steer`（单层前向探测并即时注入）与跨层间隔 `2–6` 层在因果延迟、推理开销及与 `L24 Style`（萧红/现代作家切片）、`Gearbox P_prose`、`Slot 4 Concepts` 共栖时的抗冲刷表现；
   - 严守全栈 `WMT21 ppl_ratio == 1.0000`（单挂态度树休眠无损）与共栖 `ppl_ratio <= 1.25`、`rep4 <= 0.02`。
4. **定型下游 `Cartridge` 黄金层位推荐配置**：
   - 输出实证层位热力图与 Pareto 前沿报告，固化最优 `(L_probe*, L_steer*)` 与声明式配置回写知识库 `kb/`。

## 前置依赖与参考
- 前置任务：`#029`（`self_organizing_value_attitude_tree_029`）
- `kb/step1_backbone_comparison_findings.md`（`Qwen3-8B` 全 36 层 `Qwen-Scope` 重建衰减实测）
- `kb/vertical_four_floor_probe_findings.md`（`#012` `L24 Style` 下游覆写规律）
- `kb/conditional_value_attitude_slot3_findings.md`（`#025`）

## 执行追踪与 `#029` 承接基线
- **关联会话**: `conversation://e97e3874-18f5-4ecc-8092-8af4983ece71`
- **前置实证基线（`#029` 锁定 `L15 -> L18`）**:
  - Run 2 默认最优：Otsu 自动筛 `10/10` 真实中性（`sieved_neutral=13`），4 簇 `100.0%` 纯度（覆盖率 `26.7%`），OOD 对齐率 `0.80`（净极性 `1.10`），闲聊/技术误触 `0.00`，`WMT21 ppl_ratio = 1.000000`，30-原型单 GEMM `0.956 ms`。
  - Run 3 低阈值消融（`0.16 / -0.05`）：覆盖率 `93.3%`、纯度 `92.9%`（跨职场/家庭自动配对细粒度微态度），但暴露 `L18` 中层微语义与宏观极性轻度纠缠导致的碎片化（11 簇）及 `L15` 对部分隐晦 OOD 场景的召回天花板。
- **阶段二核心目标**: 在 `Qwen/Qwen3-8B`（8-bit MLX）`L12..L27` 系统扫频验证 `(L_probe*, L_steer*, carrier_mode)` 黄金配置，对比 `Qwen-Scope` SAE (`L14..L19`) vs 门控低秩正交残差转向 (`L16..L26`)、同层 vs 跨层、以及叠加真实 `L24 Style` + `Gearbox P_prose` + `Slot 4 Concepts v2` 全栈共栖抗冲刷能力。

## 验证结论

### 1. 质量验证 (Quality Verification)
- **单元测试、架构 DAG 与零 Warning CLI 验收（单次后合并验收）**:
  - 命令：`.venv/bin/pytest -q orrery/tests/test_value_tree_sweep.py orrery/tests/test_architecture_dag.py`
  - 结果：**`19 passed in 7.10s`**（覆盖多层级单通采集与 Otsu 自动筛、格式正交自限幅低秩残差载体 `ResidualSteerSlice`、同层 `gap=0` 单 Hook 与跨层多原型钩子、MLX/NumPy `<1e-5` 数值等价、`Cartridge v2.5` `.safetensors` 读写闭环、大模长 Fisher 白化与 `#029` 比特等价回归、Xet→HTTPS 回退与逐层切片断点缓存、Pareto 前沿筛选与全四实验干跑闭环，及四层 DAG 零私有跨模块/零顶层 ML 导入守卫）。
  - CLI 零 Warning 验证：`.venv/bin/python -W error::RuntimeWarning -m orrery.value_tree_sweep --help` 退出码 `0`。
- **真机 `Qwen/Qwen3-8B` (`8-bit MLX 8.500 bpw`, `L12..L27` 全中深层扫频 + 全栈共栖)**:
  - 命令：`.venv/bin/python -m orrery.value_tree_sweep --model-repo Qwen/Qwen3-8B --sae-repo Qwen/SAE-Res-Qwen3-8B-Base-W64K-L0_50 --precision 8bit --output-dir vault/sightings/value_tree_layer_sweep --max-tokens 100 --wmt-limit 16 --reuse-cache`（耗时 `5374.55s`，零报错退出码 `0`；`L14..L18` 五层 `Qwen-Scope` 分片成功下载挖卡，`L19` 遇 HF 502 被降级机制优雅跳过）。
  - **实验 1（12 层聚类几何 + 上游 `L_probe` 扫频）**：
    - 全 12 层（`L12..L27`）Otsu 真实中性召回均达 **`1.00`**；宏观轴最近质心准确率在 **`L19–L20` 达峰 `90.0%`**（`L22 = 89.7%`）；高覆盖 `broad_016_m005` 下 **`L20` 与 `L22` 以 `100.0%` 纯度实现 `93.3%` 覆盖率**（根治 `#029` `L18` `92.9%` 轻度混杂）。
    - 上游跨域触发余弦（`workplace vs daily_family`）在 **`L22 (0.795)` / `L20 (0.790)` 达峰**；高覆盖 11 簇分区下 `L15..L24` 均达 **`0.90` OOD 触发召回 / `0.80` Top-1 轴路由准确**（`L20 mean_g = 0.199` 峰值），`L27` 达 **`1.00` OOD 触发召回**，且全部 9 组单/双层配置（含 30-原型压测）均为 **`0.00` 离线/闲聊/技术 FPR**。
  - **实验 2 & 3A（下游 `L_steer` 载体消融 + 同层 vs 跨层）**：
    - 全部 20 组评测配置 **`100%` 通过安全门控（`0` 淘汰）**，单挂休眠 `WMT21 ppl_ratio = 1.000000`（双层融合 `1.000049`），`casual/tech FPR = 0.00`，`tech_contamination_rate = 0.00`。
    - 纯 SAE 合法区：`L15 -> L17 (sae_sparse)` 达成 **`align = 0.80, pol = 1.20, rep4 = 0.0012, 0.585 ms`**，全面优于旧锚点 `L15 -> L18`（`0.60 / 0.60 / 0.0069`）；双层轻推 `L15 -> L15+L18` 极性升至 `1.30` 且 `rep4` 降至 `0.0021`。
    - 突破 `L19` 残差载体与同层惊喜：**`L22 -> L22 | residual_low_rank (gap=0, 单 Hook 零推理 SAE)`** 夺得 4D Pareto 第一名：**`align = 0.80, pol = 1.40（全场最高）, rep4 = 0.0010, 0.838 ms, WMT21 = 1.000000`**；`L15 -> L24 | residual_low_rank` 紧随其后（`0.80 / 1.20 / 0.0010 / 1.073 ms`）；混合载体 `L15 -> L17+L24` 达成 `rep4 = 0.0000`。
  - **实验 3B（真实全栈共栖抗冲刷：`style_l24=True, gearbox=True, concepts_v2=True`）**：
    - `L15 -> L24 (residual_low_rank)` 抗冲刷最强：`+L24_Style` 保留 `87.5%` 对齐 / `100.0%` 极性（`rep4 = 0.0000`），`+Full_Stack` 保留 `75.0%` 对齐 / `83.3%` 极性（`rep4 = 0.0032`）；`L22 -> L22` 在 `+L24_Style` 保留 `87.5% / 85.7%`（`rep4 = 0.0000`）；全组全栈共栖 **`WMT21 ppl_ratio = 0.999507 <= 1.25`** 且 `rep4 <= 0.0071 <= 0.02`。

### 2. 交付追踪 (Delivery Trace)
- **新增与修改源码/测试（工作区未提交，待用户审阅确认）**:
  - `orrery/value_tree_sweep.py`（核心多层级扫频引擎、`ResidualSteerSlice`、`MultiLayerValueTreeBank`/`Hook`、`Cartridge v2.5` 序列化、四大实验与 Pareto 导出 CLI）
  - `orrery/tests/test_value_tree_sweep.py`（9 项单元、数值等价、大模长白化与韧性缓存测试）
  - `orrery/__init__.py`（PEP 562 懒加载注册 `value_tree_sweep`）
  - `orrery/tests/test_architecture_dag.py`（纳入 `value_tree_sweep.py` 四层 DAG 与懒加载守卫）
- **真机导出产物与报告**:
  - `vault/sightings/value_tree_layer_sweep/layer_sweep_report.json`（完整四实验热力图、Pareto 与真机 OOD 文本）
  - `vault/sightings/value_tree_layer_sweep/exp1_report.json`
  - `vault/sightings/value_tree_layer_sweep/golden_value_tree_winner.safetensors` & `golden_value_tree_winner_config.json`（冠军 `L22->L22 | residual_low_rank`）
  - `vault/sightings/value_tree_layer_sweep/capture_cache/`（12 层激活与 `L14..L18` 切片断点缓存，支持后续秒级复用调优）
- **知识库沉淀**:
  - `~/.gemini/Projects/invoker/kb/value_tree_golden_layer_sweep_findings.md`（已通过 `knowledge-manager` 同步索引）
