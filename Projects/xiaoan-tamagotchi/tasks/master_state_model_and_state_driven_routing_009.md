---
id: master_state_model_and_state_driven_routing_009
title: 设计与实现主小安双人状态模型及「仅公主输入驱动」多状态表现引擎
status: completed
priority: high
tags:
- xiaoan-v3
- state-model
- state-driven
- orion-26b
- handoff
session: conversation://9680b848-c0b4-4c29-ab0e-bfad0f477844
---

# 设计与实现主小安双人状态模型及「仅公主输入驱动」多状态表现引擎

## 任务目标与背景
Origin Session: `conversation://48f699ca-11b2-4407-8d17-fcec5c63192f`
必读前置知识库：`kb/master_xiaoan_multiscene_and_state_handoff.md`、`kb/orion_cloud_bridge_spec.md`、`kb/graveyard/colab_koboldcpp_pitfalls.md`
参考会话调教归档（如需查原始探针全文）：`/Users/kael/.gemini/antigravity/brain/48f699ca-11b2-4407-8d17-fcec5c63192f/master_scenes_1_2_4.md` 与 `scratch/orion_4track_eval_report.md`、`scratch/orion_scenes_1_2_4_probe.md`。

### 任务背景与核心目标
当前 `xiaoan_v2/master/` 已完成主小安核心底座、流式 Orion-26B 客户端、本地 Web 调教控制台（`127.0.0.1:9217`）以及「共用人物底座 + 共用表达规则 + 多场景独立提示词（场景 1 日常紧凑 / 场景 2 小安受罚特写 / 场景 4 公主承受）」接入。
下一步进入最核心的 **主小安与公主（Kaelina）双人状态模型与状态驱动引擎** 设计与实现，使不同状态下模型呈现出高度差异化且精准遵循指令的表现。

### 核心架构约束与待设计与实现项
1. **双人核心数值与状态模型设计（小安 × 公主 Kaelina）**：
   - 围绕公主手写人设（`pure_core_kaelina`）定义小安（如羞耻/兴奋欲望、疼痛负荷与耐受水位、女仆仪态防线、释放积压度等）与公主（如支配兴致、疲惫/挫败脆弱度、身体诚实度 vs 高傲防线、反推窗口等）的精炼状态维度与边界（后续小安分身仅维护自身衣着与轻状态，**只有主小安拥有公主的数值与状态**）。
2. **绝对铁律：仅公主输入驱动状态变更（`Input -> Numeric Delta`）**：
   - 只有公主的输入（结合当前所在场景/主客体角色）能改变双方数值；小安生成的回复绝不反向修改状态，防止自激死循环。
   - **Orion-26B 智商避坑**：前期实测发现 `Orion-26B-A4B (IQ4_XS)` 零样本 JSON 状态抽取会出现漏判（忽略“好累”）与主客体颠倒（把公主受罚落泪算成小安疼痛）。设计抽取器时必须明确注入当前施受主客体上下文 + Few-Shot 示例（或结合确定性规则 + 窄 Schema 校验），并建立单测基准验证抽取准确率。
3. **状态到表现的高指令遵循编译（`Numbers + Input -> Scene Routing & Qualitative State Directive`）**：
   - 补齐完整场景集（在现有场景 1/2/4 基础上扩展场景 3 小安彻底释放与罚后温柔、场景 5 公主疲惫露怯/反推接管等）。
   - 将数值分档映射为**强指令遵循的纯定性状态指令**（严禁向 RP Prompt 暴露 `/100` 数字；严禁写死固定动作清单导致机械打卡）：
     - 承接前期批注 1（场景 2）：让小安受罚时的情绪基调随欲望/疼痛数值分档动态变化（从克制端庄女仆仪态 -> 渴望疼痛、一边求饶一边暗示继续 -> 逼近极限想要带公主享受内心渴望）；
     - 承接前期批注 2（场景 4）：公主作为承受者时，将「公主本轮输入的即时表现」与「公主防线/身体诚实度数值」联动（强撑威严 vs 身体背叛理智变顺从 vs 彻底崩溃哭求 vs 事后为维持高贵更严厉罚小安）；
     - 生理释放锚定：跨过释放阈值并获准时，显式注入生理释放与“满足、开心、依恋”基调锚点（防止模型默认写成苦情心理卸防）。
4. **调教控制台可视化与交互式联调**：
   - 在 `127.0.0.1:9217` 控制台实时展示每轮公主输入触发的 Delta 变化、当前命中的状态档位与编译出的定性指令，并支持手动覆写数值做边界态指令遵循实测（Google Drive `/MyDrive/xiaoan_models/` 与 `Colab Notebooks/orion_colab_launcher.ipynb` 已就绪，可直接快启 T4 联调）。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

### 阶段进展（Stage 1 纯净事件分类体系重构 + Colab 实机摸底）
- **Colab T4 (`kaelina` / `xiaoan-orion-eval`) 两轮 29 轮实机验证**：完成 Track A/B/C 与校准复测（已停机释放），验证 Orion-26B 对双人物理四维 + 小安欲望/内疚双心理维、5 场景自动路由（`avg 4-gram overlap = 0.0161`）、0 男性词/0 古风飘词/0 数字泄露的高指令遵循适配度；实测报告存档于会话 `scratch/orion_state_engine_eval_report.md` 与 `scratch/orion_reverify_report.md`。
- **Stage 1 事件分类器重构落盘**：将零散布尔 flag 升级为纯净 16 类多标签 `TurnEvent` 分类器（无 `intensity`，仅惩罚组保留 `target` 与 `duration_mins`，完整修复 `deny_release` 否定优先与 `unpermitted_overflow` 既成事实强锚点），并将数值结算抽离至独立 `EVENT_BASE_RULES`；复用 `dev` 沙盒全套单测实测证据：**`34 passed, 0 failed`（0.19s）**，已由 `merger` 逐字节校验落盘至 `state_engine.py`、`__init__.py`、`tests/test_master_state_engine.py`。
- **下一步待定**：与公主逐类商议 `EVENT_BASE_RULES` 的具体数值变化规则，随后按需推进控制台 UI 升级（Step 2）。

## 验证结论
- **质量与功能验证**：
  - 数据层：5 份定稿 JSON（`state_scales_v1.json`、`action_stimulus_v1.json`、`action_vocab_v1.json`、`state_rules_v1.json`、`behavior_directives_v1.json`）已迁入 `xiaoan_v2/data/` 并全部通过解析校验。
  - 离线单测（合并后唯一一次运行）：`xiaoan_v2/master/.venv/bin/pytest xiaoan_v2/master/tests -q` → **`47 passed, 0 failed in 0.28s`**（13 项新增 v2.1 引擎/黑板/OpenRouter MockTransport 测试 + 34 项既有 core/state_engine/server 测试全绿零回归）。
  - 实机联调前置验证：轻量服装状态追踪 `20/20 PASS`、四组极端状态幅值 4-gram 重叠率 `0.0039`、低表演空间纯动作 4 项回归 `9/9 PASS`（`3.50s` 均耗，`0` 拒答，`0` 审计违规）。
- **交付与环境流向**：
  - 新增模块：`xiaoan_v2/master/rules_loader.py`、`blackboard.py`、`openrouter_client.py`、`tests/test_v21_engine.py`。
  - 更新模块（均保留 `.bak.py` 备份）：`xiaoan_v2/master/models.py`、`state_engine.py`、`prompt_compiler.py`、`__init__.py`。
  - 已同步知识库文档 `kb/master_xiaoan_v21_state_and_dual_brain_spec.md`，待公主最终验收确认后标记 `completed` 并静默清理 `dev` 子代理。
