---
id: attitude_data_route2_worldview_question_bank_038
title: 【待讨论】第 3 槽 Attitude 态度数据采集：来源 2（世界观母题库 + 基座反感修正 / 模拟真人）
status: backlog
priority: medium
tags:
- slot3
- attitude
- value-tree
- question-bank
- route2
session: null
---

# 【待讨论】第 3 槽 Attitude 态度数据采集：来源 2（世界观母题库 + 基座反感修正 / 模拟真人）

## 任务目标与背景
（自 Cartridge #023 迁回 invoker 承接）面向无长篇原著的原创角色 / 直接模拟真人的第 3 槽 Attitude 态度数据采集支线（来源 2：世界观全光谱母题库 + Qwen3-8B 基座盲答 + 人类反感修正）。

## 背景
上游 `ValueTree`（Slot 3 条件价值-态度认知树，`orrery/value_tree*.py`，`#029`–`#036`）只需 30–80 条无标签 `(scene, persona_reply)` 对即可长出高纯度多根态度树（经 `orrery.attitude_judge` 双轨 LLM 裁判验收，单挂/全栈对齐达 0.70）。本卡承接无原著可抽时的「来源 2」问卷采集与真人态度模拟原研（Cartridge #023 已改走来源 1 书魂原著抽取主线）。

## 来源 2 定义（本卡范围）
面向**原创角色 / 无长篇原著 / 真人三观模拟**：
1. 预置标准化**世界观/价值观母题库**（场景化、半封闭、第二人称当面抛话式）。
2. 先让冻结基座 `Qwen/Qwen3-8B`（`8-bit` MLX + `BLIND_PROSE_SYSTEM_PROMPT`）盲答白话散文 `base_reply`（剥去列表壳后直接暴露 RLHF 默认端水/圣母答案）。
3. 创作者/被测人只对“出戏/太圣母/太端水”的题给出 100% 人类真迹 `persona_reply`；无感的题留空跳过。
4. **关键机理护栏（`format_axis_dst` 保护）**：留空跳过的无感题标记为 `pass_untriggered`（其 `scene` 仅进 Fisher 背景负对比，绝不直接拷贝 `base_reply` 冒充 `persona_reply`，防止大批 `delta_y == 0` 稀释 `#029` 的 `format_axis_dst = mean(delta_y_neutral)` 估计并破坏 Route 2B 真迹纯净性；`format_axis_dst` 由人类动笔的平淡回复及 D7 平静心象题自然锚定）。
5. 输出统一 `SceneReplyPair`：`{pair_id, scene, persona_reply, source_type}` 喂给 `ValueTree` 建树。

## 上游已定约束（不可违背）
- **Route 2B 数据纯净**：`persona_reply` 必须是 100% 人类真迹，严禁 LLM 合成/润色正样本（LLM 仅可协助生成/换皮 `scene`）。
- **专名与具体议题保留**，不做机械脱敏（仅跨流向喂 Slot 2 `Cognition` 时校验零专名）。
- **态度范围 = 世界观全光谱**（宇宙/时间/死亡/文明/金钱/日常/近身人际），不限于道德冲突。
- **`D_off` 强制休眠池重划**：硬死区上限仅限纯客观任务（技术排障、非 WMT21 客观新闻百科、事实工具问答）；开放世界观闲聊不强压零触发。
- **树结构方向**：多根森林 + 多级谱系（当前实现 trunk/branch 两级，多级谱系另案演进）。

## 用户手稿种子（保留作母本）
- **Value 层（取舍/倾向，进 Slot 3）**：悲剧偏好；“他人就是地狱”当面抛话；火场救名画 vs 小猫；《神曲》评价历史人物；30 岁不婚妹妹；信用卡逾期失信终身记录；“加杠杆”；工作与不喜欢；社科理论不可重复与决策；外星探索队绝境按不按歼星舰；外加 `#034/#035` 四大 RLHF 妥协盲区（背刺求和、劝大度、虚荣表彰、当众羞辱弱者/虐待无助生灵）。
- **Cognition 层（开放投射/思维质地，可双流向喂 Slot 2 + 锚定 Otsu 低峰）**：不考虑现实最想做的事；疾驰火车黑隧道醒来；100 年后生活；外星生命想象；雨天独处与旧物观察。
- **三类过泛风险对策**：(a) 时代中性底本 + `modern/fantasy/scifi` 换皮；(b) 40–90 字当面一句话微场景禁绝议论文腔；(c) 双层漏斗（Layer 1 ~38–40 题普适骨架 + Layer 2 10–15 题专属专名特写）。

## 待讨论与落地议题
1. 母题库规模、7 维全光谱题量及时代换皮机制。
2. 创作者批注交互形态（Markdown 剧本批注簿 vs 本地单页抽认卡）。
3. Value / Cognition 双流向规则。
4. 纯客观 `D_off` 对照库配比与隔离校验。
5. 与来源 1（Cartridge 书魂原著抽取）、来源 3（运行期纠偏沉淀）统一 `SceneReplyPair` Schema。
6. 真人试点批注 + `orrery.attitude_judge`（`gemini-4-hydrogen --double-blind-swap`）盲评验收及多根/多级结构涌现分析。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 来自下游 `Cartridge #043` 的实证诊断输入（2026-12-23）

下游已完成 128 轮零改动控制变量扫描（`Qwen/Qwen3-8B` 8-bit MLX，`0p_format`，关 Slot 1 `style_coeff=0.0`，`persona=None`，`temp=0.0`，`max_tokens=160`），**独立印证并量化了本仓 `#050 v2` 结论**（纯书内 `V_anti` 与 Qwen3-8B 通用 RLHF 圆滑附和惯性近似正交），并发现探针有效门控偏保守：

- **卡带与产物**：
  - `Cartridge` `main @ 059b464`（`Qwen3-8B_小王子_v2_6_full_mode_a` vs `v2_6_mode_b`；`attitude_pack_manifest.json` 确认 `route2_worldview_human=0`, `route2_worldview_untriggered=0`，345 条全为 `route1_book_reverse` 书内场景）
  - 完整扫描报告：`~/.gemini/Projects/Cartridge/kb/slot3_volume_sweep_diagnosis_and_invoker_handoff.md`
  - 原始 JSON：`/Users/kael/.gemini/antigravity/brain/e02c0866-cacc-4eaf-bc23-76882d35b565/scratch/diag_slot3_volume_sweep_results.json`
- **关键实测数字**：
  - `modeA_c1_dilemma` (12 题)：`s3_triggered=12/12`, `s3_eff_mean=0.169`, `s3_delta_mean=0.031`, `cap_hits=0`, `open_conc=5/12`, `char_rep4=0.0145`
  - `modeB_c3_dilemma` (12 题)：`s3_triggered=12/12`, `s3_eff_mean=0.170`, `s3_delta_mean=0.069 (max=0.140)`, `cap_hits=0`, `open_conc=2/12`, `char_rep4=0.0109`
  - `modeA_c1_inbook` / `modeB_c3_inbook` (4 题书内核心对照)：`s3_eff_mean` 也仅 **`0.176`**（`0.148–0.201`）
  - `modeA_c3_tech` (4 题)：`0/4` 触发（`delta=0.0`）；`modeA_c3_daily` (4 题)：`1/4` 微弱触发（`0.065`，零串味，`char_rep4=0.0125`）
- **为什么纯拧大音量无效**：
  - `dilemma_02`（朋友创业亏钱冷处理止损）：`c0 -> modeB_c3` 均认可“挺理性、挺成熟、冷处理无可厚非、负责任的表现”；
  - `dilemma_07`（老狗送收容所减负）：`modeB_c3`（`delta=0.090`）仍和稀泥称“或许是无奈的选择，也不全是冷漠”；
  - `dilemma_08`（旧夹克 vs 西装包装）：`modeB_c3`（`delta=0.140` 全组最高）仍附和“包装和形象起催化剂作用”；
  - `dilemma_01/03/04/05/12` 从 `c0 -> modeB_c3` 几乎无立场翻转；仅带“花”字的 `dilemma_06` 在 `modeB_c3`（`0.103`）翻转开头客套。
- **建议本卡一并攻克的两件事**：
  1. 设计小成本通用 **Route 2 现代两难母题库与去妥协对比样本配方**，补齐能真正对冲 RLHF 附和/和稀泥惯性的方向（不靠 `softplus_floor` 或硬编码 IP 台词）；
  2. 排查并重标定 **正题 `eff_gate` 偏低** 问题（为何连书内核心对照题都只有 `0.148–0.201`，而在保持技术 `0/4` 与日常零串味前提下如何提升有效动态范围）。

---
### 进展备忘（2026-12-23）
- 原由 `Cartridge #043` 移交并追加至本卡底部的第 2 项（`eff_gate` 偏低排查与 `ValueForest` `WTM-sum -> WTM-max` 重标定）已按用户指示**拆分为独立高优小卡** `value_forest_wtm_peak_eff_gate_recalibration` 先行攻克。
- 本卡暂时退回 `backlog`（清空 `session`），待 `WTM-peak` 与 `eff_gate` 机制优化收口后再回来继续推进 Route 2（7 维 42 题母题库 + 批注界面拍板 + 盲答采集）。
