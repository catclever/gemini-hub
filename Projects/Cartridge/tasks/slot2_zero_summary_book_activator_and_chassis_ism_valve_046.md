---
id: slot2_zero_summary_book_activator_and_chassis_ism_valve_046
title: 'Slot 2 接入 #055 零摘要整书 BookActivator（L18/20/22 切面分流）与机身可选 ISM 视角阀'
status: backlog
priority: medium
tags:
- slot2
- book-activator
- chassis
- ism
- v2.7
session: null
---

# Slot 2 接入 #055 零摘要整书 BookActivator（L18/20/22 切面分流）与机身可选 ISM 视角阀

## 任务目标与背景
承接 invoker #055（零摘要单书粗粒度书籍激活器 `BookActivator`）与 #056（跨书通用自限幅 `ISM` 视角解耦阀）双盲终审成果，升级 Cartridge v2.7 制卡管线与机身视角能力：
1. **Slot 2 新增零摘要整书制卡通路（`forge.py` + `cognition_book_activator.py`）**：
   - 支持直接消费原生原著 `.txt`（无需 LLM 预先摘录 345 句）跑 `chapter_window` 整章滑动掩码目标句池化（`window_tokens=1024, min_left_tokens=256`，保留 Attention Sink 排除与 `outlier_multiplier=5.0`）、拟合期前景 L2 单位归一化、`K=32` 动态选 K 与早层词面/跨章分散度过滤；
   - **严格执行「认知切面 vs 情节切面」分流契约**：仅过跨章分散度筛的认知切面编入 Slot 2 深承诺层 **`L18/20/22`**（零推断 SAE），单章剧情/设定切面严禁直接注入 Slot 2（仅留给解释图谱或辅助 Slot 4 世界观锚定）；
   - 保留现有 `BookSoulLedger` 通路（专注服务需要正反双极对的 Slot 3，并向后兼容旧 Slot 2 卡带）。
2. **机身（Chassis）接入可选自限幅 `ISM` 视角解耦阀**：
   - 将 `#056` 在轮次边界与代词位置抽取的跨书通用非文学 `v_ism`（`chassis_axes.safetensors`）作为可选视角预设纳入 `chassis/`，仅作用于 `Token-0` 与短前导承诺窗（`lead_window=8~16`），采用自限幅 `deficit = clip(target - proj, 0, target)` 推力并通过 1D `active_delta` 与同层 Slot 2/3 正交；
   - **剂量红线**：默认轻剂量 **`gamma_ism = 0.15~0.18`**（或仅在角色扮演 / 沉浸戏剧档开启，避免 `0.25` 过度柔化纯观点直问题的首句反妥协锋利度）。
3. **明确架构边界**：`#056/#057` 中归属 `inner_vision` 的单世界物理禁忌卡与离散资源算术账本（`WorldStateLedger`）**不**塞入 Cartridge 核心四真槽协议。

**验收红线**：
- 零摘要《小王子.txt》产出的 Slot 2 卡带在 `Qwen/Qwen3-8B` (8-bit MLX) 上与 Slot 3 `ValueForest`（`#044` 标定版）通过动态正交共栖，保持 `WMT21 PPL <= 1.015`、`rep4 <= 0.020`、`story_tech 0/3` 误触，且 `dramatic_scene` 第三人称说书腔与 OOC 客服腔显著收敛；
- 双后端单测与出厂门禁全绿。

*上游溯源*：`invoker/orrery/book_activator.py`、`invoker/orrery/book_activator_steer.py`、`invoker/kb/book_activator_stage1_fullbook_context_findings.md`、`invoker/kb/book_activator_055_final_l1_l2_signoff.md`、`invoker/kb/world_constraint_concise_bipolar_and_ism_findings.md` (#056)。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1
