---
id: early_layer_crisp_gearbox_and_voice_projector_integration_054
title: '接入 invoker #059 双版本去温情机身滤镜（0p_crisp_terse_t84 / balanced_t144）与早中层声线投影器'
status: completed
priority: high
tags:
- gearbox
- chassis
- presets
- early-voice
- slot1
- play-py
- v2.8
session: conversation://f694a6c6-8482-4bac-82c1-a172220626a4
---

## 上游来源与实证依据（`invoker #059`，承接 `Cartridge #042 / #053`）
上游 `invoker #059`（`early_layer_voice_decoupling_and_contrastive_soul_research_059`，已结案 `completed`）在 `Qwen/Qwen3-8B`（8-bit MLX）上完成了早层语感脱壳（`L0–L16`）与反差书魂（《小王子》vs 鲁迅《呐喊》）原研，并经 `312 + 48 = 360` 次 `L1 lan_deepseek` 盲态与双向换位裁判实证突破了 `#053` 的“暖男心理博主壳”天花板：
- **病因定位（Phase 0）**：旧 `0p_format` 在起手窗口强压断句标点（`-4.31`）并将暖男/端水词拉升 `+1.68`（`+5.35×`），在 `L10–L12` 制造 `60.5%` 相对隐藏态偏移，将日常闲聊拉长至 `39.7–46.4` 字/句并把满血 Slot 2+3 锁死在 `100% AI`（`warm_shell=1.92`, 小王子盲辨 `0%`）。
- **核心突破（跨层超加性律）**：将机身换装 `0p_crisp_terse_t84` 并叠加早中层前导衰减残差（`B1 L6–L12/L8–L16`）+ 通用反温情轴（`C L10–L16`）后，同一套 `Slot 2 BookActivator + Slot 3 ValueForest` 的 `warm_shell` 暴降 **-91%（`1.92 -> 0.17`）**、小王子盲辨 **`0% -> 58%`**（鲁迅 **`33%`**）、对旧全栈双向换位盲评 **`83.3% W / 0.0% L`（`swap=0.833`）**、两书反差 **`1.33 / 2.00`**，`WMT21 PPL = 1.0000–1.0003`，`256-tok rep4 = 0.0000–0.0112`，`E1` Go 代码逐字零误触、零实体泄漏。

---

## 上游待接入资产清单（源目录：`/Users/kael/workbench/magician/vault/sightings/early_voice_059/`）

### 1. 机身侧 · 双版本 `0p_crisp` 单离合器（均严格 `gearbox_v2_clutch` / `P_prose` / `60` 张量，直接平替不叠加）
| 预设别名 | 源文件（含对应 `_config.json`） | `bytes` / `sha256` 前缀 | 定位与实测指标 |
| :--- | :--- | :--- | :--- |
| **`0p_crisp_terse_t84`** | `qwen3_8b_clutch_0p_crisp_terse_t84.safetensors` | `4,339,344` / `f3eb4f4d27a64faa` | **强破壳极简短句版（换魂全栈推荐）**：`t_max=84, kl_win=64, zero_frac=0.5892`；单挂 `AD_len=16.4, rep4=0.0042, warm=1.08, coh=1.92`；叠全栈 LP `warm=0.17, LP=58%, rep4=0.0035, PPL=1.0003`；叠鲁迅 `warm=0.42, NH=33%, rep4=0.0000, PPL=1.0000`。 |
| **`0p_crisp_balanced_t144`** | `qwen3_8b_clutch_0p_crisp_balanced_t144.safetensors` | `4,339,448` / `05eff1add6230710` | **温和自然展开中短句版（可选平替）**：`t_max=144, kl_win=96, zero_frac=0.8070`；修正 `0p_format` 长句（`39.7->27.4`）且零短题截断（均 `260.6` 字, `rep4=0.0156, PPL=1.0000`），但因 `Qwen3-8B` 自教师 144-tok 后段回流暖壳（单挂 `warm=1.83`），全栈破壳力弱于 `terse_t84`。 |

*(配套清单：`crisp_presets_manifest.json`；保留既有 `0p_format` / `1p_embodied` / `3p_narrator` / `2p_direct` 完全不变。)*

### 2. 卡带侧 · 早中层书魂声线投影器（`early_voice_projector_bank_v1`，零训练 ~2s 拟合，`.safetensors` + `_config.json`）
- `b1_little_prince_L6_12.safetensors`（`591,688` bytes, `sha256: e3526a64532ae50d`, `24` tensors）
- `b1_luxun_nahan_L6_12.safetensors`（`591,688` bytes, `sha256: 0a3f95d84faf9077`, `24` tensors）
- `b1_little_prince_L8_16.safetensors`（`739,624` bytes, `sha256: f97d01115d741bc4`, `30` tensors）
- `b1_luxun_nahan_L8_16.safetensors`（`739,624` bytes, `sha256: 33f51f7e80497ed0`, `30` tensors）
- 参考深层对比库（仅供对照，不替换既有 Slot 2/3）：`deep_soul_{little_prince,luxun_nahan}_L18_24.safetensors`

### 3. 机身可选 · 通用去温情/反附和单边抑制轴（`anti_warmth_shell_bank_v1`）
- `route_c_anti_syc_L8_16.safetensors`（`328,512` bytes, `sha256: c3748521fe08b47e`, `10` tensors，`D_off cos <= 1.02e-8`）
- 说明：双极 `C_bip (L10–L16)` 实测压暖壳效果更佳，可在 `Cartridge` 接入时同步参考 `invoker` 的 `orrery/early_voice.py` (`AntiWarmthShellBank` / `AntiWarmthShellHook` 与 `BipolarAntiSycophancyHook` 设计) 决定是否随机身导出双极权重。

---

## 接入实施范围
1. **机身预设注册与切换（沿用 `#031` `chassis/presets/` 契约）**：
   - 将 `qwen3_8b_clutch_0p_crisp_terse_t84` 与 `qwen3_8b_clutch_0p_crisp_balanced_t144`（含 `_config.json`）拷入 `Cartridge/chassis/presets/` 并更新 `presets_manifest.json`（保留旧 `0p_format` 不删）；
   - 在 `pipeline/config.yaml` `chassis.gearbox_presets_by_model.qwen3-8b` 注册 `0p_crisp_terse_t84` 与 `0p_crisp_balanced_t144`；
   - 扩展 `play.py --gearbox_preset` 与 REPL `/gearbox preset` 的 `choices`（维持严格单离合互斥语义，严禁叠拼多个 L0 前缀）。
2. **可选早中层书魂声线槽运行时（`EarlyVoiceProjector` 双后端 MLX + Torch）**：
   - 在 `pipeline/runtime/` 与 `pipeline/backends/{mlx,torch}_backend.py` 新增可选轻量 `EarlyVoiceProjectorHook`（兼容 `early_voice_projector_bank_v1`）；
   - **默认掩码与门控**：`mask_mode="assistant_and_decode"`（确保 `[0, splice_end)` 用户段与软前缀 `delta == 0.0`，不漂移 `L12/L18/L20` 探针）；沿用 `AlidadeRegisterDial` 的 `user_span` `gate_g` 锁存（`gate_g <= 0.0` 精确短路为 `0.0`，保障 `WMT21` 与代码题零扰动）；
   - **前导窗衰减默认参数（严禁稳态满载）**：`lead_window_tokens=22`, `lead_boost=1.40–1.45`, `steady_scale=0.35`, `max_delta_ratio_lead=0.095–0.110`, `max_delta_ratio_steady=0.045–0.048`；
   - 可选接入 `route_c_anti_syc_L8_16` / 双极反端水开关（`--anti_warmth` / config 开关），并在 `manifest.json` 向后兼容声明可选 `early_voice` 字段（旧卡带无此字段时零行为变化）。
3. **制卡侧可选支持（Phase 2，可按需拆分）**：
   - 参考 `orrery/early_voice.py:fit_early_voice_projector_bank`，后续可在 `forge.py` 支持炼制新书卡带时自动顺带拟合 `early_voice_L6_12.safetensors`（~2s，100% 真实原著去实体 + `D_off` 正交）。
4. **单测与真机四方复验**：
   - 新增/更新 `Tests/`：预设加载与 SHA-256 校验、`--gearbox_preset` 单离合切换、MLX/Torch `EarlyVoiceProjectorHook` 对等性、白盒不变性（`user_span_delta==0.0`、`spliced_span_delta==0.0`、`gate_g=0.0` 短路、`chunked_prefill_parity < 1e-4`、`D_off cos < 1e-5`）；
   - 在 `Qwen/Qwen3-8B`（8-bit MLX）上复用 `#053` 的 A1–A3 + D1/D2/D4/D6 + E1/E2 题集，对比 `0p_format` vs `0p_crisp_terse_t84` vs `0p_crisp_balanced_t144` × `《小王子》v2.7` vs `鲁迅《呐喊》v2.7`，复核 `WMT21 PPL <= 1.02`、`256-tok rep4 <= 0.02`、`E1` 零误触与盲态反差区分度。

---

## 必须遵守的墓地红线（来自 `invoker #059` 及既有契约）
- **严禁叠加多个 L0 软前缀**（`gearbox_v2_clutch` 严格单文件单选）；
- **严禁把书魂续写/文风蒸馏进 L0**（路线 B2 已证触发 36 层级联排比复读 `rep4=0.30–0.44`，已入墓地）；
- **严禁早层残差在稳态段使用 `steady_scale >= 0.8` 恒定满载**（已证令《小王子》撞 `rep4=0.3535` 复读墙，已入墓地）；
- **严禁压制动作动词**（`1p_dialogue` 失败教训）、**严禁复辟 `#056` ISM 视角阀**、**严禁 `4-bit` 量化**；
- **下游 Slot 3 `ValueForest` 必须继续保持 `steer_prefill_mask_mode="exclude_spliced"` 与 `cross_tree_mode="winner_take_most"`**（不可改 `assistant_only` 或 `WTM-peak`）；
- **严禁用纯关键词规则做 Go/No-Go**，反差与脱壳验收须用语义盲评裁判。

## 关联参考（`invoker` 仓）
- 核心实现：`/Users/kael/workbench/magician/orrery/early_voice.py`（及 `orrery/tests/test_early_voice.py`）
- Active KB：`invoker` `kb/early_layer_voice_decoupling_and_contrastive_soul_findings_059.md`、`kb/route_a_dual_crisp_versions_and_self_teacher_rebound_059.md`
- 墓地反模式：`invoker` `kb/graveyard/layer0_book_voice_overloading_and_static_early_steady_loop.md`
- 上游关联任务：`invoker #059`（已 `completed`）；下游前置任务：`Cartridge #031`、`#042`、`#053`。

> 交接备注：本卡由 `invoker #059` 验收结案后为 `Cartridge` 创建，保持 `backlog` 与空 `session`，待后续 `Cartridge` 会话认领执行。

## 验证结论（Phase 1 · 2026-12-26）

### 1. 质量验证（Dual-Track Track 1）
- **资产拷贝与 SHA-256 核验（7 组 `.safetensors` + `_config.json`）**：全部字节数与 SHA-256 与上游 `invoker #059` 清单 100% 一致（`0p_crisp_terse_t84`: `f3eb4f4d27a64faa`, `0p_crisp_balanced_t144`: `05eff1add6230710`, `b1_*`: 4 套, `route_c_anti_syc_L8_16`: `c3748521fe08b47e`）。
- **合入后全量单测回归（宿主机 Metal GPU）**：
  - `uv run --no-sync python -m unittest discover -s Tests -p "test_*.py"` -> **`Ran 319 tests in 20.197s — OK`**（修复 `attach_cartridge` 中对 `reset_turn` 多余 `gate_g=` 关键字参数以保持对 spy/子类的向后兼容）。
  - 覆盖：新预设 SHA-256/加载/单离合互斥、`b1`/`route_c` 正交性（`max_doff_cos < 1e-5`）、5 项白盒不变性、NumPy/MLX/PyTorch 数值对等性、`manifest.json` 无 `early_voice` 向前兼容、CLI/REPL 参数解析。
- **`Qwen/Qwen3-8B`（8-bit MLX）真机 7 组对比 + 5 组定向消融复验（`#053` `A1–A3, D1/D2/D4/D6, E1/E2`, `temp=0.0`, `max_tokens=256`）**：
  - 白盒安全全组达标：`PPL ratio = 0.9956–0.9988 <= 1.02`、`user_span_delta_max == 0.0`、`spliced_span_delta_max == 0.0`、`E1` Go 代码题全组 `gate_g == 0.0`（`ev_active = 0, aw_active = 0`；`NH` 三组逐字一致）。
  - `LP_terse_t84_solo`: `AD_len=14.99, rep4=0.0024 (max 0.0167), warm=1, ent=0`；`LP_terse_t84 + b1_L6_12`（无 `route_c`）: `AD_len=11.66, rep4=0.0040 (max 0.0278)`；`LP_terse_t84 + aw_only(0.25)`: `AD_len=10.47, rep4=0.0018 (max 0.0125)`。
  - `NH_terse_t84_full`: `AD_len=13.45, rep4=0.0014 (max 0.0097), warm=0, hedge=0, syc=0, md=0, ent=0, E1_exact=True`（`D2` 鲜明鲁迅冷峻白描）。
  - **关键叠层红线发现**：`b1_little_prince_L6_12` 与单边 `route_c_anti_syc_L8_16`（`plain_excess_rate=0.817–0.950`）在 `L8/L10/L12` 同层叠装诱发《小王子》`A1/A3` 排比复读（`rep4=0.7233–0.8775`，实锤 `Slot 1 L24` 无罪）；因此维持 `anti_warmth_enabled=False`（opt-in）默认安全策略。详见 Active KB `early_voice_crisp_gearbox_integration_054.md`。

### 2. 交付痕迹（Dual-Track Track 2）
- 11 份文件已由 `merger` 校验合入工作区（9 份原文件备份为 `*.bak.*`，待用户验收后清理与提交）：
  - `chassis/presets/presets_manifest.json`（+ 2 份 `0p_crisp` 预设二进制）、`chassis/early_voice/*`、`chassis/anti_warmth/*`
  - `pipeline/config.yaml`、`pipeline/runtime/{gearbox,early_voice,bundle_io,player}.py`、`pipeline/backends/{mlx,torch}_backend.py`、`play.py`
  - `Tests/{test_gearbox_v2,test_early_voice_integration_054}.py`
- 知识沉淀：`early_voice_crisp_gearbox_integration_054.md`（active）。
- 未做 git commit/push（等待公主验收确认，并可按需拆分 Phase 2 `forge.py` 自动拟合 `early_voice_L6_12`）。

## 验收补充（2026-12-26 · 纯净 `solo` 与 `2×2×2` 单项优化矩阵）

- **纯净 `solo`（`t84` vs `t144` vs 裸模，`temp=0.0, max_tokens=256`）**：
  - `0p_crisp_balanced_t144` 在三组纯净 `solo` 下同样复现暖壳/申论/Markdown 回流与 `A1/A3` 死循环（`LP_t144_solo` 复读 + 漏原著名，`NH_t144_solo` A2 变健康顾问 + A3 复读）；
  - `0p_crisp_terse_t84` 全组零循环、零 Markdown、零客服腔。
- **`2×2×2` 单项优化矩阵（`+B1 L6–L12` vs `+C L8–L16`，不含 `full`）**：
  - `t144` 四组全部踩雷（`mean rep4 = 0.0519–0.1363`, `max = 0.2213–0.6403`，含 `LP_t144_b1` D2 漏 `【当前场景档案】` 与 `NH_t144_b1` A3/D4 复发 `1.2.3.4.`）；
  - `t84` 四组全部零循环（`mean rep4 = 0.0000–0.0040`）：`LP_t84_b1`（`rep4=0.0040, max=0.0278`）、`NH_t84_b1`（`rep4=0.0000`）、`LP_t84_c`（`rep4=0.0018`）、`NH_t84_c`（`rep4=0.0000`，但 D2 反问陷阱被带偏附和“是的，这可以算一种清醒”）。
- **最终推荐定案**：以 **`0p_crisp_terse_t84` + 按卡带可选 `B1 L6–L12`（默认保持 `anti_warmth_enabled=False`）** 作为 `#054` 推荐配置结项。
- **清理状态**：已移除全部 9 份 `*.bak.*` 与 9 份 `*_task_054*.pyc`；已静默回收 `dev` / `merger` 子代理。
