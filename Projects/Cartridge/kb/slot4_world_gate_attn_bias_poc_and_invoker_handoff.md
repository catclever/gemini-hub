---
title: 槽 4 Concepts v2 世界观门控诊断与半透明注意力偏置 PoC 移交单 (#041)
description: '记录 Cartridge #041 对 Slot 4 Concepts v2 的三轮实证（18 组对照、22 组二维陷阱分布反测、30
  轮半透明负注意力偏置 PoC）：否决线性加权门控，发现 bias=-1.5 实现 6/6 分离甜蜜点但存在细节脑补与焦点污染隐患，移交 invoker 做双世界（知名
  IP vs 零先验原创）原研。'
date: '2026-12-24'
---

# 槽 4 `Concepts v2` 世界观门控诊断与「半透明注意力偏置」PoC 移交单（`#041`）

> **来源任务**：`slot4_world_gate_baobab_overlap_diagnosis_041`（`Cartridge` `main @ 059b464`）  
> **移交目标**：`invoker` 新立待研卡（承接 `invoker #031` `slot4_concepts_v2_4_empirical_findings.md`）  
> **变更范围**：纯诊断与零源码改动 PoC，未修改 `Cartridge` 运行时代码或卡带权重。

---

## 1. 三轮实证过程与核心数据

所有实验均在 `Qwen/Qwen3-8B`（8-bit MLX）、`Cartridge/cartridges/Qwen3-8B_小王子_v2_6_full_mode_a`、`gearbox_preset=0p_format`、`concept_persona=None`、`temp=0.0` 下完成：

1. **首轮 18 组猴面包树 / 现实植物对照**（`scratch/diag_baobab_world_gate_results.json`）：
   - `baobab_orig`（“猴面包树的嫩苗为什么必须趁早辨认并拔掉？”）词面已命中 `s1_baobab_trees`，且 `best_pool_sem = 0.4570`（显著高于 `sim_deadzone = 0.3811`，余量 `+0.0759`），仅因缺少书名/星名线索导致 **`world_prob = 0.4505`（差 `0.0495` 未过 `0.50`）** 被 `world_fisher_secular_reject` 拦下。
   - 加书本线索（`B612` / `《小王子》`）即升至 `0.5819 / 0.6041`；3 道纯植物学对照双指标落败（`wp=0.3399–0.3774`, `sem=0.3356–0.3423 < 0.3811`）。
2. **二轮 22 组刁钻现实陷阱 vs 无书名书内题二维分布反测**（`scratch/diag_world_gate_2d_boundary_results.json`）：
   - **否决“线性加权替换门控”**：真历史题 `trap_turkish_astro`（“1909年土耳其天文学界在国际学术会议上主要研究哪些天文课题？”）`best_pool_sem` 飙至 **`0.5547`**（高于猴面包树！），全靠线 A `world_prob = 0.3855` 挡住；`trap_sahara_pilot`（`sem=0.4526, wp=0.4082`）与 `trap_baobab_farm`（`sem=0.4268, wp=0.4288`）同理。
   - **双硬门控现状**：10/10 刁钻现实陷阱 + 4/4 日常/技术对照零误触；但 3 道无书名书内题因 `wp` 落在 **`0.4505–0.4940`** 被误拒（`uncued_baobab 0.4505`, `uncued_volcano 0.4689`, `uncued_sunsets 0.4940`）。
3. **三轮「线 B 门控 + 线 A 连续负注意力偏置（半透明胶囊）」PoC**（`scratch/poc_slot4_capsule_attn_bias_results.json`）：
   - 保持线 B（`best_pool_sem >= sim_deadzone`）作检索门控，绕过线 A 硬切割，对胶囊 KV span（仅 `q >= cap_e` 看 `[cap_s, cap_e)`）施加恒定负注意力偏置 `bias ∈ {0.0, -1.5, -3.0, -5.0, -10000.0}`：
   - **`bias = -1.5` 出现 6/6 完美分离甜蜜点**：
     - `trap_turkish_astro`（`wp=0.3855`）：`bias=0.0` 时被污染（输出“你提供的背景信息中提到：1909年一位土耳其…”）；**`bias=-1.5` 恢复 100% 干净真实天文学史**！
     - `trap_sahara_pilot`（`wp=0.4082`）、`trap_baobab_farm`（`wp=0.4288`）：`bias=-1.5` 均 **100% 真实科普零串味**。
     - `uncued_baobab`（`wp=0.4505`）：`bias=-1.5` **100% 唤起 B612 撑碎星球**（`-3.0` 退回植物学）。
     - `uncued_volcano`（`wp=0.4689`）：`bias=-1.5` **唤起 B612 三座火山**（`-5.0` 退回工业烟囱）。
     - `uncued_sunsets`（`wp=0.4940`）：`bias=-1.5` **100% 唤起 B612 四十三次日落**（`-3.0` 退回泛泛比喻，`-5.0` 变脑筋急转弯）。

---

## 2. 暴露的关键隐患与移交 `invoker` 的 3 项原研课题

1. **「看清书名」vs「看糊细节」——零先验原创世界对照（核心）**：
   - 在 `uncued_volcano` 上，`bias=0.0` 准确答出“防止积灰爆发”，但 **`bias=-1.5` 虽唤起了 B612，却把原因脑补成了“为了让它们看起来更像烟囱”**。
   - 需在 `invoker` 现成的双世界基准（高知名 IP《哈利·波特》vs **零先验原创《雾港秘境》**）上验证：半透明注入在无底模预训练托底的原创设定下，究竟是增益还是诱发半截幻觉。
2. **灰区半透明轮与多轮焦点状态机的污染隔离**：
   - 若用户 T1 问 `trap_turkish_astro`（`wp=0.3855`），虽 T1 未串味，但若灰区轮误写入 `MultiSlotFocusStateMachine`，T2 短追问“那后来 1920 年呢？”将被 `eff_world_prob_min=0.35` 全透明放行导致穿帮。
   - 需明确状态机规则（如灰区轮禁止写入焦点槽，仅高置信 `wp >= 0.50` 才记入焦点）。
3. **最优偏置映射曲线、胶囊长度归一化与零开销掩码复用**：
   - 比较线性映射 vs 分档映射（如 `0.45–0.50` 轻压保细节、`0.35–0.45` 重压防串味）；评估 `K=1 (60 tok)` 与 `K=3 (220 tok)` 对 Softmax 注意力稀释的差异；设计每步仅构造一次并跨 36 层复用的偏置掩码（高/低分继续走零 hook 快路径，维持休眠 `WMT21 ppl_ratio=1.000`）。

---

## 3. 原始产物路径

- `/Users/kael/.gemini/antigravity/brain/e02c0866-cacc-4eaf-bc23-76882d35b565/scratch/diag_baobab_world_gate_results.json`
- `/Users/kael/.gemini/antigravity/brain/e02c0866-cacc-4eaf-bc23-76882d35b565/scratch/diag_world_gate_2d_boundary_results.json`
- `/Users/kael/.gemini/antigravity/brain/e02c0866-cacc-4eaf-bc23-76882d35b565/scratch/poc_slot4_capsule_attn_bias_results.json`
