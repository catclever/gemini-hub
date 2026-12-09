---
id: drop_v1_cartridge_compat_016
title: 移除 Cartridge v1 卡带兼容、旧 *_pt 入口与 Logic CE 回退
status: completed
priority: medium
tags:
- refactor
- cleanup
- v2
session: 7aed5ef0-49eb-4d94-972f-af7494fcd997
---

# 移除 Cartridge v1 卡带兼容、旧 *_pt 入口与 Logic CE 回退

## 任务目标与背景
移除 Cartridge v1 卡带格式兼容、旧版 *_pt.py 包装入口及 MLXCartridgePlayer 别名、logic_miner/logic_trainer 的 v1 data 与 CE 回退分支，并删除本地未追踪的旧 v1 卡带目录。同时完整保留 v2.0/v2.1/v2.2 能力（manifest version '2.x'、style_sae_slice/keyword_patch/logic_prompt .safetensors、v2.1 动态阈值与 LegacyWaterLevelController 对照基线、v2.2 bridges 与 Alidade）。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量验证（实测证据）
- **全量单元测试**：执行 `uv run --no-sync python -m unittest discover -s Tests -v`（主控台 Metal GPU 可用环境，84 项用例耗时 8.274s）：
  - 本次重构涉及及全部 v2.0/v2.1/v2.2 核心套件（`test_core_v2.py`、`test_assembler_v2.py`、`test_player_v2.py`、`test_evaluate_v2.py`、`test_logic_kl_v2.py`、`test_v2_1_mother_furnace.py`、`test_false_free_will_v2.py`、`test_soul_cartridge_v2_1.py`、`test_dormant_bridges_v2_2.py`、`test_alidade_clutch_v2_2.py`）**72/72 全数通过（0 errors, 0 skipped）**，覆盖 v1 缺省版本/`1.0`/`repe_vector`/`global_vector`/`.pt` 拒绝及旧 CLI 参数拦截。
  - 另 2 项失败均位于本次未触碰的既有未提交 WIP 文件 `Tests/test_bridge_assembler_v2_2.py`（`chunk_chars: 3200 != 5500`、`sensitization_kappa: 0.55 != 0.65`，基线运行即已存在）。
- **本地 v2.x 实卡加载校验**：4 套磁盘实卡（`Qwen3-8B_小王子_v2_1_soul`、`Qwen3-8B_小王子_v2_2_soul`、`Qwen3-8B_小王子_x_沈复_v2_1_mix`、`Qwen3-8B_小王子_x_萧红_v2_1_mix`）经 `load_cartridge_bundle` 加载均正常通过（`version=2.0`, `style=sae_soft_clamp`）。
- **残留审计**：`rg -n "repe_vector|global_vector|global_concept1_vector|style_vector|MLXCartridgePlayer|play_pt|assembler_pt|evaluate_pt|ce_prefix_tuning|logic_store" pipeline/ play.py compare.py Tests/ README.md notebooks/` 仅余显式 `ValueError` 拒绝分支与对应负向单测断言；`git status --short` 确认零 `.bak` / `_task_*` 残留。

### 2. 交付追踪与清理清单
- **已删除旧入口文件**：`play_pt.py`、`pipeline/assembler_pt.py`、`pipeline/evaluate_pt.py`。
- **已删除本地旧 v1/遗留卡带目录**：`cartridges/Qwen3-8B_小王子_S15-20_C10-15_MLX`、`cartridges/Qwen3-8B_小王子_S30-35_C5-10_MLX`、`pipeline/cartridges/Qwen3-8B_Chat_Assistant_5k_SNone_CNone_MLX`、`pipeline/cartridges/qwen3-8g_Chat_Assistant_5k_SNone_CNone_MLX`、`pipeline/cartridges/logic_train_output`。
- **同步文档**：已更新 KB `v2_dual_backend_architecture.md`、`playbook.md` 与项目 `IRON_RULES.md`（未执行 git commit/push，待公主验收）。
