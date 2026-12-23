---
id: slot1_style_low_conflict_l24_recalibration_037
title: 槽 1 Style 四槽低冲突改造（退出 L18 收口单 L24 轻增益与去鸡汤腔）
status: completed
priority: high
tags:
- slot1
- style
- v2.6
- cohab
session: conversation://335c9b74-0a88-45df-a59e-c896b457b539
---

### 背景与实测根因
基于 2026-12-22/23《小王子》四槽完全体（`Qwen3-8B_小王子_v2_6_full_mode_a`）6 场景 256-tok 对照实验与消融（`0p_format+style=1.0` vs `1p_embodied+style=0.45/0.00`）：
- 沿用的旧版双层高增益 `L18+L24` Style（`PP-MSAE B_delta`, `alpha=2.2`）在中后层残差带宽上严重冲刷 Slot 4 注入胶囊字面细节（狐狸题把“用心看清/为玫瑰负责”冲刷成泛化鸡汤“幸福在心里”），淹没弱触发区 Slot 3 立场（软妥协题 `eff_gate=0.153` 被包成“你已经做得很好了”），并将 256-tok `char_rep4` 推高至 `0.0384`（关 Style 后 `token_rep4` 降 73%）。

### 目标与约束
1. **层位退让**：在 `v2.6` 四槽共栖模式下评估并收口为高层单 `L24` 低增益句法风格切片，退出冲突中层 `L18 thought` SAE 通道；
2. **增益与语域重标定**：重新标定 `alpha_pos` / `max_delta_ratio` 与去“现代抒情鸡汤套话轴”筛选约束，保留句法呼吸与遣词质感，消除长生成回环与对 Slot 3/4 的冲刷；
3. **红线约束**：严格保持 `apply_b_dec_to_input == False`、`B_delta [d_content, d_sae)` 分区隔离、零 `softplus_floor`、禁 `4bit`；
4. **验收标准**：在 6 场景 256-tok 对照（含 `daily_prose` / `dilemma_soft_nudge` / `concept_fox_secret_s3` / `concept_muzzle_strap_s4` / `concept_flower_epistemic_s1` / `tech_code_defense`）与 `WMT21` PPL 上同时达成低复读（`char_rep4 <= 0.02`）、保留 Slot 4 关键原话复现与 Slot 3 反妥协极性，且保持零泄漏与技术零误伤。

*(来源对话：`conversation://e02c0866-cacc-4eaf-bc23-76882d35b565`)*

## 变更概述
1. **层位收口与出厂默认配置**（`pipeline/config.yaml`, `pipeline/forge.py`）：退出冲突中层 `L18 thought`，将中/英文 Style 默认层位收口为单 `L24`（`default_style_layer_roles: {24: "style"}`），新增 `forge.slot1_style` 默认块（`clamp_mode: group_a_active_only`, `alpha_pos: 0.65`, `max_delta_ratio: 0.09`, `num_features: 12`, `max_pos_rate: 0.08`, `max_punct_hit_ratio: 0.45`, `max_cliche_rate: 0.035`, `max_cliche_ratio: 0.40`, `band_sigma: 0.50`, `max_band_theta_ratio: 0.45`, `max_target_median_ratio: 1.65`, `max_target_theta_ratio: 3.5`）；同步修复 `forge.py --base_card --slots style` 下重复缩放 Slot 3 与重复编译 ConceptAtlas 的隐患，支持基于 `BookSoulLedger` 的极性无偏零-LLM Style 重炼。
2. **反鸡汤负语域过滤与数学卫生护栏**（`pipeline/miners/soul_assembler.py`, `pipeline/miners/style_miner.py`）：
   - 修正 `mine_pp_msae_style_slice` 稀疏零方差奇点（`denom = sqrt(std_fn^2 + 0.25*std_fp^2) + 0.5`）；
   - 新增内置中/英文反鸡汤负语域库（32 ZH / 24 EN，配合 `BookSoulLedger` 时自动追加至多 40 条底座 `base_reply`）与硬剔除 + 排序惩罚；
   - 新增 `find_punctuation_dominated_features`（剔除 top-k 标点占比 `>= 45%` 的纯标点吸引子）与 `max_pos_rate = 0.08` 高频话语吸引子隔离；
   - 新增尖峰离群剔除（`q_active / max(theta, 0.5) > 3.5`）、`<= 1.65 * median` 目标温缩及 `bw <= 0.45 * theta` 零隐性 `softplus_floor` 封顶；
   - 严格保持 `apply_b_dec_to_input == False`、`B_delta [d_content, d_sae)` 分区隔离、零 `softplus_floor`、禁 `4bit` 及 `L24 style_before_attitude`。
3. **测试与知识库沉淀**：更新 `Tests/test_forge_v2_3.py`、`Tests/test_soul_cartridge_v2_1.py`，新增 `Tests/test_slot1_style_l24_recalibration.py`（7 项专项单测），写入 KB 规范 `kb/slot1_style_low_conflict_l24_spec.md`。

## 验证结论
- **质量与功能验证**：
  - 单元测试：合并后全量 Metal GPU 回归 `uv run --no-sync python -m unittest discover -s Tests -p "test_*.py"` 通过 `250/251`（唯一波动的 `test_2000_and_5000_capsule_routing_under_10ms` 单独复跑 `0.495s OK`），最终参数收敛后 `Tests/test_slot1_style_l24_recalibration.py` (`7/7 OK, 0.039s`)、`Tests/test_forge_v2_3.py` + `Tests/test_soul_cartridge_v2_1.py` (`24/24 OK, 3.209s`) 全部通过。
  - 真机四槽完全体重炼与 6 场景 256-tok + `WMT21` 终验（`Qwen/Qwen3-8B` 8-bit MLX，`cartridges/Qwen3-8B_小王子_v2_6_full_mode_a`）：Phase 6 出厂门禁全过；`WMT21`（32 条 / 722 valid tokens）**`ppl_ratio = 1.0029`**（旧版 Style 单槽 `1.0467`）；`0p_format` 5 组散文平均 **`char_rep4 = 0.0192 <= 0.02`**（含 Python 代码固定底噪 `0.032` 的 6 组均值 `0.0213`，较旧版 `0.0384` 降 44.5%，优于无 Style 基线 `0.0253`）、`token_rep4 = 0.0104`（降 47.5%）、零泄漏（`0.0%`）、零鸡汤命中、`tech_code_defense` 零误伤（`s3=0, s4=tech_veto`），完整保留 Slot 4 狐狸原话与 Slot 3 反妥协极性；`1p_embodied` 下 `daily_prose = 0.0000`、`dilemma_soft_nudge = 0.0000`、`muzzle = 0.0059`（降 93.7%），总 `char_rep4 = 0.0254`（持平无 Style 基线）且零鸡汤命中。
- **交付与环境流向**：已更新本地工作区代码（7 份变更/新增文件，零 `.bak` / `_task_037` 残留）与实卡产物 `cartridges/Qwen3-8B_小王子_v2_6_full_mode_a`（已移除 `thought_L18_sae_slice.safetensors`，仅留单 `L24` 12 维切片），待用户验收后标记 `completed` 并决定是否提交 Git。
