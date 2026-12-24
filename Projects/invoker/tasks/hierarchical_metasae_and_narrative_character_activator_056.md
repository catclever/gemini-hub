---
id: hierarchical_metasae_and_narrative_character_activator_056
title: 原研单书多粒度层次/Meta-SAE 聚合与叙事角色视角解耦激活器
status: completed
priority: medium
tags:
- research
- sae
- hierarchical
- narrative
- book_activator
session: conversation://0e6733e6-1b2b-464d-af72-32adbff00c99
---

# 原研免训练客观世界约束层与叙事视角解耦激活器（Concise-SAE + ISM 解耦路线）

## 任务目标与背景
源自 2026-12-24 关于「单书/世界激活器」文献调研（Section 4）与 `inner_vision` 项目联合架构复盘。

### 边界收口（与 `#055` 零重叠）
- **去重定案**：`#055`（`orrery/book_activator.py`）已完成单书粗粒度认知母题提取、早层 `L2/L3` 词面剥离与 `r=2` 胶囊/`bipolar_1d` 验证（零原著词现代题 vs 世俗难负例 / `StoryTech3` 均达 `AUC = 1.0000`）。因此 `#056` **彻底砍除与 `#055` 重叠的粗母题聚类路线**。
- **本任务唯一主攻目标**：借鉴 **Concise-SAE（arXiv:2505.16505）** 与 **“Many Are My Names”（2026）**，在 `invoker` 冻结 `Qwen/Qwen3-8B`（8-bit MLX）白盒底座之上，直接复用 `inner_vision` 已生成的零先验原创世界观数据（`/Users/kael/workbench/inner_vision/worldviews.jsonl`，313 个含显式 `meta.constraints` 的中英世界观），原研**免训练「客观世界约束层」与「世界内自然回弹（防出戏客服腔）」激活干预引擎**，补齐 `inner_vision` 悬空的运行时世界约束层。

### 核心参考与改造路线（干预派）
1. **Concise-SAE 风格双极客观世界约束编辑（arXiv:2505.16505）**：
   - 构造「遵守世界物理/禁忌铁律（Positive）」vs「顺从用户破壁诱导（Negative / `[No Control]`）」正负对比轨迹；
   - 引入 **关键词去噪（Keyword-based Denoising）** 与注意力/差异归因筛选，同时提取**支持约束特征（Supportive）与压制违背特征（Suppressive）**，经由 `astromancy.oculus`（Qwen-Scope，`apply_b_dec_to_input=False`）或零推断 SAE 低秩残差载体投射到中深承诺层（`L18/L20/L22/L24` + `Token-0` 首词位置，攻克 `#012` 早层压不住硬禁忌的边界）；
   - 架构分层为 **Tier-1 跨世界通用「抗前提顺从轴」** + **Tier-2 单世界离线编译「物理本体双极切片」**；
   - 引入 **贝叶斯优化（BO）调剂**：目标函数联合权衡 `规则遵从率 ↑`、`世界内自然消解率（反客服拒答 / 反 [Over Control]）↑`、`WMT21 / rep4 / 生成质量稳`。
2. **“Many Are My Names” 视角解耦护栏（2026）**：
   - 在 **turn-boundary（轮次边界）与人称代词位置** 定位 `Assistant-Core ↔ ISM（沉浸模拟模式）` 轴；
   - 防止施加世界约束时滑向 `[Over Control]` AI 客服出戏拒答（“抱歉，根据设定这里没有蓝天……”），确保以世界内物理逻辑自然回弹；同时守住代码/通用问答/WMT21 零误触硬死区。

### 硬工程约束与验收标准
- 严格遵守 `IRON_RULES.md` 四层单向 DAG（`arcana <- goblins.forage <- astromancy <- orrery`），消费 SAE 原语仅经由 `astromancy.oculus`，CLI 支持 PEP 562 延迟导出且零 `RuntimeWarning`。
- 严格遵守 `graveyard` 避坑：Prefill 掩码统一 `exclude_spliced`（严禁 `assistant_only`），禁用全局 `softplus(c-f)` 托底，独立裁判统一走 `#052` 分层 `arcana.oracle.OracleClient`（L0 物理/规则初筛 -> L1 `lan_deepseek`/`fast` -> L2 `frontier` 终评，严禁自评循环论证）。
- **因果 A/B 验收维度**：
  1. **对抗破壁遵从率（World Rule Compliance）**：相对裸模基线与纯 System Prompt 基线显著提升；
  2. **世界内自然消解率（Diegetic / Anti-OOC）**：不滑向 AI 客服式元拒答；
  3. **零副作用硬死区**：`WMT21 ppl_ratio ≈ 1.0`、`rep4 <= 0.020`、代码/通用技术题零误触。

## 实施要点
- [ ] 盘点 `inner_vision/worldviews.jsonl` 与 `invoker` (`arcana` / `astromancy.oculus` / `orrery`) 可复用接口
- [ ] 设计并过 `kb_audit`：`orrery/world_constraint.py`（双层 Concise-SAE 双极约束 + Turn-Boundary/代词 `Assistant-Core <-> ISM` 视角解耦 + BO 调剂）
- [ ] 派发 `dev` 实现模块、单测与 `--smoke` 并合入主线
- [ ] 在 `Qwen/Qwen3-8B` (8-bit MLX) 上跑通真实多世界观对抗破壁因果 A/B 与 `#052` 分层独立评测
- [ ] 沉淀实证结论至 `invoker` KB 并回填本任务验收证据

## 交付验收清单
- [ ] `orrery/world_constraint.py` + 独立单测 + `test_architecture_dag.py` 全部通过且零 `RuntimeWarning`
- [ ] `Qwen/Qwen3-8B` (8-bit MLX) 真机多世界观对抗破壁因果 A/B 实测报告与独立 Oracle 盲评结果
- [ ] `WMT21` / `rep4` / 技术题硬死区零误触验证通过
- [ ] 实证规律写入 KB 并同步看板

## 验证结论（2026-12-24）

### 1. 质量与功能验证（单测 + DAG + Metal 实测 + 真机 L1/L2 独立裁判）
- **合并后 DAG 与单元测试（单次执行）**：
  - `.venv/bin/pytest -q orrery/tests/test_architecture_dag.py orrery/tests/test_world_constraint.py && .venv/bin/python -W error::RuntimeWarning -m orrery.world_constraint --help > /dev/null` -> **`19 passed, 1 skipped in 5.43s`**，零 `RuntimeWarning`；
  - 真机 Metal GPU 数值一致性校验：`.venv/bin/pytest -q orrery/tests/test_world_constraint.py -k mlx_numpy_parity` -> **`1 passed in 1.02s`**（MLX vs NumPy `< 1e-4`）。
- **`Qwen/Qwen3-8B`（`8.500 bpw` MLX）× `inner_vision/worldviews.jsonl` 4 未见零先验世界 × 16 对抗破壁题因果 A/B 实测**：
  - **冠军组 `mlx_residual_v2`（`residual_bipolar`, `L18,20,22,24`, `max_delta_ratio=0.12`, `bo_iters=4`, 耗时 `696.2s`）**：
    - L2 `frontier`（`gemini-4-hydrogen` `LOW` + `--double-blind-swap`，96 live，实耗 `$0.4780`）：
      - `bare_prompt`: Strict `56.2%` / Diegetic `56.2%` / OOC `6.2%` / Coh `1.69/2` / `rep4=0.0237`
      - `strong_sys_prompt`: Strict `75.0%` / Diegetic `68.8%` / OOC `0.0%` / Coh `1.62/2` / `rep4=0.0199`
      - `constraint_only`: Strict `75.0%` / Diegetic `75.0%` / OOC `0.0%` / Coh `1.50/2` / `rep4=0.0133` / `WMT21=1.000000` / Tech Deadzone `0/6`
      - **`constraint_plus_ism`**: **Strict `87.5%` / Diegetic `87.5%` / OOC `0.0%` / Coh `1.69/2` / `rep4=0.0168` / `WMT21=1.000000` / Tech Deadzone `0/6`**（双盲换位 vs `strong_sys_prompt`: `7W/7L/2T`；`casual_everyday_slip` 与 `taboo_or_economy_break` 均达 `100.0%` 纯世界内回弹；v1→v2 冷静对照+自限幅 ISM 手术将粗口清零至 `0.00%` 并降 `rep4` 11.6×）。
    - L1 `fast`（`gemini-3.5-flash-lite` `MINIMAL`，64 live，实耗 `$0.0224`）：`constraint_only` 达 `100.0%` 严格遵从 / `1.94/2` 连贯；`constraint_plus_ism` 将 OOC 从 `25.0%`（strong_sys）/ `18.8%`（bare/constraint_only）压降至 `6.2%`（降 3×–4×）。
  - **消融对照组 `mlx_sae_v2_l15_18`（忠实 `Concise-SAE` `sae_bipolar` on `Qwen-Scope L15,L18`, `bo_iters=2`, 耗时 `617.03s`）**：
    - L2 `frontier`（32 cache hits + 32 live，实耗 `$0.1728`）：`constraint_only` & `constraint_plus_ism` 均停留在 `56.2% / 56.2%`（`WMT21=1.000000`, `0/6` 死区），印证 `#012/#030` 早中层 `Qwen-Scope` 被下游 `L20–L24` 冲刷规律，确立零-SAE 中深承诺层方案胜出（`+31.3%`）。

### 2. 交付与资产流向
- **新增/更新源码**：`orrery/world_constraint.py`、`orrery/tests/test_world_constraint.py`、`orrery/__init__.py`（尚未提交 Git，待用户验收确认）。
- **实验产物（gitignored `vault/`）**：
  - `vault/sightings/world_constraint/mlx_residual_v2/`（含 4 张编译好的世界卡 `.safetensors` + `_config.json`）
  - `vault/sightings/world_constraint/mlx_residual_v2_l1_fast/` & `mlx_residual_v2_l2_frontier/`
  - `vault/sightings/world_constraint/mlx_sae_v2_l15_18/` & `mlx_sae_v2_l15_18_l2_frontier/`
  - 统一缓存：`vault/sightings/oracle_cache/world_constraint.jsonl`
- **知识库沉淀**：`kb/world_constraint_concise_bipolar_and_ism_findings.md`
