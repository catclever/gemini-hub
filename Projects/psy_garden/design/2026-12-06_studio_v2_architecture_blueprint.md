---
title: Botanist Studio V2 架构升级与 SurfaceProfile 通用化实施蓝图
date: '2026-12-06'
task_id: studio_v2_36f_and_surface_map_upgrade_073
status: approved
---

# Botanist Studio V2 架构升级与 SurfaceProfile 通用化实施蓝图

## 0. 已对齐的核心产品决策（不可偏离）
1. **顶层布局（A1）**：**左侧可折叠 2D 原图审核抽屉 + 主区全宽 36F 立体资产工厂**。
   - 待审 2D 图 `candidates.length > 0` 时页面加载后自动展开左抽屉；`=== 0` 时自动折叠，把 100% 宽度让给 36F 主工厂；顶栏常驻紧凑的抽屉开关按钮（带待审数角标）随时可手动拉开/收起。
   - 主区默认激活 `🔄 360° 转盘` 工厂视图，并完整保留「📋 待 36F 生产队列」及原有 2D 资产库筛选（`全部` / `✅ 使用中` / `🚫 不使用`）与 2D 软停用/真彩升级操作。
2. **2D → 36F 衔接（A2）**：
   - 2D 入库弹窗 `#processModal` 新增「入库并推送至 36F 待生产队列」勾选（默认勾选）以及可选「入库后立即执行 36F Prep」勾选，或提供一键「入库并送入 36F 队列」主按钮。
   - 持久化 36F 待生产队列文件 `tools/video36_queue.json`，在 36F 工厂提供「📋 待 36F 生产」筛选视图，集中查看队列中物种（并可一键浏览/批量勾选「未建 36F 的 2D 资产」加入队列），支持一键批量执行 Prep 或逐株打开 36F 工坊。
3. **协同边界与执行范围（A3）**：
   - `#074`（QA 门禁 1-3 + Studio 红黄绿灯分流 + 本地快修）已合入工作区，Studio V2 必须 **100% 承接并兼容 `#074` 全部 API、UI 能力及 `Tests/test_botanist_studio_qa_074.py`**。
   - Surface Map 切层在 Studio 内提供单株与批量异步切层能力，并在测试与代表株上实测验收；剩余 16 株留给用户在 Studio UI 内按需一键批量触发（不要在任务中擅自全量跑完 16 株 Gemini API）。
4. **绝对红线（严禁修改）**：
   - 严禁修改 `tools/root_anchor_calibrator.py`、`src/styles.css`、`src/assets/plants/manifest.json`。
   - 全部运行验证在 PVE (`/root/Projects/psy_garden`, `tools/.venv/bin/python`) 进行，不操作本地 Mac `.git`。

---

## Phase 1：`SurfaceProfile` 通用化注册表与非植物 36F 前缀兼容

### 1.1 `tools/surface_material_pipeline.py` 声明式 `SurfaceProfile` 架构
保持现有 `propagate_labels_36_frames()`、`pack_surface_atlas()`、`MATERIAL_ID`（1..127）、`COLOR_SLOT`（0..7）及所有无损 220px WebP (`lossless=True, exact=True`) + 单格 2px 膨胀机制完全不变，将 6 处植物硬编码收拢至声明式 Profile 体系：

1. **核心抽象**：
   ```python
   class SurfaceProfile(ABC):
       name: str
       label: str
       description: str
       default_material_id: int
       default_slot_id: int
       zero_glow_material_ids: frozenset[int]
       preview_legend: str
       # 供前端展示的语义槽位说明 {slot_id: label}
       slot_labels: dict[int, str]
       # 核心钩子
       def load_context(self, asset_dir: Path, meta: dict, manifest_path: Path | None = None) -> dict: ...
       def build_gemini_prompt(self, context: dict) -> str: ...
       def parse_semantic_map(self, semantic_rgb: np.ndarray, fg_mask: np.ndarray, context: dict, orig_rgba: np.ndarray | None = None) -> tuple[np.ndarray, np.ndarray, float]: ...
       def heuristic_segment(self, rgba: np.ndarray, context: dict) -> tuple[np.ndarray, np.ndarray]: ...
       def compute_soul_glow(self, rgb_u8: np.ndarray, mat_id: np.ndarray, fg_mask: np.ndarray, y_norm: np.ndarray, *, context: dict, has_accent: bool | None = None) -> np.ndarray: ...
       def compute_translucency_b(self, rgb_u8: np.ndarray, mat_id: np.ndarray, fg_mask: np.ndarray, alpha_u8: np.ndarray | None = None, *, context: dict | None = None) -> np.ndarray: ...
       def has_sequence_accent(self, sequence_mats: list[np.ndarray], context: dict) -> bool: ...
   ```
2. **注册表与内建 Profile**：
   - `SURFACE_PROFILES: dict[str, SurfaceProfile]` + `register_surface_profile(profile)` + `get_surface_profile(name: str = "botanical")` + `list_surface_profiles() -> list[dict]`。
   - **`BotanicalSurfaceProfile` (`name="botanical"`, 默认)**：100% 封装现有植物逻辑（`load_plant_context`、植物 4 色 Gemini 提示词、秋叶/多肉/开花解析、CIE Lab 启发式分割、`compute_soul_glow_a`、`zero_glow_material_ids={WOOD_BARK, TENDER_STEM}` 及降采样夹钳 `WOOD_BARK`）。
   - **`PropSurfaceProfile` (`name="prop"`)**：面向庭院器物（石灯笼/水景/陶瓷/建筑家具），支持 `STONE(96)`, `MOSS(97)`, `PAPER_LANTERN(98)`, `CERAMIC(99)`, `WOOD_BARK(1)`, `METAL_GOLD_SILVER(52)` 的 4 色语义提示词（红=木/石硬质结构、绿=苔藓/釉面主色、蓝=金属/玉饰件、黄=纸灯笼/透光光源）、无 manifest 时自动读取 `metadata.json` 中的 `display_name / brief / asset_type`、`zero_glow_material_ids={STONE, WOOD_BARK, LEATHER}`、`PAPER_LANTERN` 强微光与高透光。
   - **`CharacterSurfaceProfile` (`name="character"`)**：面向人物与服饰配饰，支持 `HUMAN_SKIN(16)`, `HAIR_STRAND(17)`, `EYE_IRIS(18)`, `FABRIC_COTTON(48)`, `FABRIC_SILK(49)`, `FABRIC_SHEER(50)`, `METAL_GOLD_SILVER(52)`, `JADE_GEM(53)` 对应 Slot 1..7，`zero_glow_material_ids={HUMAN_SKIN, EYE_SCLERA, LEATHER}`。
3. **100% 向后兼容旧签名与缓存**：
   - 保留原有顶层函数签名：`load_plant_context(...)`, `parse_semantic_color_map(...)`, `heuristic_segment_frame(...)`, `compute_translucency_ink_b(...)`, `compute_soul_glow_a(...)`, `downscale_and_dilate_cell(..., zero_glow_material_ids=(MATERIAL_ID["WOOD_BARK"],))`, `_fill_unlabeled_fg_nearest(..., default_mat=..., default_slot=...)`。
   - `GeminiFlowBackend` 缓存元数据 `f0_semantic_meta.json` 新增 `"profile": profile.name`；读取旧缓存时，若缺失 `"profile"` 字段则默认为 `"botanical"`（确保现有 4 株 `0099/0126/0134/0184` 缓存不会失效）。
   - `process_plant_surface_map(..., profile: str = "botanical")`（并导出别名 `process_asset_surface_map`）将 `"surface_profile": profile_obj.name` 写入物种 `metadata.json`。
   - CLI 新增 `--profile` 参数（默认 `"botanical"`），支持 `--list-profiles` 打印可用 Profile。
4. **导出 `MATERIAL_LUT_TABLE`**：
   - 将与 `godot/Plant.gd` L208–L256 完全一致的 `256×2` 物理参数表作为权威 Python 字典（`MATERIAL_LUT_SPEC`）放在 `surface_material_pipeline.py`（或公共常量模块），供 Studio API 下发给前端 WebGL Shader 1:1 复现 Godot 渲染。

### 1.2 非植物 `*_video36` 前缀放宽
- `tools/plant_video36_pipeline.py::rebuild_video36_index()`：将 `lab_root.glob("plant_*_video36")` 放宽为扫描所有 `*_video36` 目录（跳过 `_opt` 后缀，如 `*_opt*`），并透传 `surface_profile` 字段到 `video36_index.json`（若 `metadata.json` 中存在）。
- `tools/video36_qa_gate.py::audit_all_video36_assets()`：将 `lab_root.glob("plant_*_video36")` 放宽为扫描所有 `*_video36` 目录（跳过 `_opt` 后缀），兼容未来 `prop_lantern_01_video36`、`char_monk_01_video36` 等非植物资产。

---

## Phase 2：Botanist Studio V2 模块化拆分与全链路工坊实现

### 2.1 目录与模块切分架构
严守单测兼容性：所有既有测试（`048`, `049`, `074`, `032`, `test_manifest_and_ingest`）均通过 `import botanist_studio` 并 monkeypatch `botanist_studio.<GLOBAL_VAR>`（以及 `botanist_studio.subprocess.Popen`）。因此：
- **`tools/botanist_studio.py`（薄入口 ≤ 220 行）**：
  - 声明并保留全部既有模块级全局常量：`PORT`, `PROJECT_ROOT`, `CANDIDATES_DIR`, `TRASH_DIR`, `PLANTS_DIR`, `MANIFEST_JSON_PATH`, `VIDEO36_RUNS_DIR`, `TURNTABLE_LAB_DIR`, `VIDEO36_INDEX_PATH`, `CONFIRMED_CANDIDATES_FILE`, `CONFIRMED_PLANTS_FILE`, `VIDEO36_QUEUE_FILE`（新增：`tools/video36_queue.json`）, `VIDEO36_JOBS`, `VIDEO36_JOBS_LOCK`, `VIDEO36_FILE_ALLOWLIST`（新增放行 `atlas_36_surf.webp`, `surface_preview_sheet.jpg`, `f0_semantic_map.png`）, `VIDEO36_MP4_SLOTS`, `MAX_VIDEO36_MP4_BYTES` 以及 `subprocess` 模块引用。
  - 重新导出核心类与函数：`RequestHandler`, `ThreadingStudioServer`, `HTML_CONTENT`（动态/启动加载自 `tools/studio_ui/`）、以及既有被内部或测试可能调用的服务包装函数。
- **`tools/studio_services/`（后端业务服务包）**：
  - `__init__.py`
  - `runtime.py`：提供 `get_studio_module()` / `cfg(name)` 辅助函数，**动态读取 `botanist_studio` 模块当前属性**（而非 import 时静态拷贝值！），彻底确保所有单测 `monkeypatch.setattr(botanist_studio, "TURNTABLE_LAB_DIR", ...)` 和 `monkeypatch.setattr(botanist_studio.subprocess, "Popen", ...)` 实时生效！
  - `assets_2d.py`：2D 备选列表（过滤断链 symlink）、回收站管理、确认标记、软停用/启用、移出召回、真彩重切、2D 入库（`/api/process` 扩展可选 `queue_video36: bool` 与 `auto_prep_video36: bool`，入库成功后自动推入 `VIDEO36_QUEUE_FILE`，若 `auto_prep_video36=True` 则异步启动 `prep` 阶段任务并在返回中附带 `queued_video36` 与 `prep_job_id`）。
  - `video36_queue.py`：读写 `VIDEO36_QUEUE_FILE`（原子写 + 线程锁），支持添加/移除/列出待 36F 生产队列，并自动标注队列中每个物种当前所处阶段（`queued_only / prep_ready / video_ready / atlas_ready`）。
  - `video36.py`：
    - 统一 36F 注册表 `_collect_video36_list()`：合并 `TURNTABLE_LAB_DIR/*_video36`（不含 `_opt`）、`VIDEO36_RUNS_DIR/*`、`VIDEO36_QUEUE_FILE` 以及 `MANIFEST_JSON_PATH` 元数据补全；**支持无 2D `src/assets/plants/` 对应目录的纯 36F / 非植物资产**！
    - 每条 item 新增/补齐 Surface Map 顶层字段：`has_surface_map`, `surface_atlas_file`, `surface_cell_w`, `surface_cell_h`, `surface_backend`, `surface_profile`, `surface_materials_present`, `surface_slots_present`, `has_surface_preview`, `has_f0_semantic_map`, `in_queue`, `asset_domain`（`botanical / prop / character`）, `files` 中补充放行 `atlas_36_surf.webp`、`surface_preview_sheet.jpg`、`f0_semantic_map.png`。
    - 顶层返回补充 `surface_counts: {ready, missing}`, `queue_ids: [...]`, `unbuilt_2d_count`。
    - 保留全部既有方法：`_resolve_video36_file_path`, `_start_video36_job`, `_start_video36_reslice_job`, `_run_video36_qa_audit`, `_publish_video36_asset`, `_publish_video36_batch`（放宽 glob 为 `*_video36` 且跳过 `_opt`）, `_save_uploaded_video36_mp4`。
  - `surface_map.py`：
    - `get_surface_profiles_payload()`：返回可用 `profiles` 列表（来自 `surface_material_pipeline.list_surface_profiles()`）、`material_id` / `material_names` / `material_preview_rgb`、`color_slot` / `slot_names` / `slot_preview_rgb`、`material_lut`（供前端 WebGL 构建 256×2 LUT）及内置 4 套心境预设（`natural / moonlight / autumn / dream`）。
    - `start_surface_map_job(plant_ids, backend="gemini_flow", profile="botanical", force_refresh=False)`：
      - 校验 `plant_ids`（支持单株或批量数组）、合法性校验（`_is_safe_path_segment`）、检查每株均已有 `atlas_36.webp`、校验 `backend in ("gemini_flow", "heuristic")` 与 `profile` 在注册表中。
      - 防并发锁：通过统一 `VIDEO36_JOBS` + `VIDEO36_JOBS_LOCK` 检查目标物种是否已有 `running` 任务，冲突返回 `409`。
      - 构造执行 `tools/surface_material_pipeline.py --plants <ids...> --lab-root <TURNTABLE_LAB_DIR> --manifest-path <MANIFEST_JSON_PATH> --backend <backend> --profile <profile> [--force-refresh]`（通过 `botanist_studio.subprocess.Popen` 保持单测可 mock），返回 `202` + `{ok: True, job_id, status: "running", plant_ids, backend, profile, cmd_summary}`。
  - `http_server.py`：
    - `render_studio_html()`：从 `tools/studio_ui/` 组装完整 HTML 页面（将 `studio.css`、`surface_webgl.js`、`app.js` 注入 `index.html` 模板），同时支持 `GET /studio_ui/<file>` 调试访问。**此设计既彻底拆分了前后端文件，又确保 `GET /` 响应文本 100% 命中全部 5 个既有测试套件对 HTML 字面量的断言！**
    - 新增 API 路由：
      - `GET /api/video36/surface/profiles`
      - `POST /api/video36/surface/run`
      - `GET /api/video36/queue`
      - `POST /api/video36/queue`（`action: "add" | "remove"`, `plant_ids: [...]`）
      - `POST /api/video36/queue/prep_batch`（批量对队列中未 Prep 物种顺序触发 `prep` 任务）
    - 保留全部既有 GET/POST 路由行为、HTTP 状态码与返回 JSON Schema 100% 不变。

### 2.2 前端 UI 架构 (`tools/studio_ui/`) 与现代 Web 规范
目录拆分为：
- `tools/studio_ui/index.html`（语义化结构模板）
- `tools/studio_ui/studio.css`（现代布局、暗橄榄底主题变量、折叠抽屉过渡、Top-Layer 动画）
- `tools/studio_ui/surface_webgl.js`（独立的 WebGL2/WebGL1 4-tap Oklab & 多通道 Surface Map 渲染引擎）
- `tools/studio_ui/app.js`（状态管理、左抽屉自动/手动控制、统一 36F 工厂、队列管理、2D 资产库、440px Retina 工作台）

#### 关键前端架构约束与体验设计：
1. **紧凑顶栏 + 左侧可折叠 2D 原图审核抽屉（A1）**：
   - 顶栏单行紧凑（≤ 56px），包含：
     - 左侧按钮 `📥 2D 审核抽屉` + 实时待审数量角标（`candidates.length > 0` 时琥珀色高亮脉冲，点击随时展开/收起；遵循 `aria-expanded` & `aria-controls`）；
     - 全局预览底色开关（浅灰格底 / `🌿 暗橄榄底 (#6D674E)`，一键同步应用到整个 36F 工厂缩略图与工坊画布）；
     - 全局资产概况统计（36F 总数 / 已发布 / 已切 Surface Map / 队列数）。
   - **自动展开/收起逻辑**：首次加载 `/api/candidates` 后，若 `candidates.length > 0` 自动展开左抽屉，若 `=== 0` 自动折叠让右侧主区 100% 全宽；用户手动点击展开/折叠后尊重用户手动状态（直到页面刷新）。
   - 左抽屉完整保留：待审备选 / 回收区两 Tab、金色星标确认、回收/恢复/清空、以及触发 `#processModal` 入库弹窗（含「入库并推送至 36F 待生产队列」与「立即执行 36F Prep」选项）。
2. **主区全宽 36F 立体资产工厂（默认首页）**：
   - 顶层资产区筛选胶囊保留所有旧测试锚点（`#assetFilterPills`、`全部`、`✅ 使用中`、`🚫 不使用`、`🔄 360° 转盘`），新增 `📋 待 36F 生产` 胶囊；**默认激活 `🔄 360° 转盘`！**
   - **数据源彻底解耦**：
     - 当处于 `🔄 360° 转盘` 模式时，**直接以 `/api/video36/list` 的 `items` 为唯一数据源渲染（按 `plant_id` 唯一去重）**，彻底消灭多 variant 重复卡片 Bug，且纯 36F / 非植物资产（不在 `src/assets/plants/` 中）完整展示！
     - 卡片主预览图直接展示 36F 图集第 0 帧（或 `atlas_36.webp` CSS sprite crop / `ref_000.png`），支持全局暗橄榄底 `#6D674E`。
     - **三徽章体系** + **Surface Map 筛选**：
       - 在 `#v36QaTriageBar` 保留全部 `#074` 按钮与文案锚点（`全部 36F`、`🟢 通过`、`🟡 待复核`、`🔴 失败`、`📝 草稿`、`🌐 已发布`、`🔍 全量 QA 体检`、`🚀 批量发布 🟢 达标草稿`），并扩展 **Surface Map 状态过滤（`🎨 已切层` / `⚪ 待切层`）**、**卡片多选勾选** 与 **「🎨 批量 Surface Map 切层」操作条**（可选择 `gemini_flow` / `heuristic` + `profile`，一键对选中或全部待切层 36F 资产派发批量切层任务并显示实时进度/日志！）。
     - 每张 36F 卡片清晰呈现 3 枚徽章：
       1. 发布态（`🌐 已发布` / `📝 草稿`）
       2. QA 门禁（`🟢 PASS` / `🟡 WARN` / `🔴 FAIL` / `⚪ 未检`）
       3. Surface Map（`🎨 Surface 已切` / `⚪ 待切层`）
   - **📋 待 36F 生产队列视图（A2）**：
     - 展示已推入 `tools/video36_queue.json` 的物种（带阶段徽章、移除队列、打开 36F 工坊、一键批量 Prep），下方可展开「未建 36F 的已入库 2D 资产」池，支持勾选并一键加入 36F 生产队列。
   - **2D 资产库视图（`全部 / ✅ 使用中 / 🚫 不使用`）**：
     - 完整保留原有 2D 资产管理、批量软停用/恢复、灰度升级真彩切片、`#layerModal` 分层调色检视器与 `#modalOpenVideo36Btn` 入口。
3. **440px Retina 切层与 Oklab 试色工作台（`<dialog id="video36Dialog" closedby="any">`）**：
   - 完整保留既有 CSS/HTML 现代特性与单测锚点：`closedby="any"` + Safari 降级、`overscroll-behavior: contain`（含 `dialog::backdrop { overflow: hidden; overscroll-behavior: contain; }`）、`@starting-style`、`transition-behavior: allow-discrete`、`overlay` 过渡、`prefers-reduced-motion` 尊重，且全局仅声明一次 `let activeVideo36PlantId = null;`。
   - **左侧画布区升级**：
     - 保留 4 视图 Tab（`360° 动态转盘`、`0°/180° 轮廓锁`、`36 帧拼版`、`原视频抽帧`），新增 2 个 Surface Map 检视 Tab：**`🎨 四联材质审查 (Preview Sheet)`**（展示 `surface_preview_sheet.jpg`）与 **`🗺️ F0 语义分区图`**（展示 `f0_semantic_map.png`）。
     - 在 `360° 动态转盘` 视图下新增 **渲染通道切换条**（当物种有 `atlas_36_surf.webp` 时激活）：
       - `真彩 Albedo` | `✨ Oklab 试色` | `R 材质 ID` | `G 换色槽位` | `B 透光锁墨` | `A 灵魂微光`
     - **WebGL 无损渲染引擎 (`surface_webgl.js`)**：
       - **严格避坑 Premultiplied Alpha**：通过 `fetch(surfUrl)` → `blob()` → `createImageBitmap(blob, { premultiplyAlpha: 'none', colorSpaceConversion: 'none' })` 上传至 WebGL Texture（`gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false)`，`gl.NEAREST` 过滤）；严禁使用 Canvas 2D `getImageData` 读 Surface Map！
       - 上传 `256×2` `material_lut` 纹理（来自 `/api/video36/surface/profiles`），在 Fragment Shader 中 **1:1 复现 `godot/plant_foliage.gdshader`** 的：
         - IEC 61966-2-1 sRGB ↔ Linear
         - Björn Ottosson Linear ↔ Oklab
         - 当前 6×6 cell 内钳制的 2×2（4-tap）查表后双线性混合（绝不插值离散 ID）
         - `ink_mask` 锁墨护线、`Full Dye (mode=1)` / `Mood Shift (mode=0)` 双染色模式、呼吸 `Soul Glow`（`0.82 + 0.18 * sin(t * 2.6)`）
         - 以及单通道可视化模式：`R 材质伪彩`、`G 槽位伪彩`、`B 透光锁墨灰度`、`A 灵魂微光热图`！
       - 保留 36 帧播放/暂停、倍速、拖动旋转、暗橄榄底 `#6D674E`、枢轴红点与占地椭圆叠加层（叠在 WebGL canvas 上方透明 2D overlay canvas，互不干扰！）。
   - **右侧工作台控制区升级**：
     - 保留 QA 横幅 (`#v36QaBanner`)、6 宫格指标卡、本地 5s 快修条 (`#v36RepairBar`)、以及折叠次要参数区（管线参数 & Flow 提示词/MP4 上传，用 `<details>` 保持界面清爽）。
     - **新增「🎨 Surface Map 切层与 Oklab 试色」面板**：
       - 切层状态徽章（backend / profile / 已检测材质与槽位标签）
       - 一键切层区：后端选择（`gemini_flow` / `heuristic`）+ Profile 选择（动态加载自 `/api/video36/surface/profiles`，默认 `botanical`）+ `强制重算` 勾选 + `🎨 生成 / 重切 Surface Map` 按钮（实时接管下方任务日志窗口并在成功后热加载 WebGL 材质纹理）。
       - **Oklab 试色控制面板**（当有 `atlas_36_surf.webp` 时展开）：
         - 4 套与 Godot 庭院一致的一键心境预设按钮：`自然原色 (Natural)` / `月光冷调 (Moonlight)` / `秋意霜染 (Autumn)` / `梦境微光 (Dream)`；
         - 染色模式切换：`心境微偏 (Mood Shift)` / `彻底换色 (Full Dye)`；
         - 动态槽位调色条（Slot 1 叶冠/主色、Slot 2 主花/副色、Slot 3 花蕊/点缀 + 扩展槽位）：每槽独立取色器 + 强度滑块（`0..1`）；
         - `Soul Glow` 呼吸微光强度滑块 + 发光色取色器。

---

## 3. 回归验证矩阵（必须全部绿灯）
在 PVE 使用 `tools/.venv/bin/python -m pytest -v` 一次性集中验证以下全部套件：
1. `Tests/test_surface_material_pipeline_070.py`（既有 7 项 Surface Map 核心测试）
2. `Tests/test_surface_profile_073.py`（新增：Profile 注册表、`prop`/`character` 非植物 Profile、缓存 profile 隔离与旧缓存兼容、`*_video36` 非植物索引透传）
3. `Tests/test_video36_qa_gate_074.py`（既有 QA Gate 1/2/3 与非植物扩展兼容）
4. `Tests/test_botanist_studio_video36_048.py`（既有 36F 工坊契约）
5. `Tests/test_video36_batch_prep_and_flow_049.py`（既有批量 Prep / Flow / MP4 回流契约）
6. `Tests/test_botanist_studio_qa_074.py`（既有 #074 QA 分流、快修与批量发布契约）
7. `Tests/test_asset_soft_disable_032.py`（既有 2D 软停用与筛选契约）
8. `Tests/test_manifest_and_ingest.py`（既有 2D 候选与移出契约）
9. `Tests/test_botanist_studio_v2_073.py`（新增：Studio V2 模块化导出、纯 36F 非植物资产可见性、36F 多 variant 去重、2D 入库推入 36F 队列、Surface Map allowlist 与单株/批量切层 API、Profile/LUT API、左抽屉与 WebGL Oklab UI markers、受保护文件零改动）
