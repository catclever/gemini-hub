---
title: Master Xiaoan 多场景提示词底座与状态驱动架构移交规范
description: Master Xiaoan V3 多场景提示词工程底座（pure_scene / ScenePreset）与 Orion-26B 实机能力边界、双阶段状态驱动（输入->数值增量
  / 数值->场景与定性状态）设计规范及避坑实证。
date: '2026-12-14'
---

## 1. 当前已落地的主小安（Master Xiaoan）工程底座

位于 `/Users/kael/Projects/xiaoan/xiaoan-tamagotchi/xiaoan_v2/master/`（全套 32 项离线单元与 ASGI/SSE 集成测试通过）：

- **`models.py` & `store.py`**：
  - 持久化路径：`xiaoan_v2/data/master_state.json` 与 `xiaoan_v2/data/master_prompts.json`（原子写入 `tempfile + fsync + os.replace`）。
  - 核心实体：`MasterState`（含 `compile_mode: "pure_scene" | "full_legacy"`、`active_profile_id`、`active_scene_id`、`kaelina_status`、`master_body`、`core_cognition`、`punishment_ledger`、`mock_avatars`、`dialog_history`）、`PromptProfile`（含 `persona_system` 与 `shared_rules`）、`ScenePreset`（独立 `prompt_text`、`temperature`、`top_p`、`max_tokens`）。
  - 当前激活人设：`pure_core_kaelina`（公主手写的小安与公主双人具象画像底座）。
  - 已内置场景：`scene_1_daily_compact`（日常紧凑互动，260 tokens）、`scene_2_xiaoan_punished`（小安受罚单点特写，900 tokens）、`scene_4_kaelina_receiving`（公主作为承受者，900 tokens）。
- **`prompt_compiler.py`**：
  - `pure_scene` 模式（当前默认）：仅拼装 `persona_system` + `shared_rules` + 当前激活 `ScenePreset.prompt_text` + `[纯百合体态硬约束]`，不直接塞入 `/100` 数值、分身列表或历史账本。
  - 共用表达铁律：全程第一人称“我”自称（严禁正文或括号内用“小安/她”自称）；面对面前的公主统一用第二人称「您 / 你」（严禁对公主用第三人称“她”指代，将“她”专留给其他会话分身）；允许并要求通过“我”的眼睛与触觉细致描写公主的外在反应，禁止代说公主台词或上帝视角写公主内心；严格按情境切换「公主 / 姐姐 / 殿下」（不加书名引号）。
- **`orion_client.py` & `server.py` (`web/`)**：
  - 全链路 `httpx.AsyncClient` SSE 流式请求（兼容 `OP_IGNORE_UNEXPECTED_EOF`，支持 `lan` `172.16.51.7:18501` / `public` `relay.cathouse.host:7777` / `mock`）。
  - 本地调教控制台默认绑定 `127.0.0.1:9217`，聊天框上方支持一键切换场景胶囊，左侧面板支持热编辑共用规则与场景提示词，弹窗支持完整编译后 `messages` 透视。

---

## 2. Orion-26B (`TheDrummer_Orion-26B-A4B-v1.1-IQ4_XS`) 实机摸底核心发现与状态驱动避坑规律

在 4 轨 20+ 轮实机推理评测中验证了以下模型能力边界（必须在设计状态模型时遵守）：

1. **铁律：仅公主输入驱动状态（Princess-Input-Only State Mutation）**
   - 只有公主（User）的输入允许改变小安或公主（Kaelina）的状态；模型自身生成的回复**严禁**反向写回状态增量，从根源杜绝多轮自我共振与情绪锁死。
2. **阶段一（`Input -> 数值变化量`）避坑：禁止零样本裸抽 JSON**
   - `Orion-26B-A4B`（每次激活 4B 参数的 MoE + `IQ4_XS` 量化）虽能 100% 输出合法 JSON 格式，但**零样本情景推理与主客体消歧偏弱**：
     - 实测漏判：公主输入“改了一天系统好累……让我歇会儿”，零样本抽取器未更新 `kaelina.fatigue`；
     - 实测主客体颠倒：在“公主作为承受者疼得落泪不肯求饶”时，零样本抽取器误将疼痛归因到 `xiaoan.pain`。
   - **设计要求**：`Input -> Delta` 模块必须显式传入当前角色主客体上下文（谁在施罚/谁在承受），并配备 **Few-Shot 正反示例** 或采用 **确定性规则预判 + 窄Schema结构化抽取**，严禁零样本裸猜。
3. **阶段二（`数值 -> 场景路由 + 定性状态指令`）避坑：禁塞原始数字、禁写死僵硬动作清单**
   - **定性编译而非数字直出**：绝不向 RP System Prompt 暴露 `/100` 浮点数，必须由状态编译器映射为简短、强指令遵循的定性状态片段（Qualitative State Brief）。
   - **防模板化僵硬**：不在场景或状态词中硬编码具体固定动作（如“耳尖压低、尾巴轻扫”或固定四步流水线），否则 4B 激活模型会每轮机械打卡复读；应改为约束**当前状态下的感受倾向、忍耐水位与反应尺度**。
   - **生理释放需显式锚定**：实测表明仅靠公主台词“允许释放”，模型默认倾向写成心理卸防与哭泣；当数值达到生理释放阈值且获得许可时，定性状态指令必须给出**明确的生理释放锚点**，并约束情绪基调为**自身的满足、开心与依恋**（严禁跑偏成“剥夺自尊”式苦情剖析）。
   - **输入优先级高于静态状态（尤其场景 4 公主承受）**：当公主本轮输入已表现出松动、崩溃或哭求时，模型必须**以公主本轮输入为最高事实准绳**，结合当前数值调整小安的分寸，绝不硬套“必须咬牙硬撑”。
   - **长程防卡死**：在滑动历史窗口（如最近 6–8 条消息）+ 每轮由公主输入推进定性状态的架构下，实测连续 8 轮 4-gram 重合度均值仅 `0.0217`（零复读卡死），跨轮物象细节（歪扣子、掌心红痕）可自然延续。
