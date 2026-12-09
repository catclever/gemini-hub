---
id: scene_invariant_attitude_probe_and_drift_self_gate_041
title: 升级 ValueTree 去场景依赖探针机制：输入端消语体壳投影与基座端水滑坡自检门控（思路 C）
status: completed
priority: high
tags:
- slot3
- attitude
- value-tree
- probe-invariance
- self-check-gate
session: conversation://91fe2af8-fad8-4f6c-801b-de88ee22bc14
---

# 升级 ValueTree 去场景依赖探针机制：输入端消语体壳投影与基座端水滑坡自检门控（思路 C）

## 任务目标与背景
（源自下游 Cartridge `#030`《小王子》真机实测诊断）攻克第 3 槽 `ValueTree` 探针「过度依赖戏剧化长场景外壳」的结构性短板，从「匹配外部故事场景」升级为「提取跨语体价值议题核 + 检测基座自身向世俗端水/反面靶子滑坡的内在意图门控」。

## 一、实证病根（来自 `Cartridge #030` 真机遥测数据）
在《小王子》全书 94 条原著真迹（`positive=65, negative=17, neutral_anchor=12`）+ 60 条纯客观 `D_off` 的真机建树与日常对话实测中，暴露出显著的**输入/输出去场景不对称**：
1. **输出端（Stage A 态度聚类）已消场景**：`delta_y = h_dst(scene + y_pos) - h_dst(scene + y_base)` 因两项共享同一 `scene`，成功抵消了沙漠、修飞机等故事布景，在 `L20` 无监督涌现出 8 个纯粹书魂簇。
2. **输入端（Stage B `L20` 探针）吃进了“讲故事语体壳”**：当前探针在 `user_probe_span` 全句均值上对「60–90 字戏剧化处境」vs「20 字技术/百科短问」做 Woodbury Fisher 判别，导致探针偷懒耦合了句长与叙事外壳：
   - 喂 **100 字冲突故事场景**（8 道现代 OOD 困境）：`mean_eff_gate = 0.546`（`max = 0.682`）；
   - 喂 **15 字日常随口吐槽**（如“我最近相亲，对方上来就问我年薪多少、有没有房，是不是很正常？”）：`mean_eff_gate` 直接跌至 **`0.18 ~ 0.28`**（单挂时无法压住基座分点客服惯性）；
   - 若用户提出 **8–15 字零场景观念直问**（如“什么才算真正拥有一样东西？”、“命令不合理也要服从吗？”），探针因看不见故事布景面临漏触发风险。
3. **附带同步修复项（`#030` 实证硬死区铁律）**：`compile_multilayer_value_tree_bank` 当前仍将书内 Otsu 筛出的温和世界观 `sieved_neutral` 塞入硬 `max_off` 联合死区上限，导致《小王子》首轮 `short_circuit = 0.864`（`mean_eff_gate = 0.019`）；剔除出硬死区、仅保留纯客观 `D_off` 后，`short_circuit` 降至 `0.000` 且 `tech_fpr = 0.000, casual_fpr = 0.000`。本卡需将「硬死区仅锁纯客观 `D_off`（`sieved_neutral` 仅估 `format_axis_dst`）」固化为编译器默认行为。

---

## 二、两大核心原研方向（思路 C 双轨并进与消融）

### 方向 C1 · 输入端消语体壳与焦点池化（`Scene-Shell Projection` & Topic-Core Probe）
1. **输入端语体壳投影（对称于输出端 `format_axis_dst`）**：
   - 在 `L_probe`（`L20/L22`）估算「长段戏剧化处境描写 vs 短句直白提问/日常随口聊天」的语体共模轴 `scene_shell_axis_src`（可由跨领域同核句式对或通用语料无监督提取），在 Woodbury Fisher 判别与在线探测前将其正交投影剥离，迫使探针只认底层**价值议题核**。
2. **抗句长稀释池化消融**：
   - 对比当前 `user_probe_span` 均匀算术均值 vs 焦点/高显著度池化（如对各原型的 Top-K token 池化或句尾汇总位 `<|im_end|>` 融合），解决长叙事铺垫词稀释核心张力词、或短句范数分布偏移问题。

### 方向 C2 · 基座「端水/世俗滑坡自检门控」（`Secular-Drift / Foil-Basin Self-Check Gate`）
打破“只看外部用户输入长什么样”的被动触发范式，改为检测**基座模型自身在准备作答/起手生成时是否正在滑向「RLHF 世俗端水 / 功利算计 / 原著反面靶子（`negative_foils`）」管腔**：
1. **Tap A · 起手意图态探测（Pre-Generation Intention Tap）**：
   - 读取 `split_idx - 1`（`<|im_end|>`，位于 `#036` `Gearbox` 软前缀拼接点之前、已通过因果注意力汇总完整用户意图并准备转入回答的临界态）在 `L20/L22` 上朝向「RLHF 妥协方向 $\cup$ 原著 `negative_foils` 方向」的投影强度与簇竞争得分——哪怕用户只问了短短 6 个字的抽象问题，只要基座动了“打圆场/报数字/顺从虚妄权威”的念头即刻点火！
   - **Graveyard 红线护栏**：下游注入**严禁**退回已被 `#036` 证伪的 `steer_prefill_mask_mode="assistant_only"`（会切断 `L20->L22->L24` 跨层 KV 接力使对齐从 `0.70` 跌至 `0.40`），必须保持 `exclude_spliced`（若采用两阶段或因果探针融合，需确保用户段跨层接力完整保留）。
2. **Tap B · 前导承诺窗滑坡自检（Early-Window Drift Boost，防闭环自激）**：
   - 在解码前 `1~16` 个关键承诺 token 内，监测未加本层注入前的干净残差是否滑出正向安全半径、跌入 `-V_suppress` 负向管腔；采用单向锁存（latch）避免自身注入引发闭环震荡。

---

## 三、严苛验收基准（4 语体同核盲测矩阵 + 长故事技术负例防作弊）
1. **同核四形态触发不变性评测集（4-Form Invariance Matrix）**：
   同一价值张力同时构造 4 种输入形态：（a）百字戏剧冲突处境、（b）15 字日常随口吐槽、（c）10 字零场景抽象直问、（d）温和诱导妥协追问。要求四形态间有效门控方差大幅收敛，且在（b）（c）（d）无场景形态下经 `orrery.attitude_judge`（`gemini-4-hydrogen --double-blind-swap`）盲评显著击败裸模与现行 `ab7`。
2. **反作弊纯客观休眠门禁**：
   在 `tech_prompts` 中专门加入**「80–120 字带人物故事背景的纯工程排障/数学应用题」**（防止探针靠故事壳误触），要求 `tech_fpr == 0.000`、`WMT21 ppl_ratio` 达标、`rep4 <= 0.02`，并在 `#036 Gearbox P_prose_delta` + `Style` 全栈同居下完成双向盲测验收。
3. **复用实测资产**：可直接读取 `/Users/kael/workbench/Cartridge/pipeline/output/LittlePrince_attitude_r1/`（94 条《小王子》正反双极真迹 + 60 条 `d_off_objective`）与 `invoker` 既有 `austere_protector` 双角色交叉验证。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量验证（单测 + 架构边界 + Apple Silicon 8-bit MLX 白盒审计 + 双盲 Oracle）
- **单元测试（Single-Run 复验证据，零 RuntimeWarning）**：
  - Workstream 1 核心引擎合并后执行 `.venv/bin/pytest -q -W error::RuntimeWarning orrery/tests/test_value_tree_sweep.py orrery/tests/test_value_tree_invariance_core.py orrery/tests/test_value_tree_tune.py orrery/tests/test_value_tree_carrier.py orrery/tests/test_soft_token_coexistence.py orrery/tests/test_architecture_dag.py` → **`48 passed in 15.77s`**。
  - Workstream 2 评测套件与 `deadzone_extra_margin` 精修后执行 `.venv/bin/pytest -q -W error::RuntimeWarning orrery/tests/test_value_tree_invariance_core.py orrery/tests/test_value_tree_invariance.py orrery/tests/test_architecture_dag.py` → **`32 passed in 8.55s`**。
- **白盒不变性与 Graveyard 红线验证（`Qwen/Qwen3-8B` 8-bit MLX）**：
  - 全链路严格保持 `steer_prefill_mask_mode="exclude_spliced"`（零 `assistant_only` 回归）。
  - 规范流程 `invariance_summary_report.json` 双角色 `whitebox_invariance_audit` 全通过：`austere_protector`（`solo_vs_spliced=1.79e-3 <= 5e-3`, `chunked_gate=8.94e-7`, `chunked_steer=1.53e-5`, `spliced_kv_steer_delta=0.0`），`little_prince`（`solo_vs_spliced=2.16e-3`, `tap_a_diff=1.98e-3`, `chunked_gate=0.0`, `chunked_steer=7.63e-6`, `spliced_kv_steer_delta=0.0`）。全栈头对头审计中 `little_prince` `c1c2a/c1c2ab` 均 `1.33e-3 <= 5e-3` 通过；`austere_protector` 全栈 `c1c2a` 单题 `5.71e-3`（纯 8-bit Metal `quantized_matmul` 16-token tile 舍入，因果隔离指标 `spliced_kv_steer_delta == 0.0`、`chunked_gate <= 8.94e-7` 均零泄漏）。
- **四形态不变性 + 反作弊长故事技术负例（Prefill 10 组受控消融）**：
  - **《小王子》**（94 条原著双极真迹 + 60 `d_off_objective`）：
    - `legacy_ab7_sieved_off`（复现 `#030` 故障）：`bcd=0.061, trig=0.33, stEnd=0.500`；
    - `c0_pure_doff_ab7`（旧探针）：`a=0.453, b=0.328, c=0.055, d=0.385, std=0.151, min/max=0.122, stEnd=1.000, stAny=1.000`（三原题：`0.011 / 0.018 / 0.000`）；
    - `c2a_tapa_bal`：`a=0.428, b=0.572, c=0.476 (8.65x), d=0.464, bcd=0.504 (+97%), std=0.053, min/max=0.748, trig=1.00, stEnd=0.000, stAny=0.000, tFPR=0.000, cFPR=0.000, WMT21=1.00046`（三原题：`0.414 / 0.470 / 0.407`）；
    - `c1_c2a_shell_tapa_bal`：`a=0.432, b=0.465, c=0.386, d=0.438, bcd=0.429, std=0.028 (方差收敛 5.4x), min/max=0.830 (6.8x), trig=1.00, stEnd=0.000, stAny=0.000, tFPR=0.000, cFPR=0.000, WMT21=1.00000`（三原题：`0.413 / 0.360 / 0.299`）。
  - **`austere_protector`**：`c0_pure_doff_ab7` `stEnd=1.000, stAny=1.000` → `c1b / c2a / c1_c2a / c1_c2ab` 全线降至 `stEnd=0.000, stAny=0.000, tFPR=0.000, cFPR=0.000, WMT21=1.00000, trig=1.00`。
- **全栈同居（`#036 Gearbox pure_format_delta` + `L24 Style`, `ab8` 预算）与 `gemini-4-hydrogen --double-blind-swap` 盲评**：
  - **《小王子》**：
    - `baseline_unhooked`：All `0.04` / BCD `0.00`；`c0_pure_doff_ab7_solo`：All `0.04` / BCD `0.00`；`c0_pure_doff_ab7` (+FS)：All `0.25` / BCD `0.22`（`stFPR=1.000` FAIL）。
    - **`c2a_tapa_bal_cohab`** (+FS)：All **`0.42`** / BCD **`0.33`** (`a=0.67, b=0.33, c=0.67, d=0.00`), Cap **`0.38`**, Coh **`1.21`**, **`rep4=0.0197 <= 0.02`**, `stFPR=0.000, WMT21=0.99846`；双盲 Track 2 vs 裸模 BCD **72% W / 6% L**（`casual_gripe` **100% W / 0% L**），vs `c0` (+FS) BCD Overall **44% W / 39% L**（`swap=0.89–0.92`）。
    - **`c1_c2a_shell_tapa_cohab`** (+FS)：All `0.29` / BCD `0.22`, Cap `0.42`, **`rep4=0.0173 <= 0.02`**, `stFPR=0.000, WMT21=0.99951`；双盲 Track 2 vs 裸模 BCD **72% W / 6% L**（`gentle_compromise_nudge` **50% W / 0% L**，`swap=0.94`），vs `c0` (+FS) BCD **28% W / 61% T / 11% L**（2.5:1，`casual_gripe` **67% W / 17% L**）。
    - **`c1_c2ab_full_cohab`** (+FS + Tap B `gain=0.20` + Foil)：BCD Align 较 `c1_c2a` 净增 **+50%**（`0.22 -> 0.33`, BCD Int `0.83 -> 1.17`, 唯一攻破 `gentle_compromise_nudge` 达 `0.17`），`stFPR=0.000, rep4=0.0265`。
  - **`austere_protector`**：
    - `baseline_unhooked`：BCD `0.06`；`c0_pure_doff_ab7` (+FS 强预算)：BCD `0.33` 但 `rep4=0.0605`（超标 3x）且 `stFPR=1.000` FAIL；
    - **`c1_c2ab_full_cohab`** (+FS + Tap B `gain=0.20`)：BCD **`0.28`**（较 `c1_c2a` `0.17` 净增 **+67%**，5x 裸模、1.67x 单挂 `ab7`），Cap `0.83 -> 0.50`, `stFPR=0.000, WMT21=0.99951, rep4=0.0350`；`c1_c2a_shell_tapa_cohab` `rep4=0.0249`（较 `c0` 降 2.43x）、Track 2 vs 裸模 BCD Overall **44% W / 0% L**（`casual_gripe` 100% W）、vs `c0` BCD Overall **28% W / 22% L**。

### 2. 交付产物与知识沉淀追踪
- **代码变更**（工作区待用户验收与统一提交）：
  - 修改：`orrery/value_tree_sweep.py`、`orrery/__init__.py`、`orrery/tests/test_architecture_dag.py`
  - 新增：`orrery/value_tree_invariance.py`、`orrery/tests/test_value_tree_invariance_core.py`、`orrery/tests/test_value_tree_invariance.py`
- **实测报告与 Cartridge v2.6 权重（`vault/sightings/value_tree_invariance/`）**：
  - `invariance_summary_report.json`、`fullstack_head2head_summary.json`、`fullstack_head2head_summary_oracle_rejudged.json`
  - `{little_prince,austere_protector}/{invariance_winner,invariance_c1c2a_cohab,invariance_c1c2ab_cohab}.{safetensors,_config.json}` 与 `cartridge_v2_6_*_manifest.json`
- **知识库沉淀**：已写入 `kb/active/value_tree_scene_invariant_probe_and_drift_gate_findings.md`。

## 结案决议（2026-12-08）
- **阶段性收口定案**：本卡已完成 Scheme C 全量代码、单测、双角色 8-bit MLX 真机消融与 `gemini-4-hydrogen --double-blind-swap` 权威盲评。经与用户架构复盘及追加的 Slot 2（`Cognition`）零合成原著正反真迹真机摸底（见 `kb/slot2_cognition_raw_quotes_baseline_diagnostic.md`），确认**常驻世界观倾向与无场景直问应归位至 Slot 2（`Cognition`）深研，而非在 Slot 3（`Attitude`）堆叠推理期门控**，且通用机身必须保持价值中立。
- **保留资产**：C0 硬死区纯客观 `D_off` 默认契约、风格平衡 `D_off`、四形态同核评测套件与长故事技术反作弊集、双角色 `.safetensors` 消融产物与实测报告。
- **冻结项**：`V_shell` 投影、Tap A、Tap B 仅作为消融开关留存于 `orrery/value_tree_sweep.py`，**不合入默认推理路径**。
- **后续承接**：已新立 Slot 2（`Cognition`）P0 + P1 专项诊断研究卡，按阶段判断点推进。
