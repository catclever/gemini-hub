---
title: Zoetrope 舞台一键唤醒 Colab GPU 生成异形 3D 服装/配饰规范 (#052)
description: '#052 Stage One-Click Colab GPU 3D Garment & Accessory Generation spec
  — FULLY VERIFIED LIVE on kaelina T4 high_mem (Hunyuan3D-2mv + Delight + Paint 2048x2048
  textured 3.5MB beret, 0 errors, 0.22 CU paint / 0.00/hr verified, dual-character
  Live 2.0 try-on passed).'
date: '2026-12-29'
---

# Zoetrope 舞台一键唤醒 Colab GPU 生成异形 3D 服装/配饰规范 (#052)

- **生效日期**：2026-12-29（Attempt #8 全链路彩色上色实机验证通过）
- **关联任务**：`colab_exotic_garment_3d_wakeup_052`（衔接 `#051` 轨 2、`#027`/`#061` 21 挂点与 `hat_envelope`、`#048` 纯 Python Drive REST v3 工人规范及 `#072` T4 兼容性修复）
- **核心模块**：`colab/generate_exotic_3d_hunyuan.py`、`pipeline/colab_3d_bridge.py`、`pipeline/garment_gen.py`、`web/garment_gen_controller.js`、`web/ui_bindings.js`、`web/index.html`、`web/styles.css`、`Tests/test_colab_3d_{backend,web}_052.py`、`Tests/visual_qa_colab_3d_052.py`

---

## 1. Colab GPU 推理工人 (`colab/generate_exotic_3d_hunyuan.py`) · 实机黄金配方
- **严格零 `rclone` 与即用即删凭据**：复用 `#048` `DriveRestClient` 纯 Python Google Drive REST API v3；从 `/tmp/.drive_stage.conf` 读取单账号 OAuth 切片后立即 `os.remove()`，零密钥日志。
- **Python 3.13 + CUDA 13.0 + `T4 --high-mem` (`50.99 GiB` Host RAM) 已实测跑通的 5 条铁律**：
  1. **Shape 必装依赖**：`pymeshlab` + `xatlas` + `onnxruntime` + `rembg` + `trimesh` + `einops`（绝不触碰 `pyarrow`）；双钩子（`safetensors.torch.load_file` + `nn.Module.load_state_dict`）重映射 `transformers 5.x` Dinov2Model 键名。
  2. **Paint C++ 扩展编译**：预装 `pybind11` + `setuptools` + `ninja` 后，`custom_rasterizer` (`TORCH_CUDA_ARCH_LIST=7.5`) 与 `differentiable_renderer mesh_processor` 均可在 Python 3.13 下编译成功。
  3. **UV 展开前预减面**：`pymeshlab` **不能**直接存 `.glb`（需存 `step1_shape_dec.obj` 再交 `trimesh` 加载），将 `~500k` 面预减至 `40,000` 面再跑 `xatlas`。
  4. **Delight & Paint 子目录与 `trust_remote_code`**：先 `snapshot_download("tencent/Hunyuan3D-2", allow_patterns=["hunyuan3d-delight-v2-0/*", "hunyuan3d-paint-v2-0/*"])` 避开 `diffusers` 根目录 `model_index.json` `404` 及部分快照 `RuntimeError`；导入 `hy3dgen.texgen` 前补丁 `hy3dgen/texgen/pipelines.py`（注入 `trust_remote_code=True` 并暴露第 81 行异常 traceback）。
  5. **复用预去阴影图不报 `KeyError`**：替换 `paint_pipe.models["delight_model"] = lambda img, *a, **kw: img`（严禁 `del`，`pipelines.py:205` 会无条件调用）；**Paint 阶段务必使用 `T4 --high-mem` 或 `L4`（`12Gi` 标配 T4 会 Linux OOM `rc=-9`）**。
- **实测基准（单视角星光贝雷帽）**：`25,309` 顶点 / `40,000` 面 / `2048×2048` 内嵌赛璐璐贴图 / `3.5 MB` / `paint_mode="hunyuan3d_paint_v2"` / 零错误 / 单轮 `~0.22 CU`（Shape+Paint 合计约 `~0.35–0.45 CU`），停机复核 `Usage rate: 0.00/hr`。

---

## 2. 可插拔编排桥与 REST API (`pipeline/colab_3d_bridge.py` + `pipeline/garment_gen.py`)
- `PveColabSshBridge`（默认 `kaelina` 账号隔离、`/root/colab_staging/_tasks/<task_id>/`、`new -> status -> sleep 10 -> REQUEST_TIMEOUT=60 exec --timeout 0 -f`、**`finally` 强制 `stop` + `usage` 核验 `0.00/hr`**）与 `LocalPreviewColab3DBridge`（离线零 CU 预览）。
- 新增路由：`GET /api/garment-gen/colab-3d/status`、`POST /api/garment-gen/colab-3d/jobs`、`POST /api/garment-gen/colab-3d/jobs/<job_id>/cancel`。
- 回传后智能分流：饰品/挂点件直写 `AssetStore.create_wardrobe_item(is_draft=True, source="colab_3d")` 并自动套用 `#061` `hat_envelope` + 自动叠戴至 `window.ZoetropeAccessories`；异形躯干/垂坠服装走 `#051` `process_exotic_glb_to_draft`（必设 `CYCLES_METAL_DISABLE_BINARY_ARCHIVES=1`）。

---

## 3. 舞台 UI 双模式升级 (`#garment-gen-exotic-details`)
- **模式 A（已有本地 `.glb`）** / **模式 B（唤醒 Colab 生成 3D）** 互斥切换（CSS 铁律：`.asset-upload-form[hidden] { display: none; }` 须置于 `.asset-upload-form { display: flex; }` 之后）；懒加载状态、真 GPU 前显式 `window.confirm` CU 提示、翡翠绿 `0.00/hr` 回收徽章。
- 严格守住 `web/player.js` 46 exports、`window.ZoetropeStage` 34 冻结 API、Pass 0 `15/16` 属性、Pass 1 `8/8` 采样器、零顶层 `await` 及 `100% <label for>` 配对。
