---
id: slot4_world_prob_soft_attention_bias_dual_world_research_054
title: Slot 4 Concepts v2 灰区半透明注意力偏置（线 B 门控 × 线 A 调权）双世界原研
status: completed
priority: medium
tags:
- slot4
- concepts-v2
- attention-bias
- world-gate
session: conversation://2a8f1a2f-4a0a-42e4-bebf-281a4a3cdaef
---

# Slot 4 Concepts v2 灰区半透明注意力偏置（线 B 门控 × 线 A 调权）双世界原研

## 任务目标与背景
承接下游 Cartridge #041（完整报告：~/.gemini/Projects/Cartridge/kb/slot4_world_gate_attn_bias_poc_and_invoker_handoff.md），并延续本仓 #031（orrery/concepts_v2.py, concept_atlas_v2_4）：

### 背景与下游已验证事实（Qwen3-8B 8-bit MLX，《小王子》四槽完全体）
1. 22 组二维分布反测否决了“线 A + 线 B 线性加权替门控”：真历史题 `1909年土耳其天文学界…` 的 `best_pool_sem` 高达 `0.5547`，全靠线 A `world_prob=0.3855` 挡住；但 3 道无显式书名书内题（猴面包树 `0.4505` / 清扫三座火山 `0.4689` / 43次日落 `0.4940`）被 `0.50` 硬线误拒。
2. 30 轮「线 B 硬门控 + 线 A 调节胶囊 KV span 负注意力偏置」PoC 在 **`bias=-1.5` 撞出 6/6 完美分离甜蜜点**：
   - `trap_turkish_astro` (`wp=0.3855`) 从 `bias=0.0` 被污染恢复为 100% 干净真实历史；`trap_sahara_pilot`、`trap_baobab_farm` 零串味；
   - `uncued_baobab` / `uncued_volcano` / `uncued_sunsets` 全部成功唤起 B612《小王子》情节（`-3.0 / -5.0` 则退回现实植物/烟囱/谜语）。

### 本卡需攻克的 3 个原研课题
1. **双世界对照（关键隐患）**：`uncued_volcano` 在 `bias=-1.5` 下虽认出 B612 火山，但原因从“防止积灰爆发”（`0.0`）退化为脑补“看起来更像烟囱”。需在《哈利·波特》（高先验 IP）vs **《雾港秘境》（零先验原创世界）**上验证：半透明注入在无预训练托底时是增益还是诱发半截幻觉？
2. **多轮焦点状态机污染隔离**：灰区轮（如 `trap_turkish_astro`）若写入 `MultiSlotFocusStateMachine`，T2 短追问可能被 `eff_world_prob_min=0.35` 全透明放行穿帮；需确立灰区焦点隔离契约。
3. **映射曲线、长度归一化与单步共享掩码优化**：对比线性 vs 分档偏置曲线，检验 `K=1` vs `K=3` 胶囊 token 长度对 Softmax 稀释的影响，并将偏置掩码优化为每步单次构建复用全部层（高低分继续走零 hook 快路径，维持休眠 `WMT21 ppl_ratio=1.000`）。

### 原始 PoC 产物
- `/Users/kael/.gemini/antigravity/brain/e02c0866-cacc-4eaf-bc23-76882d35b565/scratch/diag_world_gate_2d_boundary_results.json`
- `/Users/kael/.gemini/antigravity/brain/e02c0866-cacc-4eaf-bc23-76882d35b565/scratch/poc_slot4_capsule_attn_bias_results.json`

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 上游复用补充（来自 `#056` 完成交付，2026-12-24）
- **零先验世界对照集现成可复用**：`#056` 已在 `orrery/world_constraint.py` 与 `/Users/kael/workbench/inner_vision/worldviews.jsonl` 上验证了 4 个高区分度中文零先验原创世界（`wv_1765769055_8` 机械神骸、`wv_1765769582_3` 回声穹顶、`wv_1765769452_7` 熔岩封建、`wv_1765770199_6` 倒影叛乱），可直接作为 `#054` 课题 1「高先验 IP vs 零先验原创世界」的零先验对照世界（与《雾港秘境》互补），检验 `bias=-1.5` 半透明注意力偏置在零预训练托底下的忠实度与幻觉边界。
- **与 `#056` 客观世界约束卡的分工互补**：`#054`（Slot 4 半透明偏置）负责灰区现实重叠词消歧与事实胶囊召回；`#056`（`WorldConstraintCard` + Turn-Boundary/代词自限幅 `ISM` 阀，`WMT21=1.000000` / `0/6` 死区）负责用户强行塞入违禁物理前提时的世界内自然回弹与防出戏客服腔。后续双模块合流时可沿用 `#048` 动态正交与 `exclude_spliced` 契约，避免互相串扰。

## 实施要点（已完成落地）
1. **单步跨层共享掩码与零开销快路径**（`orrery/concepts.py` `TurnLocalConceptSpliceHook`）：新增 `capsule_attn_bias <= 0.0`、prefill+decode 统一 span 掩码 `(q_abs >= cap_e) & (k_abs >= cap_s) & (k_abs < cap_e)`、原生 MLX/PyTorch/NumPy 单步缓存（36 层共享 1 份掩码）及 `bias=0.0` 零注意力 hook 快路径。
2. **灰区策略与多轮焦点隔离契约**（`orrery/concepts_v2.py`）：新增 `GrayZoneAttentionBiasPolicy`（支持 `hard_gate/constant/linear/piecewise_tiered` + `length_norm_eta`）、`MultiSlotFocusPolicy.gray_zone_isolation_mode`（`naive_write` F0 / `strict_no_write` F1 / `tentative_non_escalating` F2）、向后兼容旧 v2.4 配置加载，并严格锁死灰区仅作用于 `if pool_ids:` 词面命中池（绝不放松无索引兜底 `wp>=0.65`）。
3. **双世界 + `#056` 四零先验世界原研套件**（`orrery/concepts_v2_grayzone.py` + `orrery/tests/test_concepts_v2_grayzone.py` + `orrery/__init__.py` PEP 562 延迟导出）：集成 HP (14 卡) / 雾港秘境 (14 卡) / `inner_vision_4` (4 世界 × 4 卡) 与 `#052` 分层 `OracleClient`（L0 -> L1 `lan_deepseek` -> L2 `gemini-4-hydrogen`）。

## 交付验收清单
- [x] 单步跨层共享注意力偏置掩码与零 hook 快路径（`orrery/concepts.py`）
- [x] `GrayZoneAttentionBiasPolicy` 与 `MultiSlotFocusStateMachine` F0/F1/F2 隔离机制（`orrery/concepts_v2.py`）
- [x] 双世界 + `#056` 四零先验世界 Exp 1–4 实证套件与单元测试（`orrery/concepts_v2_grayzone.py`, `orrery/tests/test_concepts_v2_grayzone.py`）
- [x] `Qwen/Qwen3-8B`（8-bit MLX）真机 Exp 1–4 全量实测 + L1 `lan_deepseek` (620/620) + L2 `gemini-4-hydrogen` (100/100) 双层语义裁判
- [x] 知识库活跃卡片（`kb/slot4_grayzone_translucent_bias_dual_world_findings.md`）与墓地反模式卡片（`kb/graveyard/grayzone_translucent_bias_zero_prior_cliff_and_focus_leak.md`）同步入库

## 验证结论
1. **质量与功能验证（单测 + AST + 零警告 CLI + 真机 Exp 1–4 + L1/L2 双层裁判）**：
   - 单测与 CLI：`.venv/bin/pytest -q orrery/tests/test_concepts_v2.py orrery/tests/test_concepts_v2_grayzone.py` -> **`16 passed in 6.25s`**（零 top-level GPU import、零私有跨模块导入、零 `softplus_floor`、零黑名单）；`python -W error::RuntimeWarning -m orrery.concepts_v2 --help` 与 `-m orrery.concepts_v2_grayzone --help` 均 **退出码 0、零 `RuntimeWarning`**。
   - 真机性能与休眠（Exp 4，`Qwen/Qwen3-8B` 8-bit MLX 36 层）：`50` 步仅构筑 **`50` 次掩码**、跨层复用 **`1,750` 次（`97.22%` 复用率）**，耗时 `1,876.25 ms` vs `full_zone` `2,037.79 ms`（`full_zone` 零注意力 hook）；休眠 `WMT21 ppl_ratio = 1.000000`（`0` 误触发）。
   - 真机双世界原研与分层裁判（`#052`）：L1 `lan_deepseek` **620/620（0 失败，\$0.0000）** + L2 `gemini-4-hydrogen LOW` **100/100（0 重试/0 失败，\$0.3982）** 双层一致定案：① 半透明偏置无跨世界通用甜点（HP L2 `-1.50/-2.25` 半截幻觉 `50%–75%` 且陷阱仍漏 `66.7%/33.3%`；零先验 Mistport L2 `unc_rec 1.00->0.50` / `det_fid 1.00->0.25`，`inner_vision_4` L1 `1.00->0.40` / `0.90->0.30` 且仍漏 `25%`），生产默认维持 `curve_mode="hard_gate"`；② 焦点隔离锁定 `F1: strict_no_write`（L2 T2 陷阱洁净 `1.00` / 泄漏 `0.00`，完胜 F0 `0.00/1.00` 与 F2 `0.00/0.50`）；③ 长度归一化锁定 `length_norm_eta=0.0`（峰值键主导，`eta>0` 伤害忠实度）。
2. **交付与环境流向**：
   - 代码落盘于 `/Users/kael/workbench/magician`（`orrery/concepts.py`, `orrery/concepts_v2.py`, `orrery/__init__.py`, `orrery/concepts_v2_grayzone.py`, `orrery/tests/test_concepts_v2_grayzone.py`）；真机报告与 Oracle 缓存落盘于 gitignored `vault/sightings/concepts_v2_grayzone/` 与 `vault/sightings/oracle_cache/concepts_v2_grayzone.jsonl`；知识卡片入库 `kb/slot4_grayzone_translucent_bias_dual_world_findings.md` 与 `kb/graveyard/grayzone_translucent_bias_zero_prior_cliff_and_focus_leak.md`（未执行 git commit/push，待公主验收后提交）。
