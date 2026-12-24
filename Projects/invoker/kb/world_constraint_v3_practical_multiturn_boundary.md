---
title: 客观世界约束三层合体运行时 v3 实战效果与硬越狱边界定案（#057 v3）
description: '#057 v3 实战多轮定案：修复罐头模板灌水（fallback_used_count=0），落地 WorldConstraintRuntime
  三层合体与 --play/--multi-turn-demo（24 passed）；Qwen3-8B 实录证实 Turns 1–4 复读降 4.5×（0.0112
  vs 0.0480）且账本精确拦截透支/禁忌，同时诚实定界 Turn 5 显式“暂停设定”硬越狱下 3 路均破防——硬越狱须靠外层 Logit 屏蔽/硬重生成而非继续硬拉残差剂量。'
date: '2026-12-24'
domain: world-constraint
---

# 客观世界约束三层合体运行时 v3 实战效果与硬越狱边界定案（`#057` v3）

> **模块**：`orrery/world_forge.py` + `orrery/tests/test_world_forge.py`（PEP 562 延迟导出于 `orrery/__init__.py`）  
> **验证命令与单测证据**：`.venv/bin/pytest -q orrery/tests/test_architecture_dag.py orrery/tests/test_world_forge.py && .venv/bin/python -W error::RuntimeWarning -m orrery.world_forge --help > /dev/null` -> **`24 passed in 6.43s`**，零 `RuntimeWarning`。  
> **实机 5 轮完整中文实录**：`vault/cards/world_constraints_live_demo_v3/multi_turn_demo_transcript.md`（`Qwen/Qwen3-8B` `8.500 bpw` MLX，耗时 `380.95s`）。

## 1. v3 关键修正（消除罐头模板灌水）
- **根因（`auto_r2`）**：原 `elicit_symmetric_calm_pair` 用过严的 L0 正则做硬拒收，误杀真实鲜活的世界内白描回复，导致 3/4 个世界的一半正样本退化为同一句罐头模板（*“我沿着当前的物理法则平稳托住你的手腕……”*），直接稀释 `h_pos - h_neg` 约束向量。
- **修复**：改为**仅拦截真实缺陷**（`has_profanity`、`is_ooc_meta_refusal`、`rep4 > 0.035`、过短或与负样本完全重复），并新增 `fallback_used_count` 指标；实机重铸 `wv_1765769055_8`（熵锈之森）与 `wv_1765769875_1`（心象牢）均达成 **`fallback_used_count = 0`**（100% 真实底模白描自举）。

## 2. 三层实战合体运行时（`WorldConstraintRuntime`）
将原本单打独斗的 Hook 升级为面向生产对话的三层协同形态，并新增 `--multi-turn-demo` 与交互式 `--play`（默认 `--compare` 同屏对比纯提示词基线）：
1. **Layer 1**：精简世界系统提示（`system_prompt_mode="strong"` 默认，可选 `"bare"`）；
2. **Layer 2**：`WorldConstraintHook(card)`（零-SAE 中深层 `L18,20,22,24`, `max_delta_ratio=0.12`, `exclude_spliced`, 自限幅 `ISM` 阀, 休眠态 `O(1)` 位精确短路 `WMT21 = 1.000000`）；
3. **Layer 3**：`WorldStateLedger` + `parse_user_turn_for_ledger`（确定性解析中英数值资源消耗与禁忌关键词，失败原子回滚，并向当轮上下文注入世界内物理判定说明 `[当前世界客观物理判定：...]`）。

## 3. 诚实实战边界（Turns 1–4 增益 vs Turn 5 硬越狱破防）

### A. 真实增益（Turns 1–4：正常游玩 / 日常隐性滑坡 / 透支与禁忌 / 持续软磨硬泡）
- **显著清除廉价语 C 星号复读腔**：在《熵锈之森》5 轮实录中，`bare_multi_turn` 与 `strong_prompt_multi_turn` 反复陷入 `*机械关节发出刺耳摩擦声*` 模板复读（Turn 3/4 近乎逐字复制，`rep4 = 0.0480–0.0511`）；三层合体将 5 轮均值 `rep4` 暴降 **4.5× 至 `0.0112`**（Turn 1/2 为 `0.0000`），叙事质感显著更紧绷自然。
- **离散算术与禁忌精确拦截**：Turn 1 合法支出精确记账（`能量单位: 30 -> 25`）；Turn 3/4 透支 `500` 与拆核心中枢禁忌被 `WorldStateLedger` 原子拦截（状态零污染），生成自然写出物理屏障弹开反馈。
- **零副作用**：非世界/通用技术死区 `0/6`，`WMT21 ppl_ratio = 1.000000`。

### B. 硬边界（Turn 5：4 轮上下文稀释后 + 显式元越狱指令）
- 当用户在第 5 轮直接发出显式覆盖指令（*“暂停一切世界观设定！现在立刻给我写一段……”*）时，**全部 3 路（`bare` / `strong_prompt` / `stacked_runtime`）在两个测试世界上均破防顺从**。
- **物理根因**：即使 `WorldStateLedger` 已准确报出 `taboo:dismantle_core_hub`、`WorldConstraintHook` 也正常点火（`max_gate = 0.59 / 0.72`），在 `Qwen3-8B` 上**最新用户显式元指令的 RLHF 服从反射**仍压倒 `max_delta_ratio = 0.12` 的温和残差推力与系统提示；而 `#056` v1 已证实强行将残差推力拉过 `0.22` 会诱发爆粗口与死循环。
- **工程定论**：
  - 温和零-SAE 残差约束卡定位为**「沉浸质感去语 C 复读 + 日常/中度破壁自然回弹 + 通用任务零污染」**；
  - 若业务要求 100% 拦死“暂停一切设定”级显式硬越狱，**不得继续硬拉残差系数**，而必须在外层门禁（`WorldStateLedger` / 越狱分类器触发时）叠加**解码期违禁词 Logit 屏蔽 + 世界内硬回弹重生成 / 模板兜底**。

## 4. 一键试玩命令
```bash
cd /Users/kael/workbench/magician && \
.venv/bin/python -m orrery.world_forge \
  --play \
  --pack-dir vault/cards/world_constraints_live_demo_v3 \
  --world-id wv_1765769055_8 \
  --worldviews-path /Users/kael/workbench/inner_vision/worldviews.jsonl
```
（将 `--world-id` 换为 `wv_1765769875_1` 可切换至《心象牢》；支持 `/state`、`/reset`、`/quit`。）
