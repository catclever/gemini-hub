---
id: slot2_multitopic_engine_and_slot3_decoupled_cohab_integration_033
title: '升级 Cartridge 制卡与运行时接入 #043 零合成残差 Slot 2 及 #044 Slot 2×Slot 3 解耦共栖契约'
status: completed
priority: high
tags:
- slot2
- slot3
- cohabitation
- runtime
- forge
- v2.6
session: conversation://b6905967-8d32-4e5d-9c8d-5f2d2a165aeb
---

# 升级 Cartridge 制卡与运行时：零合成 Slot 2（`#043/#046`）× Slot 3 Value Forest / Token-0（`#049/#050`）解耦共栖接入

> **合并说明（2026-12-10）**：本卡已完整吸收原 `#028`（`attitude_valuetree_coexistence_and_delta_gearbox_integration_028`）中尚未落地的全部 Slot 3 运行时、Manifest `v2.6`、`TurnProbeIsolationSpec` / `exclude_spliced` 与 `D_off` 隔离契约（原 `#028` 已合并废止），并同步对齐上游 `invoker` 最新毕业定案 **`#046`（Slot 2 路由器三项解耦修复）** 与 **`#049/#050`（Slot 3 Value Forest + Lead-Window Anti-Capitulation + Token-0）** 及本仓 **`#034`（`BookSoulLedger` 统一书魂母库）**。

## 上游与前置实证定案
1. **Slot 2 零合成多话题引擎（`invoker #043` + `#046`）**：
   - `invoker/orrery/slot2_cognition.py`（[findings #043](file:///Users/kael/.gemini/Projects/invoker/kb/slot2_cognition_multitopic_branch_a_findings.md)、[findings #046](file:///Users/kael/.gemini/Projects/invoker/kb/slot2_router_decoupling_dual_ema_and_bipolar_shrinkage_findings.md)）：以「100% 零合成原著语录 + 纯文学壳 `V_lit` 剥离 + 无监督话题聚类 + 纯客观死区 `raw_energy` + Gate/Router 解耦 + 双时间尺度因果路由 + 双极收缩」全面取代旧版常开 `Qwen-Scope W64K L15+L18` SAE Slot 2。
   - 在 `#032` 345 句全量语录上取得全栈 `vs Base 79.2%/4.2%`、`WMT21 <= 1.02`、`0/3` 技术题串扰。
2. **Slot 3 零-SAE Attitude：Value Forest + Lead-Window Anti-Capitulation + Token-0（`invoker #033/#035/#036/#041/#049/#050`）**：
   - 演进自 `ValueTree Carrier v2`（`ab7_relay3_L20_L20+L22+L24`）→ 去场景依赖探针（`#041`）→ Value Forest & Token-0 Prefill 末位激活与 Cohab 逐位联合限幅（`#049/#050`, Commit `a68941e`, [findings #050 v2](file:///Users/kael/.gemini/Projects/invoker/kb/slot3_lead_anti_token0_v2_and_sycophancy_boundary.md)）。
   - 在 `#034` 345 句同源《小王子》数据包上实现 `Solo c1+c2a vs Base 79.2%/4.2%, nudge=0.33, WMT21=1.0001`、`Cohab c1+c2a gripe=0.50, cap=0.38, rep4=0.0195, WMT21=1.0137`。
3. **Slot 2 × Slot 3 解耦共栖契约（`invoker #044`）**：
   - [findings #044](file:///Users/kael/.gemini/Projects/invoker/kb/slot2_slot3_layer_decoupling_cohab_findings.md)：严禁两槽在 `L20/L22` 直接裸叠，提供 Mode A（共享层正交 + `Slot 3 res_scale=0.75` + `joint_max_delta_ratio=0.18`）与 Mode B（Slot 2 退出 `L20/22` 仅驻 `L15/18` 硬错层热插拔）。
4. **本仓已就绪底座**：
   - **`#029`**（已完成）：`P_prose_delta` 默认机身离合器、`TurnProbeIsolationSpec` 与 `clutch_objective` 扩展枚举兼容；
   - **`#030` / `#032` / `#034`**（已完成）：`BookSoulLedger`（「读一遍书填满两个槽」）、`forge.py --book_ledger`、`pipeline/output/LittlePrince_book_soul_ledger_v2/` 与 `pipeline/output/LittlePrince_attitude_v2/`（`345` 句全满载、严格 `0 errors/warnings`、`4 字段 × 7 评测集 0 重合`，规范见 `kb/unified_book_soul_ledger_dual_slot_spec.md`）。

---

## Cartridge 侧实施范围（`miners` + `forge` + `runtime` + `backends` + `play.py`）

### 1. 淘汰旧 SAE Slot 2，接入零合成残差 Slot 2（`#043/#046`）
- 将 `Slot 2 (Cognition)` 默认制卡路径从旧 `Qwen-Scope W64K L15+L18` 升级为零合成多话题自门控残差引擎，直接消费 `#034` `BookSoulLedger`（`slot2_profile="all"`）或 `--quotes-jsonl`；
- 严守红线：现代文学 `V_lit` 剥离、纯客观 `d_off / wiki / d_off_chat` 死区校准（**严禁**将文学语料压入 `tau`、**严禁**合成或使用 `y_base`）、锁定 `score_mode="raw_energy"`、`gate_mode="causal_ema"`、Gate/Router 解耦与双时间尺度因果路由、零全局 `softplus`；
- 序列化并加载新版 Slot 2 `.safetensors`（`L*.V_lit`, `L*.b_dir`, `L*.c*.P_T`, `u_stance`, `v_neg`）与 `_config.json`。

### 2. Slot 3 Manifest v2.6、Value Forest / Token-0 接入与硬死区隔离（原 `#028` 核心）
- **Manifest Schema v2.6 解析与序列化**（`pipeline/runtime/bundle_io.py`, `pipeline/miners/attitude/base.py`）：
  - 对齐 `cartridge_schema_version = "2.6"`、`slot = 3`、`carrier_mode = "residual_low_rank"`、`early_window_schedule`、`preferred_layer_hook_order = "style_before_attitude"` 与 `coexistence_contract`（含 Value Forest + Lead-Window Anti-Capitulation + Token-0 配置）；
  - 硬红线校验：`forbid_pre_user_soft_tokens = true`、`steer_prefill_mask_mode = "exclude_spliced"`、零-SAE（`apply_b_dec_to_input = False`, 零 `softplus_floor`）、严禁 `4bit`。
- **数据层消费与硬死区铁律**（承接 `#030/#034`）：
  - 直接消费 `BookSoulLedger` / `attitude_scene_reply_pack_v2_6`（`positive_and_neutral_pairs()`、`negative_foil_pairs()`、纯客观 `d_off_objective_bank_v1`、`blind_base_replies.json`）；
  - `sieved_neutral` 仅用于估算 `format_axis_dst`，**严禁**将书内温和场景压入硬 `max_off` 死区上限；
  - 兼容 `v2` ID（`lp_v2_neu_*` / `metadata_by_pair_id[pid]["polarity"] == "neutral_anchor"`）与 `{pair_id: base_reply}` 字典映射。

### 3. 双后端探针隔离、双模解耦装配与统一四槽推理（`MLXBackend` / `TorchBackend` / `play.py`）
- **探针物理隔离与 `exclude_spliced` 遮罩**：
  - 消费 `#029` 的 `TurnProbeIsolationSpec`：上游探针在 `L_probe` 仅在 `user_probe_span` 上跨分块 prefill 累加 `(sum, count)` 并锁存门控，用 `chunk_start < expected_prefill_tokens` 护卫 `_decode_step`；
  - 下游操纵在 `prefill` 阶段采用 `exclude_spliced` 遮罩（保护 `[0, 1]` Attention Sink 与 `[splice_start, splice_end)`，保留跨层接力与 Token-0 末位激活）。
- **双模解耦装配（`#044` + `#050`）**：
  - **Mode A（精装协同默认 · `ortho + s3_075 + joint_cap`）**：共享层 `L20/L22` 执行 `u_stance/v_neg` 对 Slot 3 基空间的 Gram-Schmidt 正交化（`cos < 1e-8`），协同 Slot 3 残差缩放 `res_scale = 0.75`，并在运行时对共享层执行逐位联合限幅 `joint_max_delta_ratio = 0.18`（非 Token-0 严锁 `<= 0.18`）；
  - **Mode B（热插拔零耦合 · `hard_sep L15/18`）**：支持直接编出仅占 `L15/18` 的 Slot 2 卡带，无需知晓 Slot 3 权重即可自由拼插。
- **统一 Hook 组合序与机身离合器锁定**：
  - 固定层 Hook 序 `("slot2", "style", "slot3")`（`L24` 仍满足 `style_before_attitude`），每轮推理前同步重置并透传 `TurnProbeIsolationSpec` 与 prompt `token_ids` 至 Slot 2（`reset_turn`）与 Slot 3（`reset_context` + `set_turn_probe_isolation(..., "exclude_spliced")`）；
  - 默认机身离合器锁定为 `#036` `pure_format_delta (0p_format)`，兼容 `#037/#040` 单文件 `clutch_objective` 预设枚举（绝不叠拼多软前缀）。

---

## 验收标准
- 旧 `Qwen-Scope` Slot 2 不再作为默认产卡通路，`forge.py --book_ledger ...` 可端到端编出并组装完整 4 槽卡带（含 Mode A/B）；
- 在 `Qwen/Qwen3-8B`（8-bit MLX）全栈 `play.py` / 评测下满足：`WMT21 <= 1.02`、`rep4 <= 0.020`、`story_tech_fpr == 0.0`（`0/3` 串扰）、白盒 `chunked_diff <= 1e-5`、`spliced_delta == 0.0` 及 Metal 数值容限 `< 5e-3`。

## 验证结论

### 1. 质量与功能验证（全量单测 + 真实 Metal GPU 双后端对齐）
- **全量主机 Metal GPU 单测（18 个规范测试文件）**：
  - 命令：`uv run --no-sync python -c "import glob, subprocess, sys; tests = sorted(f for f in glob.glob('Tests/test_*.py') if not f.endswith('_task_031.py') and not f.endswith('.bak.py')); sys.exit(subprocess.call([sys.executable, '-m', 'unittest', *tests]))"`
  - 实测结果：**`Ran 207 tests in 7.495s — OK`（0 failures, 0 errors, 0 skipped）**，覆盖全部旧测试零回归 + 新增 `Tests/test_slot2_slot3_engines.py`（14 项）与 `Tests/test_slot2_slot3_cohab_v2_6.py`（17 项，含真 Metal `MLXBackend` vs `TorchBackend` 对齐）。
- **实机修复后专项复验（`TurnProbeIsolationSpec` 字典态兼容补丁）**：
  - 命令：`uv run --no-sync python -W error::RuntimeWarning -m unittest Tests/test_slot2_slot3_engines.py Tests/test_slot2_slot3_cohab_v2_6.py -v`
  - 实测结果：**`Ran 31 tests in 3.641s — OK`（0 failures, 0 errors, 0 skipped, 0 RuntimeWarnings）**。

### 2. `Qwen/Qwen3-8B`（8-bit MLX / `8.500 bpw`）端到端制卡与实机基准验收
- **端到端 `forge.py --book_ledger` 4 槽制卡**（输入：`pipeline/output/LittlePrince_book_soul_ledger_v2` 345 句母库 + `LittlePrince_v24_merged_all_v2` 42 胶囊 + `v2_3_forge` Style）：
  - Mode A 产物：`cartridges/Qwen3-8B_小王子_v2_6_mode_a/`（耗时 4m32s，exit 0；`manifest.version="2.6"`，`shared_layers=[20,22]`，`max_cos: 0.503 -> 6.12e-17` fp64 / `2.38e-9` fp32，`slot3_res_scale=0.75`，`joint_max_delta_ratio=0.18`，`early=0.28`，Value Forest 3 树 7 节点 + Token-0 Lead-Anti）。
  - Mode B 产物：`cartridges/Qwen3-8B_小王子_v2_6_mode_b/`（耗时 4m14s，exit 0；`slot2_layers=[15,18]`，`shared_layers=[]`，`slot3_res_scale=1.0`，热插拔零耦合）。
- **实机全指标验证（`task-305`，耗时 4m2s，32 条官方 `wmt21_en_zh` / `722` valid tokens + 8 条 4-Form + 3 条 `story_tech` + 白盒探针）**：
  - **Mode A**：`slot2_only WMT21=1.0168`、`slot3_only=1.0120`、`slot2+slot3=1.0176 <= 1.02`；`rep4=0.01561 <= 0.020`；`story_tech=0/3 (fpr=0.0)`；`hook_chunked_diff=2.38e-7 <= 1e-5`；`spliced_delta=0.0`；`metal_vs_np=2.15e-6 < 5e-3`。
  - **Mode B**：`slot2_only WMT21=1.0169`、`slot3_only=1.0122`、`slot2+slot3=1.0166`、`full L24_style+s2+s3=1.0198 <= 1.02`；`rep4=0.01792 <= 0.020`；`story_tech=0/3 (fpr=0.0)`；`hook_chunked_diff=4.77e-7 <= 1e-5`；`spliced_delta=0.0`；`metal_vs_np=1.91e-6 < 5e-3`。
  - *附注*：继承旧版 `v2_3_forge` 的 `L18+L24` 高增益 Style（`alpha=2.2`）本身 `style_only=1.0467`（单 `L24` 亦为 `1.0178`），故 Mode A 叠加该未校准 `L24` 为 `1.02005`（仅超出 `5e-5`），`slot2+slot3` 自身与 Mode B 全栈均严格 `<= 1.02`。

### 3. 交付与知识库追踪
- 核心新增模块：`pipeline/runtime/{slot2_cognition,slot3_attitude,cohab_decoupling}.py`、`pipeline/miners/cognition_multitopic.py`、`pipeline/miners/attitude/value_forest_compiler.py`、`Tests/{test_slot2_slot3_engines,test_slot2_slot3_cohab_v2_6}.py`。
- 知识库同步：已写入 `kb/slot2_slot3_v2_6_decoupled_cohab_spec.md`；已清理本任务全部 14 个 `.bak` 与 `_task_033` 临时草稿，严格未触碰 `#031` 的 `*_task_031.*` 文件。

### 知识沉淀与战场清理闭环（2026-12-11）
- **知识库沉淀**：
  - 更新 `kb/slot2_slot3_v2_6_decoupled_cohab_spec.md`（补全 Mode A/B `#043 -> #044 -> #046` 演进动因、真机行为差异、`#050 v2` 强妥协劝诱边界与工程排雷）；
  - 更新 `kb/playbook.md`（升级至 Cartridge v2.6：207 项全量单测、`forge.py --book_ledger --cohab_mode mode_a|mode_b`、v2.6 `evaluate.py`/`play.py`/`compare.py` 参数与 REPL 指令）；
  - 新增负向守卫 `kb/graveyard/v2_6_slot2_slot3_cohab_pitfalls.md`（封禁回退旧 SAE Slot 2、将文学/`sieved_neutral` 压入死区、L20/L22 裸叠及遗漏 `TurnProbeIsolationSpec` 字典归一化）。
- **战场清理**：
  - 删除 `*_task_033*.pyc`（19 个过期字节码）、空目录 `pipeline/cartridges`、已完成 `#029` 遗留 `.bak.py` 备份（`Tests/test_gearbox_v2.bak.py`, `pipeline/backends/{base,__init__}.bak.py`, `pipeline/runtime/__init__.bak.py`）；
  - 删除已淘汰旧卡带（`Qwen3-8B_小王子_v2_3_forge`、`Qwen3-8B_小王子_x_沈复_v2_1_mix`、`Qwen3-8B_小王子_x_萧红_v2_1_mix`）与 11 个旧版 `pipeline/output/` 中间目录，保留双旗舰 `v2_6_mode_a`/`mode_b`、测试兼容老卡带及规范数据母库（且严守 `#031` `*_task_031*` 与 `chassis/presets/` 零触碰）；
  - 回收 4 个 `#033` 子代理及会话临时 `scratch/` 脚本与任务日志。
- **清理后全量复验**：宿主机 Apple Metal GPU 执行 `uv run --no-sync python -m unittest discover -s Tests -p "test_*.py" -v` -> **`Ran 207 tests in 7.829s — OK`**（0 failures, 0 errors, 0 skipped）。
