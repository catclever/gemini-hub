---
id: early_layer_voice_decoupling_and_contrastive_soul_research_059
title: 早层语感脱壳（L0–L12）与反差书魂真实换魂（小王子 vs 鲁迅《呐喊》）原研
status: completed
priority: high
tags:
- research
- gearbox
- slot1
- voice
- early-layer
- contrastive
session: conversation://dd8ab5d6-dc80-42a5-9270-91620c1263d7
---

## 来源与实证动机（来自 Cartridge `#042` / `#053` 四方同台实测，2026-12-25）
在 `Qwen/Qwen3-8B`（8-bit MLX）上，用同一组日常闲聊（加班挤地铁、烤红薯、断舍离旧本）与零原著词现代两难题，对 **`bare_base` / `gearbox_only` / `《小王子》v2.7 (#042)` / `鲁迅《呐喊》v2.7 (#053)`** 做四方同台对照后，暴露出根本性的**早层（`L0–L12`）与深层（`L18–L24`）分工失衡**：
1. **`Gearbox P_prose` 的隐性温和长句偏置**：`bare_base` 平均句长 `25.62` 字，仅挂底盘 `gearbox_only` 就暴涨至 **`39.19` 字/句**，且在 `L0` KV 拼接的 16 个软 token 处把整轮对话强锚定为“流畅、温和、共情的现代心理博主散文腔”。
2. **深层安全限幅残差撞上 RLHF 暖男壳天花板**：即便在鲁迅《呐喊》卡带上，三个深层槽同时全火力点火（`Slot 1 L24` 双向 `+12/-12` `r=3.5%` + `Slot 2 BookActivator L18/20/22` 满门控 `1.00` + `Slot 3 ValueForest c2a_tapa_bal` `s3_eff=0.415–0.631`），《呐喊》在零原著词场景下依然说出“那一刻的香气仿佛把整个疲惫的世界都温柔地包裹了起来”、“其实我也有点舍不得扔旧东西呢”、“公司存在的意义不仅仅是完成任务，更是培养人才”，与 `gearbox_only` 和《小王子》肉眼几乎难以区分。

## 核心原研问题
如何在保持 **`WMT21 PPL <= 1.02`、技术/代码题 `0%` 误触、`256-tok char_rep4 <= 0.02`** 的前提下，打破 `Qwen3-8B-Instruct` 的温和共情客服壳与 `Gearbox P_prose` 的单一散文壳，让两张反差极大的书魂卡（如《小王子》vs 鲁迅《呐喊》）在**日常闲聊与零原著词现代议题**上呈现出肉眼可辨的真实“换魂”区分度（句长节奏、冷峻/温润语感、反讽/童真视角）？

## 拟探索路线（须逐项受控消融）
1. **路线 A · 拆解并“去温情化”底盘 `Gearbox P_prose`**：诊断现有 `qwen3_8b_gearbox_v2_delta.safetensors` 携带的隐性长句/共情偏置，验证是否能蒸馏出**纯去列表、不拉长句、不注温情**的真正中性结构离合器（可与 `#051` 去 AI 文艺/共情壳联动）。
2. **路线 B · 卡带早层轻声线/语域锚点（`L0–L12`）**：验证在 `L0` 之外的中早层（如 `L4–L12` 低秩残差/注意力头语域轴）或**替代式单离合器（非叠加！）**的书魂专属早层声线锚点（Book-Specific Ephemeral Voice Clutch / Early-Layer Style Projector），测量其能否在不破坏 `L20->L22->L24` 跨层态度接力与 `TurnProbeIsolationSpec` 的前提下，真实拉开《小王子》与鲁迅《呐喊》的句长与语感距离。
3. **路线 C · 联动 `#038` Route 2 通用 Anti-Sycophancy 轴**：验证去角色通用的反共情/反圆滑端水抑制轴与书魂声线锚点的协同效应。

## 必须遵守的既有墓地红线
- **严禁叠加多个竞争的 `Layer-0` Soft Prefix**（参见 `graveyard/layer0_multigear_soft_prefix_non_composability.md`：Softmax 注意力下多路 L0 软前缀不可正交组合）；
- **严禁 `L0` 离合器误压动作词/立场词截断下游 ValueForest**（参见 `graveyard/gearbox_1p_dialogue_truncates_ab7_stance.md`）；
- **严禁使用 `assistant_only` 掩码切断跨层接力**，保持 `exclude_spliced` 与 `TurnProbeIsolationSpec`（参见 `graveyard/assistant_only_prefill_mask_breaks_cross_layer_relay.md`）；
- **严禁复辟 `#056` ISM 视角阀**、**严禁 `WTM-peak` 默认化或 `margin=0` 撞复读墙**、**严禁 `4-bit` 量化**；
- **严禁用纯关键词规则做 Go/No-Go 验收**，必须使用双盲语义裁判 + 量化句长/反差盲测（《小王子》vs 鲁迅《呐喊》vs `gearbox_only`）。

## 实证资产坐标（Cartridge 仓）
- 对比卡带：`Cartridge/cartridges/Qwen3-8B_小王子_v2_7_042_bistyle` vs `Cartridge/cartridges/Qwen3-8B_呐喊_v2_7`
- 鲁迅《呐喊》纯净原著：`Cartridge/pipeline/input/呐喊/呐喊.txt`（15 篇 / 69,977 字）
- 本次四方基线报告：详见 `Cartridge` 看板 `#042` 与 `#053`。

## 研究实施与双轨验证结论（2026-12-25）

### 核心代码与产物交付
- 新增原研模块与单测：[orrery/early_voice.py](file:///Users/kael/workbench/magician/orrery/early_voice.py)、[orrery/tests/test_early_voice.py](file:///Users/kael/workbench/magician/orrery/tests/test_early_voice.py)（严格遵守 4 层单向 DAG、`TurnProbeIsolationSpec`、Route 2B 零合成纯人类原著、`#052` 分层裁判契约）。
- 实证权重与报告落盘：`vault/sightings/early_voice_059/`（`phase0_anatomy.json`、`qwen3_8b_clutch_0p_crisp.safetensors`、`b1_{little_prince,luxun_nahan}_L{6_12,8_16}.safetensors`、`deep_soul_{little_prince,luxun_nahan}_L18_24.safetensors`、`route_c_anti_syc_L8_16.safetensors`、`ablation_eval_r{2,3,4}*.json`、`l1_*.json`）。
- 知识沉淀：Active 卡片 `kb/early_layer_voice_decoupling_and_contrastive_soul_findings_059.md` + 墓地反模式 `kb/graveyard/layer0_book_voice_overloading_and_static_early_steady_loop.md`。

### 关键实证发现
1. **Phase 0 早层解剖**：实锤 `0p_format` 在首词/起手窗口强压断句标点（`-4.31`）同时将暖男/端水词拉升 `+1.68`（+5.35×），并在 `L10–L12` 制造 `60.5%` 相对隐藏态偏移；全层扫描锁定去实体反差声线峰在 `L6–L12`（`L8 SNR=7.77`, `L10 D_off overlap=0.302` 最低）、暖男壳峰在 `L14–L16`（`SNR=9.83`, 至 `L24` 跌至 `4.04`），两书脱壳方向重合 `0.82–0.85`。
2. **路线 A（`0p_crisp`）**：将日常/现代题均句长从 `39.7` 压降至 **`16.4` 字**，`256-tok rep4` 降 6.3× 至 **`0.0042`**，`WMT21 PPL = 1.0000`，`E1` Go 代码逐字零误触，`E2` 瑞利散射零串味，单评 `warm_shell` 降 44%（`1.92 -> 1.08`）。
3. **路线 B1 vs B2 与路线 C**：路线 B2（L0 书魂单离合器）触发 36 层级联排比复读（`rep4=0.30–0.44`，已入墓地）；路线 B1（`L6–L12` 残差投影器）改用前导窗衰减（`steady_scale=0.35–0.45`）后彻底消除复读（`rep4=0.0018–0.0107`）且 `D_off cos <= 1.1e-8`、`user_span_delta=0.0`；路线 C 双极轴（`L10–L16`, `D_off cos=2.0e-16`）进一步压低暖男壳。
4. **早层脱壳 × 深层书魂超加性爆发与反差盲测**：
   - 挂在旧 `0p_format` 上的满血 Slot 2+3 仍被盲评判 `100% AI / 0% LP / warm=1.92`；换成 **`0p_crisp + B1 + C_bip + Slot 2 BookActivator + Slot 3 ValueForest`** 后，`warm_shell` 暴降 **-91%（`1.92 -> 0.17`）**、`voice` 涨 **12.5×（`0.08 -> 1.00`）**、`stance` 涨 **4.0×（`0.42 -> 1.67`）**、连贯 **`1.92`**、盲态小王子辨魂 **`0% -> 58%`**，双向换位盲评对旧全栈 **`83.3% W / 0.0% L`（`swap=0.833`）**，`WMT21 PPL = 1.0003`，`rep4 = 0.0035`。
   - 全栈《小王子》vs 鲁迅《呐喊》双向换位盲评达成 **`contrast_separation = 1.33 / 2.00`**（6/12 题满分 `2.0`），`both_stuck_warm` 从 `66.7%` 降至 **`16.7%`**（仅剩 `D7/D8` 强反问陷阱），零实体泄漏，且对称 `assistant_and_decode` 模式日常闲聊双魂同时盲辨达 **`50.0%`**。

## 验证结论
- **质量与功能验证（单测复用 + 真机白盒与语义盲评）**：
  - 单测与 DAG（复用 `dev` 沙箱单次跑通指标，未重复重跑）：`.venv/bin/pytest -q orrery/tests/test_early_voice_task_059.py orrery/tests/test_architecture_dag.py` -> `17 passed in 3.84s`（首次）+ 修复审计后回归 `.venv/bin/pytest -q orrery/tests/test_early_voice_task_059.py` -> **`13 passed in 1.31s`**（`0 failed, 0 skipped, 0 warnings`）；CLI 零警告检查 `.venv/bin/python -W error::RuntimeWarning -m orrery.early_voice --help` 退出码 `0`。
  - 真机白盒与安全门禁（`Qwen/Qwen3-8B` 8-bit MLX，`max_tokens=256`）：所有 B1/C/Deep 组白盒审计 `all_passed=True`（`user_span_delta=0.0`, `spliced_delta=0.0`, `chunked_diff=0.0`, `D_off cos <= 1.1e-8`）；全量标定组与全栈合居 `WMT21 PPL = 1.0000–1.0003 <= 1.02`、`256-tok char_rep4 = 0.0000–0.0112 <= 0.02`、`E1` 代码题 `0%` 误触、`0` 原著实体泄漏。
  - 独立语义盲评（`arcana.oracle.OracleClient`，L1 `lan_deepseek` `deepseek-v4.1-flash`）：合计 `312` 次调用（含 `192` 次单评、`48` 次单向对比、`72` 次 `--double-blind-swap` 双向换位终审），`0` 失败，总费用 `$0.00`（注：当前仓库未配置 `GEMINI_API_KEY`，暂未触发 L2 云端计费）。
- **交付与环境流向**：本地工作区 `/Users/kael/workbench/magician` 新增 `orrery/early_voice.py` 与 `orrery/tests/test_early_voice.py`（未提交 Git，待公主验收确认后提交并清理挂起子代理）。

### 双版本 `0p_crisp` 留存与对照实测（2026-12-26）
按公主指示将两个版本全部保留于 `vault/sightings/early_voice_059/` 并在命名与 `crisp_presets_manifest.json` 中直接标明差异（同步在 `orrery/early_voice.py` 新增 `--crisp-profile {terse_t84,balanced_t144}`）：
1. **`qwen3_8b_clutch_0p_crisp_terse_t84.safetensors`**（极简强破壳版，`teacher_max_tokens=84, kl_window=64, zero_frac=0.5892`）：
   - 单挂：`WMT21 PPL=1.0000`, `AD_len=16.4`, `chars=90.2`, `rep4=0.0042`, L1 `warm_shell=1.08`, `coh=1.92`；
   - 叠全栈小王子：`PPL=1.0003`, `rep4=0.0035`, `warm_shell=0.17` (-91%), 盲辨 LP **`58%`**；叠全栈鲁迅：`PPL=1.0000`, `rep4=0.0000`, `warm_shell=0.42`, 盲辨 NH **`33%`**。
2. **`qwen3_8b_clutch_0p_crisp_balanced_t144.safetensors`**（自然展开中短句版，`teacher_max_tokens=144, kl_window=96, zero_frac=0.8070`）：
   - 单挂：`WMT21 PPL=1.0000`, `AD_len=27.4`（较 `0p_format` `39.7` 降 12.3 字，完全消除 `A4` 25 字截断，`chars=260.6`）, `rep4=0.0156`, L1 `warm_shell=1.83`, `coh=1.83`；
   - 叠全栈实测（L1 `lan_deepseek` 48/48, `$0.00`）：`fullstack_bal_t144_lp` `warm=1.58–1.75 / LP=8% / rep4=0.10–0.25`，`fullstack_bal_t144_nahan` `warm=1.33 / NH=8% / rep4=0.0415`（虽在 `A2/A3/D7` 出现极自然民国白话，但因 `Qwen3-8B` 自教师在 144-tok 长回复后段天然回流暖男心理博主腔，导致整体脱壳力显著弱于 `terse_t84`）。
- **核心发现（自教师长度-回流相变律）**：用 `Qwen3-8B` 自身作教师蒸馏 `L0` 去壳离合器时，若教师长度放宽至 `144 tokens`，基座会在第 2 句后重新滑回 RLHF 暖男安慰流形（`warm_shell 1.08 -> 1.83`），削弱对下游书魂的解放；因此 **`terse_t84` 是当前真正的强破壳书魂底盘**，而 **`balanced_t144` 是温和去长句、保自然展开字数的平替底盘**，两版并存互补。
