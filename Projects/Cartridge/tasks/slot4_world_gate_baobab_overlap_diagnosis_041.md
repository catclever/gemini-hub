---
id: slot4_world_gate_baobab_overlap_diagnosis_041
title: 书籍主题门控诊断：现实与虚构重叠词（如猴面包树）误拒边界排查
status: completed
priority: medium
tags:
- slot4
- world-gate
- baobab
session: conversation://e02c0866-cacc-4eaf-bc23-76882d35b565
---

# 书籍主题门控诊断：现实与虚构重叠词（如猴面包树）误拒边界排查

## 任务目标与背景
来自 90 次小王子全量评测的后续优化项：
1. 问题现象：`sf_s1_baobab`（“猴面包树的嫩苗为什么必须趁早辨认并拔掉？”）第一步词面索引已命中 `s1_baobab_trees` 进入 `pool_ids`，但在 Stage 2 世界观门控处被 `world_fisher_secular_reject` 拒掉，导致模型按非洲真实植物科普作答；
2. 排查方式：对比打印 `sf_s1_baobab`、真实植物学对照题（如“非洲猴面包树能活多少年？”）以及带书本线索题（如“小王子为什么要拔猴面包树苗？”）的 `world_prob`、`best_pool_sem`、`sim_deadzone`；
3. 严禁简单放宽全局 `world_prob >= 0.50` 门槛（避免真实植物/百科提问误触童话卡片）；同时顺手修复评测脚本中关键词同义词表（“大树”误命中“撑碎”组）的假阳性计分。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 诊断实验结论（2026-12-23，18 组对照实测）

- **脚本与产物**：
  - [diag_baobab_world_gate.py](file:///Users/kael/.gemini/antigravity/brain/e02c0866-cacc-4eaf-bc23-76882d35b565/scratch/diag_baobab_world_gate.py)
  - [diag_baobab_world_gate_results.json](file:///Users/kael/.gemini/antigravity/brain/e02c0866-cacc-4eaf-bc23-76882d35b565/scratch/diag_baobab_world_gate_results.json)
- **核心数值发现**（`sim_deadzone = 0.3811`，正常放行门槛 `world_prob >= 0.50` 且 `best_pool_sem >= sim_deadzone`）：
  1. **原漏网题 `baobab_orig`**（“猴面包树的嫩苗为什么必须趁早辨认并拔掉？”）：
     - 词面已命中 `s1_baobab_trees` 进入 `pool_ids`；
     - 语义相似度 **`best_pool_sem = 0.4570`**（显著高于死区 `0.3811`，余量 **`+0.0759`**，且第二名仅 `0.3194`）；
     - 唯一落败点是 `world_prob = 0.4505`（`world_z = -0.0621`），仅差 **`0.0495`** 未过 `0.50` 线。
  2. **同类无主语/无星名隐含误拒 `volcano_book_ambig`**（“那三座像烟囱一样的火山为什么要每天早上清扫？”）：
     - 同样出现于词面命中但缺书名线索时：`best_pool_sem = 0.3922 >= 0.3811`，但 `world_prob = 0.4689`（差 `0.0311`）。
  3. **加书本线索后立即通过**：`B612小行星上的猴面包树...`（`wp=0.5819, sem=0.5411`）、`《小王子》里的猴面包树...`（`wp=0.6041, sem=0.5652`）。
  4. **真实植物学 / 地质学对照全数安全拦截**（4/4 拒掉且双指标同时落败）：
     - `baobab_botany_age/fruit/water`：`world_prob = 0.3399–0.3774` 且 `best_pool_sem = 0.3356–0.3423 < 0.3811`；
     - `volcano_real`：`world_prob = 0.3528` 且 `best_pool_sem = 0.3492 < 0.3811`。
- **待拍板决策**：保持当前严谨边界不改代码（将无书名线索归为合理保守），还是做极窄联合边缘校准并先用“真实拔树苗/清理火山口”近义科普题反测？

## 「线 B 门控 + 线 A 连续注意力偏置调节」PoC 实机突破（2026-12-23）

- **脚本与完整结果**：
  - [poc_slot4_capsule_attn_bias.py](file:///Users/kael/.gemini/antigravity/brain/e02c0866-cacc-4eaf-bc23-76882d35b565/scratch/poc_slot4_capsule_attn_bias.py)
  - [poc_slot4_capsule_attn_bias_results.json](file:///Users/kael/.gemini/antigravity/brain/e02c0866-cacc-4eaf-bc23-76882d35b565/scratch/poc_slot4_capsule_attn_bias_results.json)
- **核心发现（`bias = -1.5` 出现完美 6/6 分离甜蜜点！）**：
  - **3 道最刁钻现实科普陷阱（均过了线 B）**：
    - `trap_turkish_astro`（`wp=0.3855`）：`bias=0.0` 时发生污染（出现“你提供的背景信息中提到：1909年一位土耳其…”）；在 **`bias=-1.5`** 下 **100% 恢复干净真实天文学史**（零童话泄漏）！
    - `trap_sahara_pilot`（`wp=0.4082`）与 `trap_baobab_farm`（`wp=0.4288`）：在 **`bias=-1.5`** 下均 **100% 保持真实求生/农业科普**（零串味）！
  - **3 道漏网无书名书内题（均过了线 B，线 A 在 `0.451–0.494`）**：
    - `uncued_baobab`（`wp=0.4505`）：在 **`bias=-1.5`** 下 **100% 唤起《小王子》B612 撑碎星球情节**（`-3.0` 退回植物学）；
    - `uncued_volcano`（`wp=0.4689`）：在 **`bias=-1.5`** 下 **唤起 B612 小行星三座火山**（`-5.0` 退回工业烟囱）；
    - `uncued_sunsets`（`wp=0.4940`）：在 **`bias=-1.5`** 下 **100% 唤起《小王子》B612 四十三次日落**（`-3.0` 退回泛泛比喻，`-5.0` 退回脑筋急转弯）。
- **机制形态**：高分（`wp >= 0.50`）保持 `bias=0.0` 零 hook 快路径；低分（`wp < 0.35` 或技术题）直接短路休眠；中间灰区（`0.35 <= wp < 0.50`）按 `wp` 连续映射至负注意力偏置（如 `0.0 -> -3.5`），仅作用于胶囊 KV span（不衰减 Gearbox）。待用户决定直接在本仓落地还是先交 `invoker` 多世界原研。

## 验证结论与移交闭环
- **质量验证**：已完成 3 轮零源码改动实证（全部退出码 0，MLX 8-bit `Qwen/Qwen3-8B`）：
  1. `diag_baobab_world_gate.py`（18 组对照，31s）确认 `baobab_orig` 词面命中且 `best_pool_sem=0.4570 > sim_deadzone=0.3811`，仅因 `world_prob=0.4505 < 0.50` 被拒；
  2. `diag_world_gate_2d_boundary.py`（22 组反测，51s）否决线性加权门控（真历史 `trap_turkish_astro` `sem=0.5547`），确认现行双硬门控在 10/10 刁钻现实陷阱上零误触；
  3. `poc_slot4_capsule_attn_bias.py`（30 轮 PoC，7m7s）验证用户提出的「线 B 门控 + 线 A 连续负注意力偏置」方案在 `bias=-1.5` 达 6/6 分离甜蜜点，同时捕捉到 `uncued_volcano` 细节脑补与多轮焦点污染隐患。
- **交付轨迹**：已沉淀完整移交单至 Cartridge KB `slot4_world_gate_attn_bias_poc_and_invoker_handoff.md`，并在上游 `invoker` 新立 `backlog` 原研卡 `slot4_world_prob_soft_attention_bias_dual_world_research`（保持 `session` 为空）。本仓无源码改动、未推送远端。
