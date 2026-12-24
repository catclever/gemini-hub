---
id: colab_exotic_garment_3d_wakeup_052
title: '舞台一键唤醒 Colab GPU 生成异形 3D 服装/配饰闭环（衔接 #051 轨 2）'
status: backlog
priority: medium
tags:
- colab-gpu
- image-to-3d
- exotic-garment
- hunyuan3d
- live-2.0
session: null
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
