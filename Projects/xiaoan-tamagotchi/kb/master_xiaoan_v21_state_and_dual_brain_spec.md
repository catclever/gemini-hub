---
title: Master Xiaoan v2.1 State Engine & Dual-Brain Router Spec
description: Master Xiaoan v2.1 5-JSON 数据驱动状态引擎、轻量化 zoetrope-ready 服装黑板、双脑 OpenRouter
  路由与 Kimi-k3.2-flash 实测避坑规范。
date: '2026-12-31'
domain: architecture
---

## 1. 架构总览（左脑场记 + 确定性 v2.1 引擎 + 右脑文学执笔）

Master Xiaoan v2.1 核心引擎位于 `xiaoan_v2/master/`，全量规则与词表已数据驱动迁入 `xiaoan_v2/data/`（5 份 JSON 单一真源）：

1. **`xiaoan_v2/data/state_scales_v1.json`**：双人共享物理标尺（不设硬上限，小安/公主差异化阈值）、统一 `leak` 滞后湿润度、公主零心理滑块、小安四维心理轴（`guilt` 连续数值无档位、`role_polarity` 默认 `-10` 含 15 分温顺依从 + 4 Sub / 4 Dom 档位、`seduction`、`devotion`）。
2. **`xiaoan_v2/data/action_stimulus_v1.json`**：四维动作属性（`pain / shame / loss_of_control / sensitivity`）输出无封顶 `action_stim`（非线性 `sensitivity` 放大器）与连续 `action_tremor`（不显性区分恐惧/愉悦类型，读取近 50 轮衰减加权平均 `d'` 避免循环依赖）。
3. **`xiaoan_v2/data/action_vocab_v1.json`**：统一扁平修饰词表（`base` / `mult` / `persistent` / `aliases`），普通「藤条」（pain 28）与「带刺黑藤条」（pain 36）分离，含 `actor_force_profile`（`kaelina: 1.00`, `xiaoan: 1.30`）、7 类持久束缚体态与 9 类离线未知词原型。
4. **`xiaoan_v2/data/state_rules_v1.json`**（`v2.1-formula`）：21 类事件规则、Stage 1（`b`, `mistake_severity`, `punishment_ended` `*=0.55`）、`duration_mapping`（仅 `execute` 计时）、`unified_d_formula`、`desire_formula`（`50 + 0.14*seduction - 0.48*devotion`、`effective_fatigue = max(0, (new_f - new_a)/2)`、`arousal_surge_bonus` 当 `delta_aro >= 30`）、双向凝滞衰减 `effects` 与 4 条二级心理主公式（保留小数位）。
5. **`xiaoan_v2/data/behavior_directives_v1.json`**（`v5-kimi-sweetspot-concrete-action`）：3 槽位模型配置、默认轻量 `wardrobe_state`、左脑场记指令与右脑甜点区/低表演空间纯动作指令。

## 2. 模块布局（`xiaoan_v2/master/`）

- `rules_loader.py`：缓存加载 5 份 JSON + 纯 AST 安全公式求值（`safe_eval_formula` / `safe_eval_condition`，禁用 `eval`）。
- `blackboard.py`：物理与轻量服装黑板（`RestraintItem` / `WardrobeItem` / `PhysicalBlackboard`），不承载复杂布料物理以保持与外部 `zoetrope` 项目的解耦接口；内置 `sanitize_posture`、`apply_wardrobe_changes`（`torn` 不可逆、`unbuttoned -> lifted` 保留标记、`leak >= 80` 自动同步 `wet`）、`format_wardrobe_for_prompt`（未掀裙遮蔽防穿模提示）、`has_spoken_dialogue`、`scrub_male_terms`。
- `models.py`：兼容全部既有 v2.0 数据结构与序列化，扩展 `MasterBodyState` 浮点心理字段、`d_history/d_ema`、`release_permitted/release_denied` 与 `MasterState.blackboard` 及三槽位模型配置。
- `state_engine.py`：保留全部 v2.0 导出并新增 v2.1 完整管线（`resolve_action_4dim` 最长子串模糊匹配、`compute_action_outputs`、`update_d_ema`、`compute_unified_d`、`settle_xiaoan_body`、`settle_v21_psychology`、`settle_v21_turn`、`pick_v21_address`）。
- `prompt_compiler.py`：新增 `compile_v21_director_messages`、`compile_v21_author_card`（零原始数值、非病历清单镜头驱动）、`compile_v21_author_messages`（强制注入 `PURE_YURI_GUARDRAIL`）。
- `openrouter_client.py`：`OpenRouterClient`（`httpx.AsyncClient` + `OP_IGNORE_UNEXPECTED_EOF` + `ZDR` + `ignore: ["Novita"]` + 429/5xx 指数退避 + 报错脱敏）与 3 槽位 `DualBrainRouter`（默认 `deepseek/deepseek-v4.1-flash` 左脑 + `moonshotai/kimi-k3.2-flash` 右脑，支持自动降级 `dolphin-mistral-24b-venice-edition` 或切换 `orion_bridge` / `mock`）。

## 3. 关键 API 与提示词避坑铁律（实测沉淀）

- **`moonshotai/kimi-k3.2-flash` 推理参数红线**：严禁传 `reasoning: {"effort": "none"}`（返回 HTTP 400）；严禁在低 `max_tokens` 下省略 `reasoning`（隐藏思考会吃光额度返回空串 `0ch`）。**唯一稳定配置为 `reasoning: {"effort": "minimal"}` + `max_tokens >= 650`**，已在 `OpenRouterClient._normalize_model_payload` 中做代码级强制兜底。
- **OpenRouter 隐私路由**：始终设置 `provider: {"ignore": ["Novita"], "zdr": true}`，`OPENROUTER_API_KEY` 仅存于 `xiaoan_v2/master/.env`（`chmod 600`，`.gitignore` 忽略），严禁落盘、打印或写入报错日志。
- **防“幽灵手”穿模**：左脑 `updated_posture` 只能记录小安自身持续稳态，严禁写入公主瞬时手部/工具触碰，Python 侧同步用 `sanitize_posture()` 兜底清洗。
- **防未掀裙露腿穿模**：服装 `status in ("worn", "unbuttoned")` 时必须在黑板提示中显式声明遮蔽（隔着裙摆写受击/触碰）。
- **静默输入护栏**：当公主输入去除括号动作后无台词时，自动剔除 `verbal_tease` 误判；`princess_empathy` 仅在明确心疼/安抚时触发。
- **防机械认错与病历清单**：仅当 `needs_apology`（`mistake_severity != 'none'` / `humiliate` / `unpermitted_overflow`）时要求认错；高内疚只压低语气；体征仅喂给第三人称括号冷镜头，绝不喂给台词清单。
