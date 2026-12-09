---
id: sae_forge_three_backbone_probe_003
title: 'Step 1: 三基座现成 SAE 横向体检（Qwen3-8B / Qwen3.5-9B / Gemma 4）'
status: completed
priority: high
tags:
- track1
- sae_forge
- mlx
- benchmark
session: null
---

# Step 1: 三基座现成 SAE 平等量化对比（Qwen3-8B / Qwen3.5-9B / Gemma 4）

## 任务目标与背景
在 `alchemy/sae_forge/` 构建统一 `BackboneAdapter` 与三基座现成 SAE（Qwen-Scope / decoderesearch/gemma-4-saes）评测框架，按**预注册量化协议**平等对比并选出冠军底座（无默认偏置），输出 Go/No-Go 决策依据。
- 前置：Step 0.5 可行性预检任务通过。
- 工期预估：3–5 天（Qwen3-8B 先行搭框架，再接 Qwen3.5-9B / Gemma 4）。

## 实施要点
1. **BackboneAdapter**：统一接口 `load(precision)` / `list_hookable_layers()`（Qwen3.5 仅暴露 full_attention 层）/ `register_block_hook(layer, fn)`（MLX 类级 `__call__` Monkey Patching）/ `tokenize_with_mask()`（Attention Sink 过滤：前 2 位控制符 + 范数 >5× 中位数离群点）。精度仅 8-bit / bf16。
2. **SAE 轻量加载器**：`.sae.pt` / `.safetensors` → `mlx.core.array`；TopK 型 SAE 离线统计经验门限转 JumpReLU。
3. **层扫描**：遍历各基座全部 full_attention 层（不预设 L19/L23 语义），绘制“风格特征产出量 vs 深度”曲线。
4. **三道滤网**（复用 Cartridge 规范 §1.2）：同话题差分对冲 → 跨样本一致性（≥25% 正样本激活）→ LLM 语义终审剔除实体/话题特征。配对数据用 Tier-A 语料。
5. **钳制四组对照**：原公式 softplus(c−f)（仅作反例基线）/ A 仅放大已激活 / B 门限邻域托底 / C 标点虚词位置掩码；统一 `‖Δx‖ ≤ γ‖x‖` 限幅。
6. **独立裁判**：训练文体计量作者归属分类器（留出作者真实文本）。

## 预注册评测协议（先定后跑）
| 维度 | 指标 |
|---|---|
| 中文重构 | FVU、SAE 拼接 ΔCE、死/过密特征比（中文名家文本） |
| 风格产出 | 三道滤网后风格特征数与语义纯度 |
| 钳制曲线 | α 扫描：话题泄漏率、4-gram 复读率、作者归属得分 |
| 通用损耗 | 钳制前后中文困惑度、指令遵循 |
冠军规则：风格产出 × 钳制曲线加权；通用损耗超阈值直接淘汰（权重与阈值在开跑前写入 `protocol.yaml` 并提交）。

## 交付验收清单
- [ ] `protocol.yaml`（指标、权重、阈值、评测集划分）在任何对比实验前提交
- [ ] BackboneAdapter 支持三基座，含单元测试（Hook 输出形状、Qwen3.5 拒绝挂线性层）
- [ ] 三基座 × 全 full_attention 层扫描结果表与深度曲线图
- [ ] 钳制四组对照的 α 扫描曲线（至少冠军候选层）
- [ ] `style_features_report.json`（入选特征及 Top-5 激活片段）
- [ ] 对比报告：冠军底座 + 锚点层 + 推荐钳制方案 + **Go/No-Go 结论**（现成 SAE 是否足够）

## 设计文档
- `docs/alchemy_v2_blueprint.md` §二；`docs/alchemy_v2_design_review.md` P0-1/P0-3/P1-2/P1-3
- `docs/cartridge_v2_optimization_spec.md` §1.2–1.3；`kb/alchemy_dual_track_architecture.md`（v2.1）

## Step 0.5 预检结论与准入范围（2026-11-22 写入）
- **总判定**：**放行开工 Step 1**（详细实测数据见 `docs/step0_5_feasibility_report.md` 及 Task #008）。
- **可 Hook 的 `full_attention` 层范围**：
  - `Qwen3-8B`：全部 36 层（`0..35`）均为 `full_attention`，`Qwen/SAE-Res-Qwen3-8B-Base-W64K-L0_50` 全覆盖（必须设 `apply_b_dec_to_input=False`）。L20 Instruct `bf16` 中文 FVU=`0.4107`（Cos `0.8730`），`8-bit` 内存量化 FVU=`0.4110`（峰值内存 `8.29 GB`）。
  - `Qwen3.5-9B`：仅 **8 个 `full_attention` 层**（`[3, 7, 11, 15, 19, 23, 27, 31]`）允许 Hook（其余 24 层为 `linear_attention` 严禁 Hook），`Qwen/SAE-Res-Qwen3.5-9B-Base-W64K-L0_50` 覆盖完整（`apply_b_dec_to_input=False`）。L19 Base FVU=`0.3795`、Instruct FVU=`0.4066`（迁移损耗仅 `+0.0271`）。存在 `mlx-community/Qwen3.5-9B-8bit`（Base）与 `mlx-community/Qwen3.5-9B-MLX-8bit`（Instruct）。
  - **Gemma 4（退出现成 SAE 层扫描对比）**：`decoderesearch/gemma-4-saes` 在 E2B `{6,17,28}` 均为 `sliding_attention`（0 层可用），在 E4B（42 层）仅 L35 命中 `full_attention` 且在 `google/gemma-4-E4B-it` L35 中文上严重失配（默认 `apply_b_dec=True` FVU=`109.77`、L0=`6849.2`；关偏置诊断 FVU=`3.15`、Cos=`0.9066`），无法形成深度曲线。Step 1 收敛为 **`Qwen3-8B` vs `Qwen3.5-9B` 平等对比**；仅保留 Gemma-4 `mlx_lm` 适配器兼容代码（及修复 `precheck_probe.py` L750 正则支持 `layer-<N>` 连字符路径）。

## Step 1 预注册协议与工程框架锁定（2026-11-22）
- **Git Commit**：`bb12cf3`（`main` 分支，10 文件已提交锁定：`protocol.yaml` / `protocol.py` / `backbone_adapter.py` / `sae_loader.py` / `layer_scanner.py` / `style_filter.py` / `clamp_ablation.py` / `stylometric_judge.py` / `__init__.py` / `tests/test_step1_pipeline.py`）。
- **合并后单测验证**：`/Users/kael/workbench/magician/alchemy/.venv/bin/pytest -v alchemy/sae_forge/tests/` -> `29 passed in 1.35s`（`16` 个 Step 0.5 回归 + `13` 个 Step 1 全流水线与防线单测，`0` failed / `0` skipped）；`alchemy.sae_forge` 顶层导出导入验证 `True True`。
- **下一步**：待用户确认后在 **Colab L4** 流式执行 `Qwen3-8B`（36 层）+ `Qwen3.5-9B`（8 个 `full_attention` 层）全层扫描、三道滤网与四组钳制 `α` 扫描，并回传结果及在 Mac MLX 8-bit 复验。

### Step 1 实验执行与定性审计验证（Dual-Track Verification）
- **代码基线与单测证据（沿用 `bb12cf3` 合并后实测）**：`alchemy/sae_forge/tests/` 共 `29 passed in 1.35s`（`test_precheck_probe.py` 16 + `test_step1_pipeline.py` 13），无跳过与放宽；锁定提交 `main@bb12cf3`。
- **云端实测与 GPU 停机溯源**：
  - `qwen3_8b`（Colab `NVIDIA L4`, `22.03 GiB`）：完成 36 层全扫描（`L0..L19` 通门，`L*=15`, `FVU=0.4023`, `Cos=0.8583`, `spliced ΔCE=0.3453`）、`L15` 三级挖掘（`verified=25`, `purity=0.6735`, `go_no_go_passed=True`）及四组 `α` 消融（`group_a/b/c` 在冷启动下 `dProb=0.0000`, `weighted_total=0.3728`）。结果见 `alchemy/data/step1_results/{depth_curve,style_features,clamp_ablation}_qwen3_8b.json` 与 `run.log`。
  - `qwen3_5_9b`（因 BF16 权重 `19.13 GiB` + 248k `lm_head` 超出 L4 `22.03 GiB`，改用 Colab `A100-SXM4-80GB` 复用 `qwen3_8b` 缓存跑通）：扫描 8 个 `full_attention` 层（`L3..L15` 通门，`L*=3`, `FVU=0.3603`, `Cos=0.9681`, `spliced ΔCE=0.1935`）、`L3` 挖掘（`verified=10 < 15`, `purity=0.7500`, `go_no_go_passed=False`）及四组消融（`group_b_threshold_band α=2.0` 取得 `dProb=+0.1394`, `pplR=1.0158`, `rep4=0.0740`, `inst=1.000`, `weighted_total=0.4708`）。结果见 `alchemy/data/step1_results/{depth_curve,style_features,clamp_ablation}_qwen3_5_9b.json`、`step1_comparison_summary.json` 与 `run_qwen3_5_a100.log`。
  - **Colab 清理确认**：`magician_step1_l4` 与 `magician_step1_a100` 均已终止（`Active assignments: 0`, `0.00/hr`, 剩余余额 `1605.27 CU`）。
- **核心交付与裁定**：已撰就对比审计报告 `~/.gemini/Projects/invoker/docs/step1_backbone_comparison_report.md`（同步知识库卡片 `step1_backbone_comparison_findings.md`）。预登记排名 **`qwen3_5_9b` (0.4708) > `qwen3_8b` (0.3728)**（`gemma4_e4b` 按 Step 0.5 退赛）；经人工 Top-5 片段与生成文本审计，脚本 `"GO_READY_MADE_SAE"` 系跨基座布尔假阳性，**实质工程裁定 `NO-GO`（否决跳过 Step 3，转入 Step 2 操纵与裁判重构 + Step 3 中文文学 SAE 自训）**。
