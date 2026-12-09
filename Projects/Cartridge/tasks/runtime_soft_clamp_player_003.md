---
id: runtime_soft_clamp_player_003
title: 双后端播放器保残差 Soft Clamping 与对比工具修复
status: completed
priority: high
tags:
- v2
- player
- runtime
session: null
---

# 双后端播放器保残差 Soft Clamping 与对比工具修复

## 任务目标与背景
1. 升级 play.py 与 compare.py（并将 play_pt.py 收敛为 --backend torch 薄兼容包装），支持 --backend {auto,mlx,torch} 双端无缝加载 v1 与 v2 卡带。
2. 实现推理期 100% 保留完整 SAE 重构误差 e 的 Softplus 下界软托底钳制（x' = x + delta_f @ W_dec_slice.T），附带：
   - 模板特殊控制 Token 掩码（跳过 <bos>, <|im_start|>, <|im_end|> 等控制位）；
   - 单步修正模长安全上限夹断 ||delta_x||_2 <= max_delta_ratio * ||x||_2（默认 0.25）；
   - /style 动态调节软钳制系数 alpha，/concept 支持 lexical_match_only 词面命中局部注入。
3. 修复 compare.py 中旧版 CartridgePlayer / find_model_from_cache 导入断裂，恢复 Base vs Cartridge 同台对比接口。
4. 在 Tests/test_player_v2.py 编写单元测试验证软托底钳制数学性质（达标不推、不足轻推、模长限幅、控制符跳过及 v1/v2 兼容）。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量与功能验证**：执行 `uv run --no-sync python -m unittest Tests/test_assembler_v2.py Tests/test_player_v2.py -v`，`12/12 passed in 2.428s (exit code 0)`，实测通过 `CartridgePlayer` 双后端挂载 `v1` 与 `v2.0` 卡带、动态 `/style` 保残差 Soft Clamping 系数切换、多轮对话 `lexical_match_only` 词面隔离、`Qwen3/Qwen3.5` 指令模板自动识别，并修复 `compare.py` 支持 `Base vs v1 vs v2` 三路同台对比。
- **交付与环境流向**：已合入 `play.py`、`play_pt.py`、`compare.py` 与 `Tests/test_player_v2.py`。
