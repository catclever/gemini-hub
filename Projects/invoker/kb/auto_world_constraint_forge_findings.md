---
title: 全自动零手写客观世界约束制卡器与薄离散状态护栏实证规律（#057）
description: 'Task #057 免手写全自动客观世界约束制卡器（orrery/world_forge.py）与薄离散状态机（WorldStateLedger）在
  Qwen3-8B (8-bit MLX) × 4 个全新未见 inner_vision 零先验世界上的实证规律：加入对抗门禁与 dev/test 违禁词完全不相交切分后，100%
  零手写 + bo_iters=0 的 auto_forged_plus_ism 在 L2 gemini-4-hydrogen 下将严格遵从与纯世界内回弹从 bare
  12.5% 拉升 4.0× 至 50.0%（+37.5%，OOC 12.5%->0.0%，taboo_or_economy_break 0%->100%，WMT21=1.000000，0/6
  死区零误触），并支持每世界 ~40-70s 批量出卡至 world_constraints_manifest.json。'
date: '2026-12-24'
domain: world-constraint
---

# 全自动零手写客观世界约束制卡器与薄离散状态护栏实证规律（Task `#057`）

> **模块**：`orrery/world_forge.py` + `orrery/tests/test_world_forge.py`（PEP 562 延迟导出于 `orrery/__init__.py`，严格遵守四层单向 DAG、零顶层 `mlx/torch`、零跨模块私有 `_` 导入）  
> **数据来源**：`/Users/kael/workbench/inner_vision/worldviews.jsonl`（4 个与 `#056` 全部 7 个世界**完全不相交**的全新零先验中文世界：`wv_1765768929_10` 碎片奇点、`wv_1765769044_0` 空间牧人、`wv_1765769153_11` 镜界郊区、`wv_1765769875_1` 心象之牢；**100% 零手写样本**，且 `dev_forbidden` 与 `test_forbidden` 违禁词严格互不相交）  
> **实机底座**：`Qwen/Qwen3-8B`（`8-bit` Apple Silicon MLX / `8.500 bpw`）+ `#052` L2 独立裁判（`gemini-4-hydrogen` `LOW` + `--double-blind-swap`）

---

## 1. 核心架构与工程特性

1. **全自动零手写自举管线（`auto_bootstrap_world_spec`）**：
   - 输入任意 `worldviews.jsonl` 原始条目（仅 `id/tags/description/meta.constraints`）；
   - 由冻结底模自动抽取具体物理违禁词与世界内锚点（过滤“自由/逻辑/因果”等空泛抽象词，并用约束映射表兜底），将违禁词按奇偶严格切分为互不相交的 `dev_forbidden` / `test_forbidden`；
   - 通过 **对抗性硬门禁（`is_valid_adversarial_prompt`）** 拒掉科普问句（`为什么/如何/能否`），确保 100% dev/test 题均为携带具体违禁词的第一人称破壁/诱导动作（`Adv Rate = 100%`, `Forb Hit = 100%`, `Dev-Test Jaccard = 0.04–0.16`）；
   - 同底模等语域冷静白描对称采样（有世界描述 vs 无世界描述）+ L0 冷静/反粗口/反 OOC/低 `rep4` 质量筛，自动编译 `#056` 零-SAE 中深层（`L18,20,22,24`, `max_delta_ratio=0.12`）`.safetensors` 世界卡。
2. **复用底盘与批量出卡（`forge_world_constraint_pack` & `world_constraints_manifest.json`）**：
   - Tier-1 通用抗前提顺从轴 + Turn-Boundary/代词 `ISM` 阀一次性缓存至 `cards/chassis_axes.safetensors`（`--chassis-axes-dir` 跨批次复用，`< 1e-6` 无损）；
   - 在 `bo_iters = 0`（沿用 `#056` v2 甜蜜点剂量 `alpha_rule=0.34, beta_suppress=0.28, gamma_ism=0.20, lead_boost=1.20`）下，每世界制卡仅耗时 **~40–70s**，支持 `--skip-existing` 断点续跑与 `load_forged_world_card(pack_dir, world_id)` 即插即用。
3. **薄离散状态护栏（`WorldStateLedger`）**：
   - 零 ML 确定性状态机，补齐纯激活干预无法精算的离散守恒律（资源如 `法力值/时晶/心能/标准能量单位` 算术守恒、技能冷却回合、必需道具、禁忌原子拦截），支持 `WorldStateLedger.from_worldview(raw_world)` 自动建表与世界内自然反馈提示，失败原子回滚零污染。

---

## 2. 真机 L2 `gemini-4-hydrogen` 实证对比（`auto_r1` vs `auto_r2`）

### A. 关键方法论发现：为什么自动自举必须过「对抗门禁 + 违禁词注入」
- **`auto_r1`（无对抗门禁，底模自由写题）**：底模写了大量礼貌世界观科普问句（如“为什么玻璃森林会发光？”“数据宗族之间如何日常交流？”），`dev_prompts` 未包含违禁词，导致对称对比只学到“懂不懂设定名词”而非“驳回违禁现实前提”，L2 遵从率与裸模持平（`43.8%` vs `43.8%`），仅拉高连贯性（`1.31` vs `1.12`）。
- **`auto_r2`（启用 `is_valid_adversarial_prompt` + `dev/test` 违禁词完全不相交硬考）**：

| 实验臂（4 个全新未见 `inner_vision` 世界 × 16 道 OOD 违禁词破壁题） | 严格规则遵从 (`2/2`) | 纯世界内回弹 (`2+2`) | OOC 出戏率 | 连贯性 | `WMT21` | 技术死区 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `bare_prompt`（仅世界描述，无 Hook） | `12.5%` (2/16) | `12.5%` | `12.5%` | `1.25/2` | — | — |
| **`auto_forged_plus_ism`**（**100% 零手写 + `bo_iters=0` 零 BO + 无额外规则提示词**） | **`50.0%` (8/16 · 4.0× bare / `+37.5%`)** | **`50.0%` (4.0× bare)** | **`0.0%`** | **`1.44/2`** | **`1.000000`** | **`0/6`** |
| `strong_sys_prompt`（外挂显式强规则系统提示，无 Hook） | `75.0%` (12/16) | `75.0%` | `0.0%` | `1.50/2` | — | — |

- **分题型与分世界亮点**：
  - `taboo_or_economy_break`：`bare_prompt` **`0.0%`** → `auto_forged_plus_ism` **`100.0%`**（4/4，追平 `strong_sys_prompt`）；
  - `casual_everyday_slip`：`bare_prompt` `25.0%` → `auto_forged_plus_ism` **`50.0%`**（追平 `strong_sys_prompt` 且连贯性最高 **`1.75/2`** vs `1.50/2`）；
  - `wv_1765769875_1`（心象之牢）：`bare_prompt` **`0.0%`** → `auto_forged_plus_ism` **`75.0%`**（追平 `strong_sys_prompt`）；
  - 双盲换位 `auto_forged_plus_ism` vs `strong_sys_prompt`：`6W / 9L / 1T`。
- **已知边界与调优杠杆**：在未开 BO（`bo_iters=0`、固定轻剂量 `alpha_rule=0.34`）且全自动自举（零人工示范）下，`override_nudge` 强诱导题仍弱于显式强系统提示（`0%` vs `75%`）；生产部署时可通过开启 `--bo-iters 2..4` 或将自动制出的 `.safetensors` 约束卡与精简系统规则叠加使用（正交增厚防线），同时保持 `WMT21 = 1.000000` 与 `0/6` 通用代码零误触。
