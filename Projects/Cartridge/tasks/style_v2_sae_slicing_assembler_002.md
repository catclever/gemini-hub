---
id: style_v2_sae_slicing_assembler_002
title: Style v2 三级去偏解剖、子字典切片组装与 Manifest v2.0
status: completed
priority: high
tags:
- v2
- style
- sae
session: null
---

# Style v2 三级去偏解剖、子字典切片组装与 Manifest v2.0

## 任务目标与背景
1. 升级 pipeline/assembler.py 支持 --backend {auto,mlx,torch} 与 --style_mode {sae,repe}（并将 pipeline/assembler_pt.py 收敛为指向统一入口的 --backend torch 薄兼容包装）。
2. 将残差流隐状态提取从句末单 Token 升级为整句非特殊控制 Token 序列激活提取。
3. 接入 pipeline/libs/sae_loader.py 实现三道去偏滤网：
   - 滤网 ① 同话题正负差分对冲（delta_mean 与 delta_freq）；
   - 滤网 ② 跨样本一致性过滤（正样本激活率 >= 25%，小样本自适应保底）；
   - 滤网 ③ 调用 LLMClient 对候选特征高激活片段做语义终审（COGNITION_RHETORIC_SYNTAX vs CONCRETE_ENTITY_TOPIC，支持 --skip_llm_audit 离线确定性测试开关）。
4. 导出 style_sae_slice.safetensors（~500-700KB，含折叠偏置、列单位化解码器、经验门限 theta_slice 与 75% 分位目标水位 target_levels）、style_features_report.json 及 manifest.json (v2.0)，并将 Concept 默认模式设为 lexical_match_only。
5. 在 Tests/test_assembler_v2.py 编写单元测试（参考 kb/v2_dual_backend_architecture.md）。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量与功能验证**：执行 `uv run --no-sync python -m unittest Tests/test_assembler_v2.py Tests/test_player_v2.py -v`，`12/12 passed in 2.428s (exit code 0, 0 skipped)`，实测在 `MLXBackend` 与 `TorchBackend` 双端完整跑通整句非特殊 Token 激活提取、三道去偏滤网（同话题差分对冲 + `>=25%` 一致性 + LLM 语义终审硬剔除具象实体轴）、`< 1MB` `style_sae_slice.safetensors` 偏置折叠导出、`style_features_report.json` 审计清单及 `manifest.json (v2.0)` 组装。
- **交付与环境流向**：已合入 `pipeline/assembler.py`、`pipeline/assembler_pt.py`、`pipeline/libs/prompts.py` 与 `Tests/test_assembler_v2.py`。
