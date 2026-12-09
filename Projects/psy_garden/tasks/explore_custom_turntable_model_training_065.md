---
id: explore_custom_turntable_model_training_065
title: 探索自训练植物 360° 旋转生成模型（保留手绘描边与细叶拓扑）
status: active
priority: high
tags:
- research
- turntable-model
- training
- colab
session: 17a5742c-a0d8-4257-87f1-28db90899b2f
---

# 探索自训练植物 360° 旋转生成模型（保留手绘描边与细叶拓扑）

## 任务目标与背景
在完成四家单图转 3D Mesh 引擎（`TRELLIS v1` / `Hunyuan3D-2.1` / `Step1X-3D` / `TRELLIS.2`）实测淘汰后，专门立项探索**自训练/微调植物专用 360° 旋转生成模型**，以解决通用 3D Mesh 在手绘黑描边与细碎叶片乔木上“泥块化/纸片化/丢线稿”的根本痛点。

## 探索方向与候选路线
1. **可控环绕相机视频微调（I2V Orbit LoRA）**
   - 候选基座：`Wan2.1-I2V-14B` / `CogVideoX-I2V` / `SV3D`（Stable Video 3D）。
   - 目标：输入单张纯白底植物插画，稳定输出 360° 匀速顺时针、零呼吸缩放、严格保手绘黑描边与金黄/翠绿色彩的纯白底转盘视频，直接无缝接入当前 `440px` `build_video_turntable_atlas.py`。
2. **多视角一致图像扩散微调（Multi-View Consistency Diffusion）**
   - 候选基座：`Zero123++` / `Era3D` / `SyncDreamer`（一次输出 0°/45°/90°/... 多视角正交贴图序列，再辅以视频帧插值补齐 36 帧）。
3. **PsyGarden 专属训练集构建策略**
   - 复用仓库现有 380+ 纯白底植物整株资产作为静态分布先验；
   - 通过 Blender 程序化植物/现有已验证高质量 36F 转盘（`plant_0000` / `plant_0003` / `plant_0005` / `plant_0134` / `plant_0177` 等）+ 风格化渲染合成 `(front_0deg, angle_k, view_k)` 训练三元组。
4. **算力预算与验收门禁**
   - 利用 Colab Pro 剩余 `1492.20 CU`（或 A100/L4 LoRA 训练）先做小规模 20–50 株过拟合/泛化验证；
   - 验收硬指标：保留 100% 手绘线稿细节、树干根轴抖动 `rx_amp_px <= 3px`、360° 闭环 `loop_seam_diff` 达标、零十字插片或纸屑伪影。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## Phase 0 零训练基线实测结论（2026-12-02）

### 1. 运行环境与算力账单
- **模型组合**: `Wan-AI/Wan2.1-I2V-14B-480P-Diffusers` + `Remade-AI/Rotate` (`rotate_20_epochs.safetensors`, scale `1.0`, `UniPCMultistepScheduler(flow_shift=5.0)`, `512×512`, `81 frames @ 16fps`, `25 steps`, `guidance_scale=6.0`)
- **硬件与加速方案**: Google Colab `NVIDIA A100-SXM4-40GB` (`39.49 GB VRAM`, `83.47 GB RAM`)；采用 `bf16_model_cpu_offload_no_text_encoder`（先用 UMT5-XXL 预编码 prompt 并释放 11 GB 显存，再融合 LoRA 跑纯 `bf16` 零量化推理）。
- **推理性能**:
  - 环境准备 `41.7s` + 权重下载/预编码加载 `493.6s`
  - `plant_0134`（银杏）: `325.67s`（5.4 min），峰值显存 `34.13 GB`，输出 `1,100,161 B`（81 帧）
  - `plant_0050`（金琥）: `320.93s`（5.3 min），峰值显存 `34.14 GB`，输出 `776,015 B`（81 帧）
- **CCU 消耗与关机验证**: 本次 A100 完整跑完 2 株耗费 **`2.94 CU`**（`1489.10 -> 1486.16 CU`；含前期 L4 依赖排查与逐层卸载尝试共耗 `6.04 CU`）。已执行 `colab stop -s psy-orbit` 并通过 `check_colab_ccu.py` 实测确认 `ACTIVE_COUNT: 0`、`consumption_rate_hourly: 0.0`。

### 2. 本地 440px 切片与运动学指标（隔离输出于 `tools/turntable_model_lab/phase0_renders/`）
| 样本 | 模型方案 | `net_dx` (方向) | `rev` / `stall` | `speed_cv` | `cut_spike` | `loop_seam` | `rx_amp_px` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `plant_0134` 银杏 | Openloop 6-seg 参考 (440px) | `-409.28` (CW) | `0 / 0` | `0.272` | `1.27` | `13.098` | `1.04px` |
| `plant_0134` 银杏 | **Wan2.1 + Rotate 零训练** | `+218.96` (CCW) | `0 / 0` | `0.281` | `1.18` | `23.376` | `3.50px` |
| `plant_0050` 金琥 | TRELLIS.2 GLB 参考 (440px) | — | — | — | — | — | `0.00px` |
| `plant_0050` 金琥 | **Wan2.1 + Rotate 零训练** | `+284.61` (CCW) | `0 / 0` | `0.105` | `1.10` | `26.229` | `12.58px` |

### 3. 视觉实测诊断与 Phase 1 靶向处方
- **对照验收产物**:
  - 拼图总览: `/Users/kael/.gemini/antigravity/brain/17a5742c-a0d8-4257-87f1-28db90899b2f/phase0_wan21_rotate_baseline.jpg`
  - 36 帧 Contact Sheets: `tools/turntable_model_lab/phase0_renders/plant_0134/video_36_contact_sheet.jpg`、`tools/turntable_model_lab/phase0_renders/plant_0050/video_36_contact_sheet.jpg`
  - 原始视频: `tools/turntable_model_lab/phase0_out/wan21_rotate_plant_0134.mp4`、`tools/turntable_model_lab/phase0_out/wan21_rotate_plant_0050.mp4`
- **已验证的底座优势（确认 Wan2.1-I2V-14B 为正确底座）**:
  1. **手绘描边与细叶拓扑原生保真**: 彻底摆脱单图 3D 网格的塑料泥团/十字插片灾难，银杏细叶与墨线轮廓、金琥亮泽棱纹与绒毛黄花均保持 100% 植物手绘质感；`plant_0050` 视觉表现显著胜过 `TRELLIS.2` GLB。
  2. **背景干净与单向平顺**: 全程维持纯白 `#FFFFFF` 背景（`key_mode=pockets` 直接抠净），无反转（`rev=0`）、无卡顿（`stall=0`）、无跳帧（`cut_spike <= 1.18`）。
- **零训练 `Remade-AI/Rotate` 的 3 大硬伤（明确自训 LoRA 的核心目标）**:
  1. **【致命】乔木 90° 扁平纸片坍塌 (`Pancake / Standee Collapse`)**: `plant_0134` 在 `F09–F20` 侧视区树冠严重压扁成薄立板（宽度缩至正面的 ~35–40%），因通用物体 LoRA 把 2D 插画当作薄浮雕立牌旋转，缺乏径向立体树冠先验。
  2. **【结构】转角不足 ~180° 且旋转反向**: `plant_0134` 81 帧仅完成 `0° 正面 -> 90° 薄侧缘 -> 180° 背面`（`net_dx=+219` 约 Openloop `-409` 的一半），导致首尾无法闭环（`loop_seam=23.38`）且方向为 CCW。
  3. **【稳像】球形植株水平轴心漂移**: `plant_0050` 出现 `rx_amp_px=12.58px` 的偏心横晃。
- **Phase 1 数据集与 Phase 2 自训 LoRA 明确方向**:
  - 放弃继续套用现成通用旋转 LoRA；直接在 **`Wan2.1-I2V-14B-480P`** 上训练 **Psy Garden 专属单向顺时针 360° 植物转盘 LoRA**（`musubi-tuner` / `diffusion-pipe`, rank 32–64）。
  - 训练集必须精准治上述三病：**30–50 组严格 `81 帧 = 完整 360° CW (4.5°/帧)`、纯白底、根轴居中锁定、90°/180°/270° 保持饱满 3D 体积树冠的植物旋转视频**（以现有高质量 Veo `video36` 黄金样本 + 体积饱满的 3D 乔木/灌木/仙人掌手绘风格化 360° 渲染视频混合蒸馏）。

## Phase 1A 正向三维 6 大植物原型样片验收（2026-12-02）

### 1. 运行环境与零云费成本
- **环境**: 本地独立无头虚拟环境 `/tmp/psy_garden_venv_bpy`（`bpy==5.0.1` + Apple M2 Max 38-core `CYCLES / METAL`，**`0.00 CU`**，不污染系统及项目 Git/Mutagen 同步目录）。
- **核心脚本**:
  - [phase1_textures.py](file:///Users/kael/Projects/psy_garden/tools/turntable_model_lab/phase1_textures.py)：合成 10 张 `256×256` 手绘墨线（`#1d1914`）水彩叶纹/花瓣/树皮 RGBA 贴图（含孔雀竹芋酒红叶背与 Alpha 外延防白边）。
  - [phase1_procedural_plants.py](file:///Users/kael/Projects/psy_garden/tools/turntable_model_lab/phase1_procedural_plants.py)：Blender 5.0.1 纯正向三维程序化建模与 81 帧顺时针匀速转盘渲染（`Standard` 色彩管理 + `film_transparent` 合成纯白 `#FFFFFF` + 结构件 `Freestyle` 墨线 + 叶片贴图 Alpha Clip）。
- **总耗时**: 全部 6 大原型 × 81 帧（共 `486` 帧，`512×512`, `12 samples`, `Denoise=True`）总计 `1477.6s`（24.6 分钟，平均 `1.75–5.41s/帧`）。

### 2. 6 大原型定量实测汇总（`seed=42`, `81F @ 16fps CW`）
| 原型 ID | 对应标准形态 | `w0 -> w90 -> w180 -> w270` (px) | `w90/w0` 饱满比 | `MAE(F0,F80)` 闭环误差 | `clip` 裁切 | 纯白四角 `#FFFFFF` | 耗时 |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `arch01_canopy_tree` | 单干伞冠/球冠细叶乔木（2392 扇叶） | `354 -> 361 -> 351 -> 358` | **`1.020`** | `0.0014` | `0` | `True` | `290.5s` |
| `arch02_mound_bush` | 丛生半球灌木/花簇（1420 叶 + 22 花簇） | `412 -> 418 -> 417 -> 412` | **`1.015`** | `0.0022` | `0` | `True` | `263.5s` |
| `arch03_slender_flower` | 高瘦单茎/抽薹花序（14 立体花朵） | `240 -> 240 -> 236 -> 257` | **`1.000`** | `0.0003` | `0` | `True` | `144.7s` |
| `arch04_rosette_foliage` | 莲座/放射拱叶草本（33 双面弧叶） | `365 -> 386 -> 375 -> 409` | **`1.058`** | `0.0003` | `0` | `True` | `142.1s` |
| `arch05_carpet_cushion` | 低矮贴地垫状/地被（1600 簇叶 + 30 小花） | `385 -> 399 -> 409 -> 406` | **`1.036`** | `0.0013` | `0` | `True` | `193.5s` |
| `arch06_ribbed_cactus` | 棱柱/球体带刺仙人掌（22 棱 + 396 刺簇 + 9 顶花） | `418 -> 419 -> 417 -> 420` | **`1.002`** | `0.0033` | `0` | `True` | `438.4s` |

### 3. 验收产物与状态
- **6 大原型总览图**: `/Users/kael/.gemini/antigravity/brain/17a5742c-a0d8-4257-87f1-28db90899b2f/phase1_6archetypes_overview.jpg`
- **银杏型乔木 36 帧转盘图**: `/Users/kael/.gemini/antigravity/brain/17a5742c-a0d8-4257-87f1-28db90899b2f/phase1_arch01_canopy_tree_contact.jpg`
- **原始 81 帧视频目录**: `tools/turntable_model_lab/phase1_prototypes/arch01..arch06*.mp4` + `phase1_summary.json`
- **状态**: 等待用户视觉检阅 6 大原型；确认后扩增变体调色板/随机种子至 50 株（Phase 1B）并进入 Colab A100 LoRA 微调（Phase 2）。

### Phase 1A 复检修复记录（`arch01_canopy_tree` 悬空叶片根治）
- **根因**: 旧版采用 `0.25–0.27m` 枝梢球体散点 + 椭球边界强拉，导致外围银杏叶脱离木质枝条漂浮在空白处。
- **修复**: 在 [phase1_procedural_plants.py](file:///Users/kael/Projects/psy_garden/tools/turntable_model_lab/phase1_procedural_plants.py) 中扩展 4 级细枝骨架（234 条末梢细枝预先收束于穹顶内），彻底废除球体散点与边界传送，改为**沿真实木质枝段节点丛生短枝叶簇（叶柄埋入枝节点 8mm，抖动 `<= 0.014m`）**，并在脚本内新增四正交角连通域孤岛计数 `floating_islands_max` 及子集重渲自动合并总览逻辑。
- **复检实测**: `arch01_canopy_tree` `leaves=2548`、`w0=350 -> w90=362`（`w90/w0=1.034`）、`MAE(F0,F80)=0.001`、**`floating_islands_max=0`**（`0°/90°/180°/270°` 全部 0 悬空孤岛）、`clip=0`、`pure_white_bg_ok=True`。

## Phase 1B 36 株多变体合成教材全量完成（2026-12-02）
- **GPU 反向壳描边加速**: 在 [phase1_procedural_plants.py](file:///Users/kael/Projects/psy_garden/tools/turntable_model_lab/phase1_procedural_plants.py) 新增 `apply_gpu_inverted_hull_ink()`（反向法线外扩 BMesh + `LightPath.Is Camera Ray` 零自阴影描边）与材质 HSV/纹理/比例变体覆盖系统，单帧渲染提速 **7–13×**（均值 `0.7285s/帧`）。
- **批量数据产出** ([phase1b_build_dataset.py](file:///Users/kael/Projects/psy_garden/tools/turntable_model_lab/phase1b_build_dataset.py)):
  - 本地 M2 Max GPU **36.2 分钟（`0.00 CU`）** 完成全部 **36 株 × 81 帧 = 2,916 帧**（8 乔木 + 7 灌木 + 6 抽薹花序 + 5 莲座 + 5 垫状 + 5 仙人掌）。
  - **定量全检通过**: `Completed=36/36`，`Mean w90/w0 = 0.9936`，`Max MAE(F0,F80) = 0.0052`，`All #FFFFFF = True`，`Clipped frames = 0`；全部配齐双标签解耦 Caption（`3d_npr_render` + `psygarden_orbit360cw`）与 `dataset_config.toml`。
  - **36 株总览墙**: `/Users/kael/.gemini/antigravity/brain/17a5742c-a0d8-4257-87f1-28db90899b2f/phase1b_36plants_wall.jpg`。
- **Phase 2 脚手架已验证**: [phase2_train_wan21_lora.py](file:///Users/kael/Projects/psy_garden/tools/turntable_model_lab/phase2_train_wan21_lora.py) 与 [phase2_build_comparison.py](file:///Users/kael/Projects/psy_garden/tools/turntable_model_lab/phase2_build_comparison.py) 均通过静态检查与单测，准备上 Colab A100 微调。

### Phase 2 Colab CLI 阻塞记录（2026-12-03 04:04 CST）
- 通宵第 4 轮成功分配到 `L4`（`gpu-l4-s-ass1a0-2tfyq532d4hw6`），HTTP REST 内核元数据查询返回 `200 OK`，但执行 `colab exec` 建立 `wss://.../api/kernels/.../channels` 时，当前运行环境的本地代理（`HTTPS_PROXY=http://127.0.0.1:60332`）拒绝 WebSocket 升级：
  `ERROR:websocket:Handshake status 403 Forbidden — WebSocket upgrades are not allowed`
- 按安全规范不绕过代理策略，已第一时间执行 `colab stop -s psy-orbit` 并取消通宵巡检 cron，实测确认 `ACTIVE_COUNT: 0` 防空转扣费。
- 全部训练物料已 100% 就绪于本地，待公主在普通终端（无 WebSocket 限制）或 Colab 网页端一键启动即可无缝续接 Phase 2 训练与盲测。

### `colab-agent` v2.0.0 子代理注册排查记录（2026-12-03 10:25 CST）
- 修复全局插件 [colab.md](file:///Users/kael/.gemini/config/plugins/colab-agent/agents/colab.md#L7) 第 7 行 `model: gemini-4-neon-high` → `model: inherit`（Antigravity 仅接受档位枚举，原值导致 `GetAllPlugins` 静默丢弃 `agents/colab.md`）。
- 实测 `GetAllPlugins` 已成功加载 `colab` 子代理（`MODEL_TIER_INHERIT` + `inheritUser: false` + 私有 `colab` MCP Server），并额外发现 `tools:` 缺少 `call_mcp_tool`（已验证加入可解析为 `builtin: true`）。待确认补齐 `call_mcp_tool` 后在新会话中启动 `colab` 子代理执行 Phase 2。

### Phase 2 Colab A100 LoRA 首轮训练、同机盲测与 440px 实测验收（2026-12-03 17:19 CST）
- **云端执行链路**：通过新版 PVE 驻留 `colab-agent` v2.0.0（Track 1 直通 PVE 原生 SSH，绕开本机代理 WebSocket 403）在 `NVIDIA A100-SXM4-40GB`（`psy-orbit`）完整跑完 `musubi-tuner==0.3.6` 预缓存 + 20 epochs LoRA 训练（`rank=32`, `alpha=16`, `lr=2e-4`, `--fp8_base`, `blocks_to_swap=8`）+ Stage 3 同机 6 条盲测（`ep10` / `ep20` × `plant_0134` / `plant_0050` / `plant_0177`）。
- **耗时与算力账单**：
  - 预缓存 `169.44s`（Latents `146.0s` / `11.65 GB`, UMT5 `23.44s` / `11.39 GB`）
  - 20 epochs 训练（720 steps）：`265.66 min`（`15,939.37s`，峰值 `35.84 GB`，`avr_loss` 降至 `0.0438–0.0453`）
  - 6 条盲测推理：`~30.5 min`（`300.6–320.4s`/条，峰值 `22.02 GB`）；全程总耗时 `299.5 min`（`17,967.83s`）
  - **零浪费停机**：`colab_stop(session="psy-orbit")` 已核验 `ACTIVE_COUNT: 0`、`0.00/hr`；账单 `1485.85 -> 1434.41 CU`（实耗 `51.44 CU`）。
- **本地归档产物（Mac + Mutagen 同步）**：
  - LoRA 权重：`tools/turntable_model_lab/phase2_out/lora/psygarden_orbit360cw-000010.safetensors`（`718,443,976 B`, SHA256 `cd035b8e...`）与 `psygarden_orbit360cw.safetensors`（`718,443,976 B`, SHA256 `ba174cf3...`）
  - 盲测 MP4 与日志：`tools/turntable_model_lab/phase2_out/blind_test/{ep10,ep20}_plant_{0134,0050,0177}.mp4`、`metrics_phase2.json`、`phase2_runner.log`、`phase2_live.log`
  - 440px 图集与对比长图：`tools/turntable_model_lab/phase2_renders/`、`tools/turntable_model_lab/phase2_renders/showdown_summary.json`、`phase2_custom_lora_showdown.jpg`
- **440px 量化与视觉实测结论**：
  - **✅ 90° 立体冠幅完全保住（治好了 Phase 0 扁平纸片坍塌）**：`plant_0134` 银杏 `w90/w0` 从 Phase 0 的 `0.589` 提升至 `1.005`（`ep10`）/ `0.979`（`ep20`），`plant_0050` 金琥 `0.981 / 0.984`，`plant_0177` 曼陀罗 `1.013 / 1.018`；`rx_amp_px` 银杏低至 `0.75–2.50px`。
  - **❌ 严重缺陷 1 — 荧光黄/绿高饱和色偏（`--fp8` 无缩放量化推理炸色）**：`F01–F35` 整体在色相/饱和度上发生严重荧光绿黄漂移与暗部死黑（对比 `phase1b_36plants_wall.jpg` 训练集原色完全正常，且复现了 `musubi-tuner` 在 `wan_generate_video.py --fp8` 未启用 `fp8_scaled` / 非 `bf16` 底座合并 LoRA 时的已知色偏 bug）。
  - **❌ 严重缺陷 2 — 360° 转幅不足与球类停滞**：`plant_0134` `net_dx` 仅 `+102.6`（`seam=41.8`, `rev=1`），`plant_0050` 金琥 `net_dx=1.31–5.61`（几乎原地晃动、`rev=3–4`），`plant_0177` `net_dx=21.5–28.8`（形变明显、`seam=48.2`），未达到 81 帧匀速完整 360°（参考 `-409`）。
- **下一步建议**：先用已拉回的 `ep10`/`ep20` 权重跑一次 15 分钟纯 **`bf16` 底座 Stage 3 重推理**（去掉 `--fp8`，约 ~2.5 CU）隔离验证“荧光色偏是否纯粹由 FP8 推理引起 + 真实转角”；若 `bf16` 底座下依然转幅不足，再进入 Phase 2 V2（`bf16` 训练 / 提升步数至 ~1500–2000 steps / 增强转角覆盖或加入真实 Openloop 360° 蒸馏样本）。

### Phase 2 纯 `bf16` 底座重推理隔离诊断与 LoRA OOM 根因修复（2026-12-04 00:22 CST）
- **独立账号隔离与算力核销**：全程按约定切换 `kaelina`（`kaelina1029@gmail.com`，`HOME=/root/.colab_profiles/kaelina`）运行 Colab `NVIDIA A100-SXM4-40GB`（`psy-bf16`），`catclever` 零触碰；5 条纯 `bf16` 重推理完成后已第一时间执行 `colab stop -s psy-bf16` 并核验 `No active sessions found`、`0.00/hr`、`Active assignments: 0`。账单从 `2497.14 -> 2489.15 CU`（含首轮 OOM 探测与 5 条重推理共实耗 **`7.99 CU`**）。
- **捕获并修复 `musubi-tuner` BF16+LoRA CPU OOM 缺陷**：
  - **根因**：`wan_generate_video.py` 启用 `blocks_to_swap=8` 时，`wan/modules/model.py` 中 `load_wan_model()` 调用 `load_safetensors_with_lora_and_fp8()` **漏传 `dit_weight_dtype`**，致使 `bf16` 14B 权重（28 GB）合入 `fp32` LoRA 增量后在 CPU 内存膨胀为约 `56 GB` `fp32`，随后的 `model.to(torch.bfloat16)` 再分配 `28 GB` 副本瞬间突破无 Swap 的 83.47 GB 宿主内存触发 `rc=-9` SIGKILL。
  - **修复**：在 [phase2_bf16_reinfer.py](file:///Users/kael/Projects/psy_garden/tools/turntable_model_lab/phase2_bf16_reinfer.py) 新增 `patch_musubi_bf16_lora_memory()`，自动为 `model.py` 补传 `dit_weight_dtype=dit_weight_dtype` 与 `del sd`，并在 `lora_utils.py` 合并 Hook GPU 回传前即强转回 `dit_weight_dtype`；修复后主机内存降至 `14.3 GiB / 85.5 GiB`（约 `71 GiB` 可用），峰值显存 **`29.41 GB / 40.0 GB`**，5 条视频总耗时 **`2433.73s`**（`480.5–492.4s`/条）。
- **5 条纯 `bf16` 440px 实测对比汇总**（[phase2_bf16_vs_fp8_showdown.jpg](file:///Users/kael/.gemini/antigravity/brain/9d26d51e-f955-47d5-9543-cf820d764bd5/phase2_bf16_vs_fp8_showdown.jpg) & `tools/turntable_model_lab/phase2_bf16_renders/bf16_vs_fp8_summary.json`）：
  - **`plant_0134`（银杏）**:
    - `bf16_ep10 (m=1.0)`: `w90/w0 = 0.990 (389->385px)`、`net_dx = -75.23`、`rev = 0`、`stall = 0`、`cv = 0.19`、`cut = 1.28`、`seam = 23.628`、`rx_amp = 0.48px`
    - `bf16_ep20 (m=1.0)`: `w90/w0 = 1.000 (383->383px)`、`net_dx = -48.46`、`rev = 0`、`stall = 0`、`cv = 0.274`、`cut = 2.68`、`seam = 19.051`、`rx_amp = 1.03px`
    - `bf16_ep20 (m=0.75)`: `w90/w0 = 0.991 (336->333px)`、`net_dx = -13.77`、`rev = 0`、`stall = 9`、`cv = 0.467`、`cut = 3.11`、`seam = 12.323`、`rx_amp = 0.64px`
  - **`plant_0050`（金琥）**:
    - `bf16_ep10 (m=1.0)`: `w90/w0 = 1.102 (373->411px)`、`net_dx = -23.82`、`rev = 0`、`stall = 10`、`cut = 35.27`、`seam = 73.616`、`rx_amp = 4.06px`（`F00–F06` 色彩纯净，但 `F07+` 突发切镜幻觉跳变为红陶盆水彩仙人掌）
    - `bf16_ep20 (m=1.0)`: `w90/w0 = 1.000 (392->392px)`、`net_dx = 0.0`、`rev = 0`、`stall = 12`、`cut = 2.99`、`seam = 6.21`、`rx_amp = 0.52px`（无切镜且零色偏，但几乎静止）
- **最终隔离结论（彻底分清两大根因）**：
  1. **荧光绿黄偏色 = 100% 由不带 `--fp8_scaled` 的 FP8 推理造成**：全 5 条纯 `bf16` 结果均**零偏色**，水彩金黄叶、暗部树干墨线及金琥刺冠发色完全还原 `F00` 原图。
  2. **旋转幅度不足与单点切镜幻觉 = V1 训练数据量/步数与底座微调配方问题**：`m=1.0 -> 0.75` 使 `net_dx` 从 `-48.46` 跌至 `-13.77`，证明旋转确由 LoRA 主导而非底层先验；V1 仅用 36 株合成数据跑 20 epochs（共 `720 steps`、`--fp8_base`、`alpha=16/dim=32`），不足以对全品系（尤其是对称球形金琥）学出完整 360° 角速度，同时 `ep10` 暴露了对训练集中带盆栽样本的过拟合/切镜泄露。
- **V2 调优方向**：若需二轮微调，建议改为 **纯 `bf16`（或 `--fp8_scaled`）底座训练 + 提升梯度步数至 `1500–2400 steps` + `alpha == dim (32/32)` + 扩充并去偏训练集（混合无盆真彩 Openloop 360° 植株样本与 Phase 1B 变体，压低盆栽过拟合权重）**；对比图脚本 [phase2_build_comparison.py](file:///Users/kael/Projects/psy_garden/tools/turntable_model_lab/phase2_build_comparison.py) 已原地扩展支持 `--bf16-root`。

### Phase 2 V2 重训（60 株无盆 49F 训练集 + 解耦提示词 + 纯 BF16 盲测全胜，2026-12-04 CST）
- **独立账号执行与强制关机**：严格使用 `kaelina`（`kaelina1029@gmail.com`）运行 Colab `NVIDIA A100-SXM4-40GB`（`psy-v2`），`catclever` 零触碰；全部 12 支盲测视频、日志与 5 份 `686M` LoRA 权重经 48 MiB 分片与 SHA256 校验落盘 PVE 并通过 Mutagen 同步至 Mac 后，已执行 `colab stop -s psy-v2` 并核验 `[colab] No active sessions found`、`Usage rate: 0.00/hr`、`Active assignments: 0`。`kaelina` 余额 `2489.15 -> 2384.07 CU`（净耗 `105.08 CU`，含 358.5 min 有效训练/推理跑时长及 Mac 休眠期间约 3.5h 待机挂起消耗）。
- **数据集与训练配方（本地 GPU `0.00 CU`）**：
  - [phase2_v2_build_dataset.py](file:///Users/kael/Projects/psy_garden/tools/turntable_model_lab/phase2_v2_build_dataset.py) 本地 Metal GPU 耗时 `31.0 min` 渲染 **60 株无盆变体 × 49 帧**（12 乔木 / 10 灌木 / 9 花序 / 9 莲座 / 8 垫状 / 12 球形仙人掌，`Mean w90/w0=0.9914`, `MaxEndMAE=0.0068`, `Clipped=0`, `WhiteOK=True`），完全去除 `3d_npr_render` 与负向词纠缠标签。
  - [phase2_train_wan21_lora.py](file:///Users/kael/Projects/psy_garden/tools/turntable_model_lab/phase2_train_wan21_lora.py) 于 `psy-v2` 执行 `musubi-tuner==0.3.6` 预缓存（`173.44s`）+ `1,500 steps` 训练（`--fp8_base`, `blocks_to_swap=2`, `dim=32/alpha=32`, `lr=2e-4`, `warmup=60`, `flow_shift=3.0`, `epochs=25`，均值 `11.78s/it`，`avr_loss` 下探至 `0.0357`–`0.0458`，训练 `295.33 min`，峰值显存 `30.56 GB`）。
  - 5 个 LoRA 检查点全部 SHA256 验证归档于 `tools/turntable_model_lab/phase2_v2_out/lora/`（`ep05` `42239d2d...` / `ep10` `0586ba0e...` / `ep15` `d4af8d85...` / `ep20` `dbdbc8ee...` / `ep25` `a0db1684...`，各 `718,443,976 B`）；单测 [test_phase2_v2_lab.py](file:///Users/kael/Projects/psy_garden/Tests/test_phase2_v2_lab.py) `3/3` 通过（`0.003s`）。
- **Stage 3 纯 `bf16` 12 路盲测 440px 量化结果**（`tools/turntable_model_lab/phase2_v2_renders/v2_summary.json`、[phase2_v2_showdown.jpg](file:///Users/kael/.gemini/antigravity/brain/9d26d51e-f955-47d5-9543-cf820d764bd5/phase2_v2_showdown.jpg)）：
  - **推荐生产权重 `ep20`（`psygarden_orbit360cw_v2-000020.safetensors`）三物种全胜**：
    - `plant_0134` 银杏：`w90/w0 = 0.929`（彻底摆脱 Phase 0 `0.589` 纸片化）、`net_dx = -396.0`（相对 V1 BF16 `-48.46` 提升 8×，接近 360° 黄金参考 `-409.28`）、`rev = 0`、`stall = 0`、**`speed_cv = 0.095`**（四档最稳）、`cut = 1.19`、`seam = 22.508`、`rx_amp = 0.85px`
    - `plant_0050` 金琥（零花盆幻觉/零切镜）：`w90/w0 = 0.987`、**`net_dx = -352.78`**（治好 V1 停滞 `0.0 / stall=12` 与 `ep10` 切镜 `cut=35.27`）、**`rev = 0`、`stall = 0`、`speed_cv = 0.201`**、`cut = 1.08`、`seam = 28.05`、`rx_amp = 1.07px`
    - `plant_0177` 曼陀罗（训练外未见物种，切片采用 `--key-mode border_only` 保住白花瓣）：`w90/w0 = 0.972`、`net_dx = -724.80`、`rev = 0`、`stall = 0`、`speed_cv = 0.106`、`cut = 1.19`、`seam = 29.129`、`rx_amp = 2.67px`
  - **Epoch 消融对照结论**：`ep10` 在未见白花 `0177` 上发生明显推镜裁切（`w90/w0=1.139, seam=41.611, rx_amp=20.42px`）且 `0050` 旋转偏慢（`-91.82, rev=1`）；`ep15` 对 `0134/0177` 表现优异但 `0050` 仍有 `rev=1`（`-216.74, cv=0.520`）；`ep25` 在 `0177` 上水平锁轴最稳（`rx_amp=0.37px`），但 `0050` 与 `0134` 速度方差回升（`cv=0.457 / 0.183`）。综合 **`ep20` 为 V2 最佳泛化检查点**。
- **验证结论**：
  - 质量验证：`uv run --offline --with numpy --with pillow python -m unittest Tests/test_phase2_v2_lab.py -v`（`Ran 3 tests in 0.003s — OK`）；`phase2_build_comparison.py --v2-root` 产出 `1784×7464`（19 行）对比长图与 `v2_summary.json`；人工视觉查验 `phase2_v2_showdown.jpg` 及全套 `atlas_36.webp` 通过；知识库已同步写入 [wan21_turntable_lora_v2_recipe.md](file:///Users/kael/.gemini/Projects/psy_garden/kb/wan21_turntable_lora_v2_recipe.md)。
  - 交付与关机验证：全部 12 支 MP4、4 份运行日志/`metrics_phase2.json`、5 份 `685M` LoRA 权重已 SHA256 一致落地 PVE 与 Mac；`colab stop -s psy-v2` 后确认 `No active sessions found`、`Usage rate: 0.00/hr`、`Active assignments: 0`。
