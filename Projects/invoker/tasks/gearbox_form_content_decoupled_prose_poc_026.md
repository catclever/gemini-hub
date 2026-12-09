---
id: gearbox_form_content_decoupled_prose_poc_026
title: 探索软前缀形式与内容解耦蒸馏（同源保真改写 + 裸模实义锚定 + 低秩瓶颈 PoC）
status: completed
priority: high
tags:
- orrery
- gearbox
- decoupling
- poc
session: conversation://80e15f0d-0a59-4212-b0b2-7aa8bd1e1e0a
---

# 探索软前缀形式与内容解耦蒸馏（同源保真改写 + 裸模实义锚定 + 低秩瓶颈 PoC）

## 任务目标与背景
实现中文 `P_prose` 软前缀「形式与内容解耦蒸馏」PoC，解决现有 Layer 0 全维 KL 蒸馏把“去壳排版”与“平实说教语气/题材惯性”耦合的问题，保持运行时 `[16, 4096]` `.safetensors` 契约完全不变：

1. **纯去壳指令与多语调增强题库 (`orrery/gearbox.py` & `orrery/__init__.py`)**：
   - 新增 `PURE_DESHELL_DIRECTIVES_BY_LANG`（仅做结构负约束，不含弱化幽默/锐度的文风词）与 `REWRITE_DESHELL_SYSTEM_PROMPTS_BY_LANG`。
   - 新增 16 条严格不与 `dial_eval_heldout.jsonl` 及 10 道中文域外评测题重叠的多语调训练题 `ZH_MULTITONE_EXTRA_TRAIN_PROMPTS`，并通过 `build_zh_multitone_prose_prompts` 拼接 `zh/dial_train.jsonl` 共 36 题。
2. **形式枢轴掩码与双分布实义锚定蒸馏 (`fit_turn_local_gear_prefix_mlx`)**：
   - 新增 `_collect_shell_token_ids` 与 `_compute_format_pivot_weights`（句首 `1.0`、标点换行枢轴 `0.85`、句中实义位置 `0.15`、裸模壳概率涌现位加权抬升）。
   - 支持 `distill_mode="content_anchored"`：Stage A 先产裸模草稿 `raw_ans` 再经同源保真改写得无壳答案；Stage B **严禁用含 `raw_ans` 的改写提示算 logits**，改为以纯 `[system: eff_system_prompt, user: q_txt] + ans_ids` 与屏蔽壳 token 后的无提示裸模 `[user: q_txt] + ans_ids` 预融合分布 `q_fused = w_fmt * q_fmt + (1 - w_fmt) * q_base` 缓存 Top-128，叠加 `shell_unlikelihood_weight`（默认 `1.5`）与可选低秩瓶颈参数化 `low_rank_r`（如 `r=4`，行范数投影 `[r_min, r_max]`）。
   - 接入 `add_custom_gears_to_bundle`、`run_gearbox_stage2_multigear`、`_run_dry_run_smoke` 与 CLI `--distill-mode` / `--low-rank-r` / `--shell-unlikelihood-weight`。
3. **验证目标**：
   - `orrery/tests/test_gearbox.py` 全离线单测与 `--dry-run-smoke --distill-mode content_anchored --low-rank-r 4` 零警告通过；
   - 本地 `Qwen/Qwen3-8B`（`8-bit` MLX）实训 `qwen3_8b_gearbox_v2_zh_decoupled_poc`（不覆盖现役 `v2_full`），并在标准 `zh` held-out（`prose>=0.90, tech=1.00, ppl=1.0000`）与 10 道中文极端域外题上同台对比 `baseline` vs `v2_full` vs `decoupled`，验证 `>=9/10` 洁净脱壳且幽默/论点锐度与裸模实义保留显著提升。

参考 KB：`~/.gemini/Projects/invoker/kb/gearbox_turn_local_ephemeral_clutch_stage1_findings.md`

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 实测结果与四路同台验证结论（待用户评审是否扩语种或合并进主战包）

### 1. 质量与工程回归验证
- 合入后唯一一次回归执行 `.venv/bin/pytest -q && .venv/bin/python -W error::RuntimeWarning -m orrery.gearbox --stage add-gear --dry-run-smoke --distill-mode content_anchored --low-rank-r 4` -> **`168 passed, 2 skipped in 27.15s`**（2 个 skipped 为既有 GPU 对照），CLI 退出码 `0`、零 `RuntimeWarning`。
- 校准版实验权重与完整对比报告独立保存在 gitignored 本地库，未覆盖现役 `qwen3_8b_gearbox_v2_full`：
  - `vault/sightings/gearbox/qwen3_8b_gearbox_v2_zh_decoupled_poc.safetensors` + `_config.json`
  - `vault/sightings/gearbox/zh_decoupled_prose_poc_report.json`

### 2. 标准 `zh` 留出集全门控验收（`decoupled_P_prose_v2`, 36 题多语调、`full-rank`、`content_floor_weight=0.65`、4-token 句边界、列表引导词屏蔽、`epochs=8`, `kl_window=56`, `loss: 1.7687 -> 0.4476`）
- `held_out_prose` (`10` 题): **`1.00`** (`rep4=0.0101`, `len=279.6`) vs `v2_full` `1.00` (`rep4=0.0117`) vs `baseline` `0.10` (`rep4=0.0624`)
- `held_out_multiturn` (`4` 题): **`1.00`**
- `held_out_tech` (`8` 题): **`1.00`** (`mean_gate_g=0.0`)
- `independent_ppl_gate` (`16` 条新闻): **`ppl_ratio=1.0000`** (`0` 误触)

### 3. 10 题中文极端域外四路同台对照（帕累托前沿实证）
| 条件 | 域外脱壳率 (`10` 题) | `mean_rep4` | 相对裸模二元组召回率 | 相对裸模 Jaccard | 平均字数 |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `baseline`（裸模） | `0.00` (`0/10`) | `0.0480` | — | — | `292.8` |
| `v2_full_P_prose`（常规全句 KL） | `1.00` (`10/10`) | `0.0178` | `0.2107` | `0.1218` | `222.2` |
| `decoupled_v1_r4_w015`（低秩 `r=4`, `w=0.15`） | `0.30` (`3/10`) | `0.0367` | `0.4031` | `0.2518` | `288.3` |
| **`decoupled_P_prose_v2`**（校准全秩 `w=0.65`+引导词屏蔽） | **`0.90` (`9/10`)** | `0.0309` | **`0.2887` (`+37%`)** | **`0.1610` (`+32%`)** | `282.4` |

- `v2` 显著恢复了职场吐槽的情绪张力、法律《民法典》第七百一十三条细节、药理 NSAIDs/COX/前列腺素机制与商务拒信可用引文格式；仅强列表诱发的 `ood_recipe_steps` 在退火后半段漏出 `### 材料：` 清单（`shell_score=8`）。

（勘误：`held_out_prose` 实测 `mean_char_len` 为 `290.9`。）

## 验证结论 (PoC 采纳与单离合器收敛)
- [x] `zh` `decoupled_v2` 偏纯结构 `P_prose` 离合器已合并至唯一规范包 `vault/sightings/gearbox/qwen3_8b_gearbox_v2.safetensors`（与 `en/fr/ja` `P_prose` 共同构成 `gearbox_v2_clutch`）。
- [x] 相关研究经验已沉淀至 KB (`layer0_multigear_soft_prefix_non_composability.md` & `gearbox_v2_single_structure_clutch_contract.md`)，代码与产物已由 `#028` 完成收敛清理。
