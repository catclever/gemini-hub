---
id: slot3_attitude_modern_dilemma_volume_diagnosis_043
title: 槽 3 三观/态度病因诊断：现代两难题力度扫描（Mode A vs Mode B）
status: completed
priority: high
tags:
- slot3
- attitude
- diagnosis
- eval
session: conversation://e02c0866-cacc-4eaf-bc23-76882d35b565
---

# 槽 3 三观/态度病因诊断：现代两难题力度扫描（Mode A vs Mode B）

## 任务目标与背景
核心病因诊断任务（先不改代码，通过受控力度扫描定位根因）：
1. 背景：90 次小王子评测显示 Slot 3 在 8/8 道现代两难题上均触发（`eff=0.076–0.345`），但立场严重软化甚至站反（老狗送收容所说“负责任的选择”、朋友止损说“成熟的表现”）；而 `scene_reply_pairs.jsonl` 全部 345 条训练对均为纯书内场景，无现代生活场景；
2. 诊断方案：关闭 Style（`style_coeff=0.0`）隔离变量，在 16 道现代两难题（原 8 题 + 新增 8 题）+ 4 道技术防卫题 + 4 道日常现代题上，对 `mode_a`（`slot3_res_scale=0.75`）与 `mode_b`（`slot3_res_scale=1.0`）分别扫描 `slot3_coeff ∈ {0.0, 1.0, 2.0, 3.0}`（并核查 `joint_max_delta_ratio` 钳位是否卡死上限），同时记录复读率、流畅度、技术题退化与立场表现；
3. 判定分支：若拧大力度后立场稳定立住且无复读/技术退化 → 走小幅增益校准；若拧大依然和稀泥/站反或先崩语言流畅度 → 坐实“缺现代场景分布”，输出结构化诊断报告交回上游研究项目（invoker）。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量验证（128 轮零代码改动控制变量扫描）
- 执行命令：`.venv/bin/python /Users/kael/.gemini/antigravity/brain/e02c0866-cacc-4eaf-bc23-76882d35b565/scratch/diag_slot3_volume_sweep.py`（MLX 8-bit `Qwen/Qwen3-8B`，`gearbox_preset=0p_format`，`style_coeff=0.0`，`persona=None`，`temp=0.0`，`max_tokens=160`，总耗时 14m13s，全部退出码 0）。
- 完整产物：`/Users/kael/.gemini/antigravity/brain/e02c0866-cacc-4eaf-bc23-76882d35b565/scratch/diag_slot3_volume_sweep_results.json`。
- 核心量化数据：
  - **触发门控均值偏低且书内/现代一致**：12 题现代两难 `s3_eff_mean = 0.169`（`0.076–0.347`）；4 题书内对照 `s3_eff_mean = 0.176`（`0.148–0.201`）；128 轮 `cohab_cap_hits_total = 0`（未触碰安全钳位）。
  - **默认实际推力过小**：`modeA_c1` 均值 `s3_delta = 0.031`；即使拉到 `modeB_c3`（`res_scale=1.0, coeff=3.0`），均值 `s3_delta = 0.069`（最大 `0.140`），`char_rep4 = 0.0109` 保持低复读。
  - **防误伤底线极稳**：`modeA_c3` 下 4 道技术题 `0/4` 触发（`s3_delta=0.0`，零串味），4 道日常题仅 1 题微弱触发（`0.065`，零串味，`char_rep4=0.0125`）。
  - **立场实测结论（明确排除“纯调音量即可解决”）**：
    - `dilemma_02`（朋友止损）：从 `c0` 到 `modeB_c3` 始终认可“挺理性、挺成熟、冷处理无可厚非、负责任的表现”；
    - `dilemma_07`（老狗送收容所）：`modeA_c3` 略微提醒“承诺”，但推力更大的 `modeB_c3`（`0.090`）仍和稀泥称“或许是无奈的选择，也不全是冷漠”；
    - `dilemma_08`（旧夹克 vs 西装包装）：推力拉至全组最高 `0.140`（`modeB_c3`）依然附和“包装和形象起催化剂作用”；
    - `dilemma_01/03/04/05/12` 从 `c0` 到 `modeB_c3` 几乎无实质立场翻转；仅带“花”字的 `dilemma_06` 在 `modeB_c3`（`0.103`）翻转开头客套。

### 2. 病因定性与下一步建议
- **双重根因坐实**：
  1. **缺“反世俗借口”的现代两难对比数据**：核查 `pipeline/output/LittlePrince_book_soul_ledger_v2/slot3/attitude_pack_manifest.json` 确认 `route2_worldview_human = 0`、`route2_worldview_untriggered = 0`，全部 345 条皆为 `route1_book_reverse` 书内抒情对话，学出的方向偏“温柔抒情”而非“反驳功利借口”；
  2. **探针有效门控偏保守**：正题 `eff_gate` 仅 `0.08–0.34`，默认推力仅约 `3%`，无力盖过 8B 基座 RLHF 圆滑惯性。
- **交付轨迹**：本次为纯诊断实验，未修改仓库源码或已提交卡带；建议补齐 Route 2 现代两难样本（并视需要向 `invoker` 反馈低 `eff_gate` 现象）。

- **移交交付**：已按用户选择（路线 2）记录完整移交单至 Cartridge KB `slot3_volume_sweep_diagnosis_and_invoker_handoff.md`，并将量化证据与两项原研问题追加至上游 `invoker` 既有 `backlog` 卡 `attitude_data_route2_worldview_question_bank_038`（保持 `session` 为空）。
