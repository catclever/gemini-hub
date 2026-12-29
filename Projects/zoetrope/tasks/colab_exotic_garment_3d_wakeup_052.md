---
id: colab_exotic_garment_3d_wakeup_052
title: '舞台一键唤醒 Colab GPU 生成异形 3D 服装/配饰闭环（衔接 #051 轨 2）'
status: completed
priority: medium
tags:
- colab-gpu
- image-to-3d
- exotic-garment
- hunyuan3d
- live-2.0
session: conversation://9d735e0d-c8f1-486a-846e-5e8b10b7171d
---

# 舞台一键唤醒 Colab GPU 生成异形 3D 服装/配饰闭环（衔接 `#051` 轨 2）

## 任务目标与背景
在 `#051` 中，轨 2（`POST /api/garment-gen/exotic-glb`）已支持上传**本地已有的**异形 3D `.glb` 并自动执行 UV 重烘焙入库草稿；本任务进一步把前半段 **「从单张服装/配饰参考图直接唤醒 Colab GPU 生成 3D `.glb`」** 也自动化打通，实现从舞台点击到 3D 网格回传试穿的一键闭环（主要服务夸张蓬松礼裙撑、立体大蝴蝶结、异形帽饰、魔法法杖/道具等现有 29 个基础模板表达不了的单品）。

---

## 核心架构与流程设计

```text
舞台上传参考图 (可选正/侧/背多视图或白底抠图)
  → server.py 异步任务 /api/garment-gen/colab-3d/jobs
  → 本机/PVE 编排层唤醒 Colab GPU (遵循 colab-usage SOP，显式指定 colab_account)
  → GPU VM 运行 Hunyuan3D-2mv (首选) / TripoSR / TRELLIS 生成带贴图 .glb
  → 回传轻量 .glb 至本机临时目录，并立即 stop VM 验证 Usage rate: 0.00/hr
  → 自动衔接 #051 轨 2 process_exotic_glb_to_draft (exotic_track.py + uv_rebaker.py, CYCLES_METAL_DISABLE_BINARY_ARCHIVES=1)
  → bmesh remove_doubles 缝焊接 + 正背双栏可读 UV 重烘焙 + surface_map.py (glow_max=0)
  → 若为躯干/垂坠类异形服装：接入 #054 稳健权重迁移求解器与 #055/#057 三档物理归档 (A / A+ / B)
  → 以 is_draft=true 写入 #050 AssetStore → 舞台自动试穿 → 转正入库 / 丢弃清理
```

### 1. Colab GPU 推理工人（复用 `#036/#038` 与 `#010` 经验）
- **模型选型（可配置后端）**：
  - 默认首选 `Hunyuan3D-2mv`（分进程 Shape + Delight + Paint，参考 `#036` 在 Tesla T4 16GB 下峰值 `7.80 GB` / `~0.84 CU`）；
  - 可选轻量快速档 `TripoSR`（参考 `#010` L4 实测基准）；
- **强制遵循 `colab-usage` 防驱逐与计费护栏**：
  - PVE 托管运行（`/usr/local/bin/colab-as <account>` + `/root/colab_staging/_tasks/<task_id>/`），免疫 Mac 休眠；
  - 严禁在 Colab GPU VM 内安装/运行 `rclone` 二进制（改用纯 Python Google Drive REST API v3 或小文件直传）；
  - `new -> status -> sleep 10 -> exec --timeout 0 -f` 前台阻塞执行 + `REQUEST_TIMEOUT=60` 抗虚假 WS 断连；
  - **强制回收铁律**：无论成功、失败或用户取消，必须在 `finally` 分支执行 `colab-as <account> stop -s <session>` 并核验 `Usage rate: 0.00/hr` / `Active assignments: 0`。

### 2. 服务端编排与 API（扩展 `pipeline/garment_gen.py` + `server.py`）
- 新增可插拔 3D 云端后端 `Colab3DJobBridge`（与现有 `GarmentGenJobManager` 状态机复用，新增 `provisioning_gpu` / `generating_3d` / `downloading_glb` / `rebaking_uv` / `stopping_gpu` 阶段进度与 CU 消耗预估）。
- 新增路由：
  - `GET /api/garment-gen/colab-3d/status`：检查 PVE/Colab 账号可用性与默认模型（严禁返回任何密钥/OAuth token）。
  - `POST /api/garment-gen/colab-3d/jobs`：接收参考图（及可选多视图）、目标槽位（`headwear` / `outerwear` / `hair_ornament` / `face_acc` / `prop` 等）、`character`、`model_backend`、`colab_account`（显式隔离），返回 `job_id`。
  - `POST /api/garment-gen/colab-3d/jobs/<job_id>/cancel`：中断远程任务并触发 GPU 强制停机回收。
- 回传 `.glb` 后**零重复造轮子**，直接调用 `#051` 的 `process_exotic_glb_to_draft()`（必开 `CYCLES_METAL_DISABLE_BINARY_ARCHIVES=1`）。
- **权重与物理分流对齐（`#054–#057` 规范）**：
  - 刚性单骨饰品/道具（`headwear` / `hair_ornament` / `face_acc` / `prop`）保持严格单骨绑定；
  - 若未来扩展至柔性异形外衣/大裙摆，绑骨须直接复用 `#054` `parts/build_parts.py:robust_transfer_weights_with_inpainting`（重心照抄 + 显式骨组白名单 + 拉普拉斯热扩散补全，严禁走旧 k-NN 补丁），并按 `#055/#057` 规范显式声明归属物理档位（A 档纯 DQS / A+ 档微摆 / B 档受限实网格 XPBD + 肢体顶起）。

### 3. 舞台前端 UI（升级 `#051` 折叠区 `#garment-gen-exotic-details`）
- 在现有「🧊 进阶路线 2 · 导入异形 3D `.glb`」面板中增加切换项：
  - **模式 A（已有）**：上传本地 `.glb`；
  - **模式 B（本任务新增）**：上传参考图 → 选择 Colab 账号与 3D 模型（`Hunyuan3D-2mv` / `TripoSR`）→ **「☁️ 唤醒 Colab 生成 3D」**（弹出显式 CU 消耗提示确认后启动）；
- 复用 `#051` 进度条与草稿试穿条（额外展示 GPU 状态、耗时与回收状态 `0.00/hr` 绿色确认徽章）。

---

## 前置依赖与参考规范
- **前置依赖**：`#010`（`exotic_track.py` / `uv_rebaker.py`）、`#036/#038`（Hunyuan3D-2mv Colab 管线）、`#050`（统一资产管理平台）、`#051`（舞台看图生衣工坊）、`#054–#057`（稳健权重迁移与三档物理/肢体顶起）—— 均已完成或处于 `in_review`。
- **参考规范**：
  - `kb/zoetrope_in_stage_image_to_garment_studio_051_spec.md`
  - `kb/zoetrope_garment_deformation_overhaul_spec.md`
  - `kb/zoetrope_pose_agnostic_limb_lifting_cloth_057_spec.md`
  - `kb/zoetrope_stage3_design_to_3d_and_uv_rebaker_spec.md`
  - `kb/zoetrope_hunyuan3d_fullhead_dynamic_expr_036.md`
  - `kb/graveyard/blender5_macos_metal_binary_archive_uaf_race.md`
  - 技能：`colab-usage`

## 交付验收清单
- [ ] 完成 `Colab3DJobBridge` 与 `/api/garment-gen/colab-3d/*` 路由，实现显式账号隔离、零密钥泄露、Mock 单测及异常/取消强制 `stop` 回收
- [ ] 完成 Colab GPU 推理脚本（`Hunyuan3D-2mv` / `TripoSR`，零 VM 内 `rclone`），实测单件参考图生成 `.glb` → 自动回传 → `exotic_track` + `uv_rebaker`（`CYCLES_METAL_DISABLE_BINARY_ARCHIVES=1`）→ `AssetStore` 草稿入库（柔性异形件对齐 `#054/#055/#057` 权重与三档物理）
- [ ] 升级 `#garment-gen-exotic-details` UI 支持「唤醒 Colab 生成 3D」与回收确认徽章，结合 `Tests/visual_regression_harness.py` 完成 Live 2.0 舞台试穿视觉验收与 `Usage rate: 0.00/hr` 计费核验

---

## 验证结论（#052 · 双轨实证验收）

### 1. 质量验证（自动化单测 + 无头 Chrome 4 宫格实机视觉验收）
- **Track A 后端与 Colab 工人单测**：
  - `.venv/bin/python -m unittest Tests/test_colab_3d_backend_052.py -v` → **4/4 PASS**（覆盖工人 AST 零 `rclone` 核查、`#072` `Dinov2Model` 键映射、`#036` `TORCH_CUDA_ARCH_LIST`、`parse_colab_usage_output`、`PveColabSshBridge` SOP 顺序/虚假 WS 断连重试/正常+异常+取消强制 `finally: stop` 回收、`hat_envelope` 双角色 `0` 穿发及 `CYCLES_METAL_DISABLE_BINARY_ARCHIVES=1`）
  - `.venv/bin/python -m unittest Tests/test_garment_gen_backend_051.py -v`（合入后沙盒外实测）→ **5/5 PASS** (`5.981s`，含真实本地 HTTP 路由测试)
- **Track B 前端与跨模块回归（合入后实测）**：
  - `.venv/bin/python -m unittest Tests/test_asset_manager_web_050.py Tests/test_garment_gen_web_051.py Tests/test_stage_ui_slim_060.py Tests/test_accessory_multislot_web_061.py Tests/test_colab_3d_web_052.py -v` → **25/25 PASS** (`4.001s`，覆盖模式 A/B 切换与懒加载、CU 确认拦截、`0.00/hr` 徽章三态、自动叠戴与丢弃清理、46 exports / 34 API、`100% <label for>` / 0 重复 ID / 0 正 `tabindex` / 0 启动请求 / Pass 0 `15/16` / Pass 1 `8/8`)
- **无头 Chrome WebGL2 4 宫格实机视觉验收（含 CSS `[hidden]` 修复复核）**：
  - 首轮目视审查发现 `.asset-upload-form { display: flex }` 覆盖 `.garment-gen-colab-form[hidden]` 导致切到模式 B 时模式 A 未隐藏；已于 `web/styles.css` 补充 `.asset-upload-form[hidden] { display: none; }` 根治。
  - 复核命令：`.venv/bin/python Tests/visual_qa_colab_3d_052.py --out-dir /Users/kael/.gemini/antigravity/brain/9d735e0d-c8f1-486a-846e-5e8b10b7171d/scratch` → **`status: "pass"`**（`33.95s`，`console_errors: []`，`failed_requests: []`，`billing_reclaimed_ok: true`，`usage_rate_hr: 0.0`，`hat_envelope_poked_verts: 0` [公主 `300 -> 0`]，`panel2_ears_compressed: 1.0`）。
  - 主代理已对高分 4 宫格拼图逐张目视审查确认：模式 B UI 排版整洁、模式 A 已完全收起、翡翠绿 `GPU 已回收 · Usage rate: 0.00/hr` 徽章清晰可见；小安与公主双角色佩戴生成的针织帽零穿发（小安 3D 狐耳自然折于帽檐下），手持法杖已挂载 `hand_r_grip`。

### 2. 交付清单与说明
- 新增模块与测试：`colab/generate_exotic_3d_hunyuan.py`、`pipeline/colab_3d_bridge.py`、`Tests/test_colab_3d_backend_052.py`、`Tests/test_colab_3d_web_052.py`、`Tests/visual_qa_colab_3d_052.py`
- 更新模块：`pipeline/garment_gen.py`、`web/garment_gen_controller.js`、`web/ui_bindings.js`、`web/index.html`、`web/styles.css`
- 知识库规范已沉淀：`kb/zoetrope_colab_exotic_3d_wakeup_052_spec.md`
- **待用户拍板**：本次已通过 Mock PVE 桥与 `local_preview` 离线零 CU 全链路 + Chrome 实机验收；如需额外在 `kaelina` Colab T4 真机跑一单 `Hunyuan3D-2mv` 实测（约 `0.75–1.15 CU`），请确认后即可实机触发并核验 `0.00/hr`。

### 3. `kaelina` Colab T4 `high_mem` 真机 `Hunyuan3D-2mv` 实测结论（2026-12-29）
- **实测参考图**：`starlight_beret_ref.png`（`1024×1024` 纯白底深蓝星光贝雷帽 + 金色蝴蝶结五角星胸针，单视角输入）。
- **第 1 轮（`0.03 CU`）抓出并已修复的真机缺口**：`hy3dgen/shapegen/__init__.py` 导入时强依赖 `pymeshlab`，已在 `colab/generate_exotic_3d_hunyuan.py` 补齐 `pymeshlab` + `xatlas` + `hy3dgen` 自动克隆 + `transformers 5.x` 双钩子补丁。
- **第 2 轮（`zoetrope_052_beret_r2` · `T4 high_mem` `50 GiB` Host RAM · `0.12 CU`）全链路跑通**：
  - **硬件与计费**：`Tesla T4 (15360 MiB VRAM / 50 GiB RAM)`，耗时 `8m 56s`（工人脚本 `374.6s`）；`kaelina` 余额 `1007.44 → 1007.41 → 1007.29 CU`（两轮合计 **`0.15 CU`**），停机后复核 **`Usage rate: 0.00/hr`** / **`Active assignments: 0`**；
  - **纯 Python Drive REST v3**：零 VM 内 `rclone` 成功完成即读即删鉴权与 `output.glb`（`9.03 MB`）+ `run.json` 上传；
  - **模型实测结果**：`status: "ok"`，**`250,870` 顶点 / `501,882` 三角面**，四视角布光核验显示褶皱帽身、蝴蝶结缎带、五角星胸针与中空帽口底部全部高精还原（`real_hunyuan_beret_lit.png`）；
  - **实测待优化项（已记录）**：Colab Python 3.13 下 `delight` 跳过（`rc=1`）且 `hy3dgen/texgen/differentiable_renderer/setup.py build_ext --inplace` 编译失败导致优雅降级至 `shape_only_fallback`（网格完整无损，仅缺 AI 重绘贴图）。

### 4. `kaelina` Colab T4 `high_mem` 完整 AI 上色成品实测闭环（Attempt #8 · 2026-12-29）
- **实测跑通的全部 5 项关键修复（已固化进 `colab/generate_exotic_3d_hunyuan.py`）**：
  1. `pymeshlab` + `xatlas` 预装进 Shape；`pybind11` + `setuptools` 预装进 Paint（Python 3.13 + CUDA 13.0 下 `custom_rasterizer 7.5` 与 `differentiable_renderer mesh_processor` 均编译通过）；
  2. `pymeshlab` 预减面改存 `.obj`（`501,882 → 40,000` 面，`19,951` 顶点），大幅加速 `xatlas` UV 展开；
  3. Delight 先 `snapshot_download("tencent/Hunyuan3D-2", allow_patterns=["hunyuan3d-delight-v2-0/*"])` 规避 `diffusers` 根目录 `model_index.json` `404`；
  4. 导入 `hy3dgen.texgen` 前注入 `trust_remote_code=True` 并暴露 `pipelines.py:81` 内部 traceback，且在预下载 `hunyuan3d-paint-v2-0/*` 后用恒等透传 `lambda img, *a, **kw: img` 替换 `paint_pipe.models["delight_model"]`（省内存且兼容 `pipelines.py:205`）；
  5. Paint 阶段必须使用 **`T4 --high-mem`（`50.99 GiB` Host RAM）或 `L4`**，避免 `12Gi` 标配 T4 触发 Linux OOM (`rc=-9`)。
- **Attempt #8 成品指标（`zoetrope_052_beret_r8`）**：
  - `status: "ok"` | `paint_mode: "hunyuan3d_paint_v2"` | `has_embedded_texture: true`（**`2048×2048` 赛璐璐深蓝金饰贴图**） | `error: null` / `paint_error: null` / `delight_error: null`；
  - `25,309` 顶点 / `40,000` 三角面 / `3.5 MB`，单轮耗时 `9m 03s`（**`0.22 CU`**）；
  - 全程 8 轮排查累计总耗费 **`1.20 CU`**（`kaelina` 余额 `1,007.44 → 1,006.24 CU`），停机复核 **`Usage rate: 0.00/hr` / `Active assignments: 0`**；
- **Live 2.0 双角色实机试穿验收**：
  - 通过 `POST /api/assets/wardrobe`（`socket_id="head_hat_band"`, `anchor_mode="center"`, `compresses_ears=True`, `auto_extent_m=0.255`）挂载至小安与公主：无头 Chrome 4 宫格实测 `console_errors: []`、`failed_requests: []`，双角色均贴额斜戴、零穿发零浮空，小安 3D 狐耳自然折于帽檐下（`real_starlight_beret_live_qa.png`）。
