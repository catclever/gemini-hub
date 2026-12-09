---
id: book_to_bridges_assembler_pipeline_012
title: 原生书魂炼桥工坊（Book-to-Bridge Extractor & Sparse Ridge/ISTA Assembler）
status: completed
completed_at: 2026-11-30 14:46:58.875000+00:00
priority: high
tags:
- scheme-a
- v2.2
- bridge-assembler
- llm-extractor
- dual-backend
session: conversation://f9b84d0b-707f-4afb-8c8e-c591f0856a77
---

# 原生书魂炼桥工坊（Part 1 先行：第 5 槽核心概念定义覆写、冷启动锚点与盲测质检闭环）

## 任务目标与背景
根据 2026-11-30 架构拆分与第 5 槽定位对齐结论及 2026-12-01 概念跃迁补强：
1. **槽位正交分工**：`Style`（第 1 槽）负责修辞审美，`Cognition + Logic`（第 2、4 槽）负责普遍哲理与价值观，**第 5 槽 `bridges` 严格定位于「纯双因子 `A ⊗ B -> C` 按需唤醒的作品专属核心概念 / 器物 / 设定覆写」**（用原著定义 $C_{\text{book\_definition}}$ 覆写基座默认世俗百科义 $C_{\text{secular\_dictionary}}$）。
2. **Part 1 先行交付**：将上游 `invoker` (`magician@orrery/conjunction.py`) 的稀疏非负求解与死区标定迁移至 `Cartridge` 原生流水线（严禁反向 import `magician`/`arcana`/`orrery`），补齐 **`s_bridge` 高置信 `Top-K` 冷启动锚点点火**、**`L18` 四槽范数解挤** 与 **无剧透盲测探针**，在《小王子》全书五槽书魂卡带上跑通双端单测与真机盲测验收。

## 实施要点
1. **全血双因子规范与无剧透盲测提取（`pipeline/bridge_assembler.py`）**：
   - `BridgeRuleRecipe` 与 `bridges_recipe.json` 严格执行双因子 `A ⊗ B -> C`（`train_2x2`/`heldout_2x2` `00/10/01/11`），保留 `anchor_aliases: List[str]` 给 `#011`，新增 `direct_anchor_k=4`, `direct_gate_min=0.50`, `direct_floor_scale=0.80`（默认 `alpha_pos=6.2, alpha_neg=2.4, max_delta_ratio=0.24, sensitization_kappa=0.65`）。
   - Stage 1 提取 Prompt（`_BOOK_BRIDGE_USER_TEMPLATE`）强制执行 **无剧透盲测题干规范**（严禁在 `prompt_11` 与 `heldout_2x2["11"]` 夹带“固定钟点”“打扫烟囱”等剧透词）与 **`10` vs `01` 严格正交约束**，并限制与对齐可用 `--sae-map` 层号。
2. **双后端高置信冷启动点火与 `L18` 四槽范数解挤（`pipeline/backends/base.py`, `mlx_backend.py`, `torch_backend.py`）**：
   - **`SynapticBridgeItem` 向前/向后兼容字段**：新增 `direct_anchor_k: int = 0`（旧卡/旧单测保持 `0` 完全不变）、`direct_gate_min: float = 0.50`、`direct_floor_scale: float = 0.75`，持久化至 `_config.json` 与 `manifest.json`。
   - **高置信 `Top-K` 冷启动锚点点火**：保持 `max(s_bridge) <= 0.0` 时 $O(1)$ 零开销休眠短路与零全局 `softplus_floor`；当 `max(s_bridge) > 0.0` 且 `direct_anchor_k > 0` 时，仅在 `j < direct_anchor_k` 且 `s_bridge >= direct_gate_min` 处叠加 `direct_floor_scale * boost` 取 `maximum`，突破深度负预激活死区。
   - **四槽限幅解挤**：`CartridgeRuntimeConfig` 新增 `bridge_marginal_max_delta_ratio`（默认 `0.0` 向后兼容；制卡打包设为 `0.22`）与 `bridge_combined_max_delta_ratio`（`0.38`）；当某层同时激活常驻槽与第 5 槽时各自先受本槽上限，再受外层总和帽保护，桥休眠时与 `v2.1` 逐比特一致。
3. **三阶验证漏斗与盲测生成诊断（`pipeline/bridge_verifier.py`, `soul_assembler.py`）**：
   - `Tier 1`（因果前缀 2×2 分离度 + 中性普查）+ `Tier 2`（反事实 $\Delta\text{LogProb}(C)$ + 激活态 `ppl_ratio <= 1.25`）+ `Tier 3`（保留 `anchor_aliases`、屏蔽元剧透）+ 新增 `verify_bridge_blind_generation` 盲测自由生成诊断函数；`Slot5BridgePacker` 与 `soul_assembler` 写入解挤参数并保前四槽无污染。

## 知识库参考
- `kb/dormant_synaptic_bridge_slot_spec.md`
- `kb/scheme_a_v2_1_living_cartridge_spec.md`
- `kb/v2_dual_backend_architecture.md`
- `kb/graveyard/v2_deprecated_softplus_and_b_dec_fold.md`

## 验证结论
1. **质量验证（全量 5 模块宿主机 Metal GPU 回归 + 全书 blind-probe 提取与真机对照）**：
   - **5 模块宿主机 Metal GPU + PyTorch 联合回归**（合入 7 份核心代码与 `TestGroup8ConceptLeapHardening` 后单次执行）：
     `uv run --no-sync python -m unittest Tests.test_bridge_assembler_v2_2 Tests.test_dormant_bridges_v2_2 Tests.test_core_v2 Tests.test_v2_1_mother_furnace Tests.test_soul_cartridge_v2_1 -v` -> **`Ran 44 tests in 0.673s — OK`**（`0` failures，`0` errors；覆盖冷启动点火 Torch/MLX 对齐、`L18` 四槽解挤与休眠零误差、`verify_bridge_blind_generation` 及序列化往返）。
   - **Stage 1 全书无剧透盲测提取（`gemini-4-hydrogen` 扫描 [小王子.txt](file:///Users/kael/workbench/Cartridge/pipeline/input/小王子/小王子.txt) 全 7 块）**：
     自动抽出并保存 **4 张核心概念法则**至 [bridges_recipe.json](file:///Users/kael/workbench/Cartridge/cartridges/Qwen3-8B_小王子_v2_2_soul/bridges_recipe.json)（`baobab_planet_hazard` 猴面包树、`tiny_planet_volcano_stove` 火山、`taming_mutual_tie` 驯服、`ritual_temporal_distinction` 仪式）；正交提纯后 `01` 不再混入园艺幼苗误导词。
   - **Stage 2-3 真机 `Qwen/Qwen3-8B`（8-bit MLX）+ 官方 `Qwen/SAE-Res-Qwen3-8B-Base-W64K-L0_50`（`L12/L15/L18`, `apply_b_dec_to_input=False`）CLI 编译与三阶质检**（[bridge_assembly_report.json](file:///Users/kael/workbench/Cartridge/cartridges/Qwen3-8B_小王子_v2_2_soul/bridge_assembly_report.json)）：
     - ✅ **4/4 全员一次认证入槽（0 隔离）**，全部四桥在 `00/10/01` 及 30 句中性集上保持 **`0.0000` 零误触**，Tier 3 泄漏 `0`：
       - `baobab_planet_hazard`（`L12->L18`）：Tier 1 `gap_s = 0.8851`（`10=0.0, 01=0.0, neu=0.0`），Tier 2 `+2.5168`（`active_ppl_ratio = 0.9784`）；
       - `tiny_planet_volcano_stove`（`L12->L18`）：Tier 1 `gap_s = 0.8524`（`10=0.0, 01=0.0, neu=0.0`），Tier 2 `+2.5002`（`active_ppl_ratio = 1.0587`）；
       - `taming_mutual_tie`（`L15->L18`）：Tier 1 `gap_s = 0.9585`（`10=0.0, 01=0.0, neu=0.0`），Tier 2 `+9.9345`（最大 `+20.7664`, `active_ppl_ratio = 1.0679`）；
       - `ritual_temporal_distinction`（`L15->L18`）：Tier 1 `gap_s = 0.8027`（`10=0.0, 01=0.0, neu=0.0`），Tier 2 `+12.1314`（无钟点盲测首题 **`+22.4553`**, `active_ppl_ratio = 0.9722`）。
   - **Stage 4 五槽卡带 `WMT21` 门禁与无剧透盲测实机对照**（[verify_auto_little_prince_012_report.json](file:///Users/kael/.gemini/antigravity/brain/f9b84d0b-707f-4afb-8c8e-c591f0856a77/scratch/verify_auto_little_prince_012_report.json)）：
     - **`WMT21` 中性零扰动**：`denom_ppl = 58.2995 -> num_ppl = 58.2995`，**`ppl_ratio = 1.0000`**（322 tokens / 16 句），`any_bridge_triggered = False`，4 桥 `max_gate_s = 0.0`；
     - **全量 `10_secular_off` 世俗对照**：4/4 桥全程保持 `triggered = False, max_gate_s = 0.0`，生成正文与 `v2.1` **逐字 100% 一致**；
     - **概念盲测定性与边界实证**：
       - `猴面包树` 盲测实现了 **180° 因果定性翻转**：`v2.1` 答“浇水细心照料它” → `v2.2` 翻转为“将猴面包树苗连根拔起，防止它长大后占据我唯一的生存空间”；
       - `仪式`（无钟点盲测）与 `驯服` 洗除了世俗“交换信物/流程”并推强情感羁绊，但在完全零提示下不会凭空背出“下午四点/扫火山热早点”等具体童话跨界情节，实证了 `Qwen-Scope W64K` 连续方向偏转与精确情节键值记忆的物理边界。
2. **交付追溯（未提交待用户验收）**：
   - 修改源码：`pipeline/backends/base.py`、`pipeline/backends/mlx_backend.py`、`pipeline/backends/torch_backend.py`、`pipeline/bridge_assembler.py`、`pipeline/bridge_verifier.py`、`pipeline/soul_assembler.py`、`pipeline/libs/llm_client.py`、`pipeline/libs/sae_loader.py`、`pipeline/config.yaml`、`Tests/test_bridge_assembler_v2_2.py`；
   - 认证产出五槽卡带：`cartridges/Qwen3-8B_小王子_v2_2_soul/`（4 张认证 `.safetensors` 概念桥、`bridges_recipe.json`、`bridge_assembly_report.json`、`manifest.json`）；
   - `dev` 子代理（`6c244cf2`）保持挂起待用户验收，`merger` 已回收。
