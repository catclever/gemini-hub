---
title: Zoetrope 舞台内 AI 看图生衣工坊规范 (#051)
description: '#051 In-Stage Image-to-Garment Studio spec: pluggable Gemini Interactions
  v1beta (gemini-helium + gemini-nano-banana-3) & offline local_preview providers,
  pure-Python GLB UV template rasterizer, >=16px straight-alpha post-processing, async
  /api/garment-gen/* job queue, Route 2 exotic GLB hook, and Live 2.0 draft-preview-commit
  studio UI.'
date: '2026-12-23'
---

# Zoetrope 舞台内 AI 看图生衣工坊规范 (#051)

- **生效日期**：2026-12-23
- **核心模块**：`pipeline/garment_gen.py`、`server.py`、`web/garment_gen_controller.js`、`web/index.html`、`web/styles.css`、`web/player.js`、`web/ui_bindings.js`、`Tests/test_garment_gen_{backend,web}_051.py`

---

## 1. 架构定位与硬不变量
- **建立在 `#050` 统一资产管理底座之上**：所有生成结果先以 `is_draft=True` 写入 `assets/custom_assets/wardrobe/`（经 `AssetStore.create_wardrobe_item`，自动通过 `pipeline/surface_map.py` 产出 `512×512` 无损 `sheet_surf.webp` 且 `glow_max == 0`），支持舞台 360° 实时草稿试穿、微调重绘、一键转正（`PATCH {commit: true}`）或丢弃清理（`DELETE` 并恢复试穿前穿搭）。
- **零泄露服务端凭据**：API Key 仅从服务端 `GEMINI_API_KEY` / `GOOGLE_API_KEY`（及可选仓库根 `.env.local`）读取，严禁写入前端 JS 或在 `/api/garment-gen/status` 及报错信息中回显；状态接口仅暴露布尔值 `api_key_configured`。
- **渲染与兼容红线**：`web/player.js` 严格保持 **46 个 named exports** 与 `window.ZoetropeStage` **34 个冻结方法**；保留 `#asset-studio-gen-slot` (`data-slot-extension="garment-gen-051"`)；`web/index.html` 全量 `<input>`/`<select>`/`<textarea>` 100% 配对 `<label for>`、零正 `tabindex`；Live 2.0 启动零 2D 预加载、Pass 1 `<= 8 samplers`、`UNPACK_PREMULTIPLY_ALPHA_WEBGL = false`。

---

## 2. 后端生成管线与异步接口 (`pipeline/garment_gen.py` + `server.py`)
1. **纯 Python GLB UV 模板栅格化 (`build_part_uv_template`)**：
   - 直接解析 `assets/live_parts/<preset>/<part_id>.glb`（回退 `assets/parts/<part_id>/*.glb`）的 `TEXCOORD_0` 三角面（零 `bpy` 依赖，内存缓存），渲染 `1024×1024` 左正 `[0.04..0.48]` / 右背 `[0.52..0.96]` 视觉引导图与 UV 岛二值掩码。
2. **Straight-Alpha 与 `>= 16px` 接缝扩张后处理 (`postprocess_generated_sheet`)**：
   - 规范化至 `1024×1024` RGBA Straight-Alpha；支持不透明全覆盖与透明裁切（`cutout_alpha=True` 时将 `< 16` 稀疏噪点清零并将有效 RGB 向外扩张 `>= 16px` 防双线性采样白边/黑边）。
3. **可插拔 Provider 架构 (`GarmentGenProvider`)**：
   - **`GeminiGarmentProvider`（默认生产后端）**：使用 Gemini **Interactions API (`v1beta`)**（优先 `google-genai >= 3.8.0` SDK，缺省自动回退内置 `requests` REST + `Api-Revision: 2026-05-20`）；
     - VLM 语义解析默认 `gemini-helium`（环境变量 `ZOETROPE_VLM_MODEL` 可覆盖），采用 `response_format={"type":"text","mime_type":"application/json","schema":...}` 输出 `slot`、`part_id`、`archetype`、`damage_material_class`（自动协同 `#025`）、`suggested_label`、`tags`、`cutout_alpha`、`back_design_prompt`；
     - 正背画纸重绘默认 `gemini-nano-banana-3`（环境变量 `ZOETROPE_IMAGE_MODEL` 可覆盖），`generation_config={"thinking_level":"medium"}`（省略 `max_output_tokens`），`response_format=[{"type":"text"}, {"type":"image","mime_type":"image/png","aspect_ratio":"1:1","image_size":"1K",...}]`（透明裁切时附加 `"background":"transparent"`）。
   - **`LocalStylizedPreviewProvider`（`local_preview` / `mock`）**：零 API Key 纯 Python 主色调提取 + UV 赛璐璐预览生成器，支撑离线单测与无 Key 舞台全流程演练。
4. **轨 2 异形 3D `.glb` 导入钩子 (`process_exotic_glb_to_draft`)**：
   - 校验 `.glb` 魔数后通过 `build_blender_safe_env()` 注入 `CYCLES_METAL_DISABLE_BINARY_ARCHIVES=1` 调用 `pipeline/exotic_track.py` / `uv_rebaker.py` 重烘焙入库（`source="exotic_glb"`）。
5. **非阻塞异步路由 (`/api/garment-gen/*`)**：
   - `GET /api/garment-gen/status`、`GET/POST /api/garment-gen/jobs`、`GET /api/garment-gen/jobs/<job_id>`、`POST /api/garment-gen/jobs/<job_id>/cancel`、`POST /api/garment-gen/exotic-glb`。

---

## 3. 舞台工坊 UI (`web/garment_gen_controller.js`)
- 挂载于「📦 资产库 → 服装衣橱」顶部 `#asset-studio-gen-slot`，支持点选/拖拽/`Ctrl/Cmd+V` 粘贴参考图、自动/手动版型与材质覆写、4 步实时进度条与取消、草稿就绪自动穿戴上身（保留穿前备份）、内联修改名称/版型/材质类并一键「💾 保存到衣橱（转正）」/「🔄 微调重绘」/「🗑️ 丢弃草稿（恢复原穿搭）」，以及折叠式异形 `.glb` 导入区。
