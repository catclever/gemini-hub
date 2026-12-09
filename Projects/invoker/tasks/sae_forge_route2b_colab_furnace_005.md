---
id: sae_forge_route2b_colab_furnace_005
title: 'Step 3: 路线 2B 定制分区套娃 SAE 与稀疏元丹炉 Colab 全量训练与产卡'
status: completed
priority: medium
tags:
- track1
- sae_forge
- colab
- meta_furnace
session: null
---

# Step 3: 路线 2B 产卡（Lite 或 全量 PP-MSAE）× 稀疏元丹炉

## 任务目标与背景
基于 Step 1 冠军底座与 Go/No-Go 结论，产出兼容 Cartridge v2 的 `.safetensors` 切片并完成独立盲评。
- **Go 分支（Step 3-Lite）**：现成 SAE 切片 + 稀疏元丹炉。
- **No-Go 分支（全量）**：Colab 自训 PP-MSAE + 稀疏元丹炉。
- 前置：Step 1 对比报告；Tier-A 语料就绪。rel_jepa **非前置**。

## 实施要点
1. **数据主路径**：作者/译者 ID + BGE-M3 语义反聚类（同话题异作者均值基底 vs 同作者跨话题残差）+ Tier-A 多译本对齐句对锁 B_content。rel_jepa 成熟后可热替换挖掘器。
2. **PP-MSAE 消融阶梯**（仅 No-Go 分支）：标准 BatchTopK → +分区（16K B_content / 16K B_Δ）→ +套娃（2048 粗头 k=8 / 16384 细集 k=24，AuxK）→ +Qwen-Scope 热启动；每级同指标对比；末尾固化 JumpReLU 门限。
3. **激活流式生成**：前向仅算到目标层 + shuffle buffer，不落盘全量缓存；Colab bf16；算力按小时预算（A100 约 4h/1 亿 token 粗估）。
4. **稀疏元丹炉**：冻结 SAE 的 B_Δ 稀疏表上训练置换不变 Set Encoder（遮 7 留 3 + 跨话题硬样本 InfoNCE），输出目标水位 ĉ_u；按作者划分留出 15% 评测。
5. **钳制**：采用 Step 1 胜出的修正方案（A/B/C），禁止全局 softplus 托底。
6. **导出**：`thought_*_sae_slice.safetensors` / `style_*_sae_slice.safetensors` + manifest v2（`base_model` 取 Step 1 冠军）。

## 交付验收清单
- [ ] （No-Go 分支）消融阶梯各级 FVU / ΔCE / 死特征比 / 风格特征产出对比表
- [ ] 元丹炉在留出作者上优于“训练作者均值”基线
- [ ] 独立评测（作者归属分类器 + 人工盲评 + LLM 盲评）：Base vs v1 RepE vs v2 切片，含话题泄漏率与 4-gram 复读率
- [ ] Cartridge v2 兼容切片 + manifest，Mac MLX 加载实测通过
- [ ] Tier-B 内容未进入 Git / 日志 / 发布数据卡（提交前扫描）

## 设计文档
- `docs/alchemy_v2_blueprint.md` §三轨道一；`docs/alchemy_v2_design_review.md` P1-3/P1-5/P1-6/P1-7
- `docs/cartridge_v2_optimization_spec.md`；`kb/alchemy_dual_track_architecture.md`（v2.1）

## 执行会话与锁定配置
- **Session**: `conversation://f0cb5440-c89b-443e-a922-480d7509bf7f`
- **锁定主力底座**: `Qwen/Qwen3-8B`（Colab `bf16` / Mac MLX `8-bit`，严禁 `4-bit`；Step 1 `#003` 实测 `NO-GO`，走全量 Route 2B `PP-MSAE` 消融阶梯）
- **锁定双层锚点**: `Layer 18`（思想 `thought`）+ `Layer 24`（修辞 `style`），单次前向早退顺路流式采样
- **锁定首批样板名家**: 留出未见作者 **`萧红`**、**`沈复`**、**`刘鹗`**（导出 Cartridge v2 双层切片并在 Mac MLX 盲评）
- **阶段规划**: Stage 1 本地工程与单测 → Stage 2 Colab 双层 `PP-MSAE` 消融训练 → Stage 3 Colab 稀疏元丹炉训练 → Stage 4 名家双层产卡与 Mac MLX 独立三方盲评

## 验证结论

### 1. 质量验证（Quality Verification）
- **本地单元测试与 CLI 冒烟（`main@135b842`）**：
  - `cd /Users/kael/workbench/magician/alchemy && .venv/bin/pytest -q` → **`100 passed in 8.72s`**（`0` 失败、`0` 跳过）。
  - `-W error::RuntimeWarning -m alchemy.sae_forge.colab_step3_runner --dry-run-smoke` → `exit 0`（`2.25s`，`hygiene_passed: true`）；`-W error::RuntimeWarning -m alchemy.sae_forge.mlx_card_eval --help` → `exit 0`。
- **Colab `L4 (22.03 GiB)` `BF16` 全量流水线实测（`d_sae=8192`, `4,005,032` Tokens, `L18+L24`, `11,761.55s`）**：
  - **Stage 2 (`PP-MSAE` 4 级消融)**：`level_4_qwen_scope_warmstart` 在两层双双胜出——`L18` (`FVU=0.4425`, `Cos=0.8594`, `ΔCE=0.2874`, `yield=89 @ 90.82%` 纯度)；`L24` (`FVU=0.3517`, `Cos=0.8916`, **`ΔCE=0.4644` 较 Step 1 `1.4040` 下降 66.9% 并通过 `≤0.60` 门禁**, `dead=0.2256`, `yield=98 @ 89.91%` 纯度)。
  - **Stage 3 (`SparseMetaFurnace` 双层)**：`14` 位未见验证作者 Top-1 / Top-5 检索均由 `7.14% / 35.71%` 升至 **`21.43% / 50.00%`**，`L18` 余弦 `0.3858` 击败两项基线；唯 MSE 与 `L24` 余弦尚待幅度校准与正则调优。
  - **Stage 4 跨端验证（Colab `BF16` & Mac MLX `8-bit` `8.500 bpw`）**：`萧红`/`沈复`/`刘鹗` 三卡全部无报错挂载（`~2.04 MiB/卡`），零 `softplus_floor`，`hygiene_scan.json` 通过（`23` 文件、`0` 违规），`WMT21` PPL 比值 `0.9984–1.0026`（远优于 `≤1.25` 门限）；默认 `α=1.5` `group_b_threshold_band` 操控强度较保守（`萧红` MLX `target_prob` `0.1373→0.1467`），完整诊断见实证报告与 KB 卡。

### 2. 交付追踪（Delivery Trace）
- **Git 提交**：`main@c0eb197`（Stage 1.1）→ **`main@135b842`**（Stage 1.2 Colab 护栏与 `mlx_card_eval.py`）；未将大模型/语料提交至 Git。
- **成果落盘（gitignored）**：`/Users/kael/workbench/magician/alchemy/data/step3_results/`（`winner_pp_msae_L{18,24}.safetensors`、两层 `meta_furnace_L{18,24}.safetensors`、`cards/{萧红,沈复,刘鹗}/`、`ablation_ladder_report.json`、`meta_furnace_report.json`、`eval_3way_report.json`、`mlx_card_eval_report.json`、`blind_eval_sheet.md`、`hygiene_scan.json`）。
- **Colab 算力台账**：耗用 **`8.23 CU`**（含首次超时合计 `9.00 CU`，余 **`1557.52 CU`**），`step3_route2b` 已执行 `colab stop` 且核实 `Active assignments: 0`。
- **关联文档**：[step3_route2b_furnace_report.md](file:///Users/kael/.gemini/antigravity/brain/f0cb5440-c89b-443e-a922-480d7509bf7f/step3_route2b_furnace_report.md) / KB `step3_route2b_furnace_findings.md`。

### Option A 追加本地校准与文学生成实证（`main@04def96`）
- **本地代码与单测**：新增 Token 级 `JumpReLU` 稀疏池化、`p75` 活跃水位校准 + `[0.75, 1.35]` 相对调制与 `mlx_card_eval --recalibrate-from-sae-dir`（`cd /Users/kael/workbench/magician/alchemy && .venv/bin/pytest -q` → **`102 passed in 8.86s`**；`-W error::RuntimeWarning --dry-run-smoke` → `exit 0`）。
- **Mac MLX `8-bit`（`Qwen/Qwen3-8B`, `8.500 bpw`）本地重制卡与扫描**：
  - 水位均值升至 `萧红 5.05/13.26`、`沈复 4.75/19.17`、`刘鹗 4.61/18.37`（`hygiene_passed: true`）；
  - 6 题散文随笔展示：`萧红` (`group_b, α=5.0`) 命中率 **`66.7%→100.0%`**（`prob 0.4734→0.5264`, `WMT21 ppl_ratio=1.0079`）；`刘鹗` (`group_b, α=3.5`) 命中率 **`16.7%→50.0%`**（`prob 0.2446→0.4057`, `ppl_ratio=1.0007`）；`沈复` (`group_b, α=5.0`) `prob 0.0684→0.0977`（`ppl_ratio=1.0030`）。
  - 展示对比报告：[cartridge_v2_literary_showcase.md](file:///Users/kael/.gemini/antigravity/brain/f0cb5440-c89b-443e-a922-480d7509bf7f/cartridge_v2_literary_showcase.md)。
