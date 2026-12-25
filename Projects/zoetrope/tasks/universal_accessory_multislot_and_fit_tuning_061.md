---
id: universal_accessory_multislot_and_fit_tuning_061
title: 通用饰品体系 Phase 2：同域多饰品叠戴、选挂点导入与舞台微调器
status: in_review
priority: medium
tags:
- accessories
- sockets-3d
- multi-slot
- live-2.0
- ux
session: conversation://9d735e0d-c8f1-486a-846e-5e8b10b7171d
---

# 通用饰品体系 Phase 2：同域多饰品叠戴、外部 GLB 选挂点导入与舞台微调器

## 背景与前置依赖
承接 `#027`（通用饰品挂点体系 Phase 1：角色标准 3D 挂点 `sockets_3d` + 刚性/细颈/贴肤三类装配底座 + `customGlbUrl` 运行时挂载），本任务在前端衣橱交互与状态模型层面释放完整「通用饰品」体验，衔接 `#052`（Colab 3D 配饰生成）与 `#059`（右侧衣橱面板一体化重构）。

## 核心能力范围
1. **同域多件饰品同时叠戴（Multi-Accessory Attachment List）**：
   - 在 `web/wardrobe_state.js` 与 `web/live_stage_controller.js` 中扩展饰品挂载集合（不再局限于旧单槽位 1:1 覆盖），支持同一部位/多挂点同时佩戴多件饰品（如左发卡 + 右发卡 + 眼镜 + 耳环、左手道具 + 右手道具、翅膀 + 背包等），并完整写入 `#050` Lookbook 整套穿搭快照。
2. **外部 `.glb` / `#052` 3D 饰品一键选挂点导入**：
   - 在导入工作流（与 `#051`/`#052` 和 `#059` 融合）支持上传任意外部 `.glb` 后直接从 18 个标准语义挂点（头顶/鼻梁/左鬓/右鬓/左耳/右耳/颈部/锁骨/后背/腰后/左手/右手等）点选挂载并立即在 360° 舞台试穿入库。
3. **舞台内实时微调器（可选，待用户确认具体交互形态）**：
   - 针对任意已佩戴饰品提供轻量位置（上下/前后/左右）、旋转（俯仰/歪斜/朝向）与缩放滑块微调，实时在舞台看到贴合效果并按「饰品 × 角色」持久化至 `#050` `AssetStore` Overlay（`fit_by_character`）与 Lookbook，解决异形发型/跨体型/第三方模型毫米级审美贴合问题。

## 参考规范
- 前置依赖：`#027`（Phase 1）、`#050`、`#051`
- 协同任务：`#052`（Colab 3D 生成）、`#059`（右侧衣橱重构）

## 补充需求（2026-12-24 确认）
4. **新帽子入库自动头颅防穿模包覆（`hat_envelope` 可选开关）**：
   - 在外部 `.glb` / `#052` Colab 3D 配饰入库工作流中，复用 `#027` [accessory_sockets.py](file:///Users/kael/Projects/zoetrope/parts/accessory_sockets.py) 的纯 Python **3D 穹顶包覆外扩**算法作为可选开关（「自动按头颅防穿模贴合」），自动检测各角色头颅顶点（小安含 `state_ears_compressed` 受压态、公主含高马尾发髻）是否穿出帽壁并平滑外撑至零穿发，覆盖紧身针织帽、贝雷帽、头盔及 AI 生成的异形帽。
   - 配套锚点容错：对于带长飘带/垂饰的不对称新帽子，支持切换 `anchor_mode: "center"`（或帽口中心原点）并结合舞台实时微调滑块对齐；同时预留可选扩展——复用小安 `state_ears_compressed` 形态键机制，后续可按需为公主 `anime_head_3d.glb` 烘焙 `state_hair_tucked` 以支持紧包帽收平后脑高马尾发髻。

---

## 验证结论（#061 · 双轨实证验收）

### 1. 质量验证（自动化单测 + 无头 Chrome 8 宫格实机视觉验收）
- **Track A 后端与 `hat_envelope` 回归（合入后实测）**：
  - `.venv/bin/python -m unittest Tests.test_accessory_multislot_backend_061 -v` → **8/8 PASS** (`2.264s`，含 Python/JS `computeSocketMountMatrix` 1:1 误差 `< 1e-5` 校验、多 Primitive GLB 位级无损回写、双角色紧身低针织帽 `auto_extent_m` 自动放宽 `0.165 -> 0.20085 m` 零穿发、`POST/PATCH` 契约与 Lookbook 兼容)
  - `.venv/bin/python -m unittest Tests.test_accessory_sockets_027 Tests.test_accessory_runtime_027 -v` → **18/18 PASS**（`#027` 全量零退化）
- **Track B 前端与跨模块回归（合入后实测）**：
  - `.venv/bin/python -m unittest Tests/test_asset_manager_web_050.py Tests/test_garment_gen_web_051.py Tests/test_stage_ui_slim_060.py Tests/test_stage_consolidation.py Tests/test_accessory_multislot_web_061.py -v` → **27/27 PASS** (`4.300s`，验证 `web/player.js` 46 exports / `ZoetropeStage` 34 API / `ZoetropeAccessories` 11 冻结方法、Lookbook 10-call 旧契约、`100% <label for>` / 0 重复 ID / 0 正 `tabindex`、0 启动请求、Pass 0 `15/16` 属性、Pass 1 `8/8` 采样器)
- **无头 Chrome WebGL2 8 宫格实机视觉验收**：
  - `.venv/bin/python Tests/visual_qa_accessories_061.py --out-dir /Users/kael/.gemini/antigravity/brain/9d735e0d-c8f1-486a-846e-5e8b10b7171d/scratch` → **`status: "pass"`**（`63.23s`，`console_errors: []`，`failed_requests: []`，`sockets_count: 21`，`hat_envelope_poked_verts: 0` [小安 `209 -> 0`、公主 `546 -> 0`]，`panel5_ears_compressed: 1.0`，`fit_save_ok: true`，`lookbook_restore_count: 3`）
  - 主代理已对高分 8 宫格拼图逐张目视审查确认：双角色同时叠戴皇冠+左鬓星卡+左手魔法杖+内置眼镜/项圈全部贴合清晰；实时微调滑块歪斜 `-22°` + 缩放 `1.12x` + `PATCH` 持久化精准生效；紧身低针织帽经 `hat_envelope` 自动外撑后在小安（3D 狐耳自然折于帽檐下）与公主头上均紧密贴额、零穿发零浮空；Lookbook 完整还原 3 件叠戴饰品；Drawer 01 微调子面板排版整洁无遮挡。

### 2. 交付清单与知识沉淀
- 新增模块与测试：`web/accessory_controller.js`、`Tests/test_accessory_multislot_backend_061.py`、`Tests/test_accessory_multislot_web_061.py`、`Tests/visual_qa_accessories_061.py`
- 更新模块：`parts/accessory_sockets.py`、`pipeline/asset_store.py`、`server.py`、`web/asset_registry.js`、`web/asset_manager_controller.js`、`web/live_stage_controller.js`、`web/player.js`、`web/ui_bindings.js`、`web/index.html`、`web/styles.css`
- 知识库规范已沉淀：`kb/zoetrope_universal_accessory_multislot_and_fit_tuning_061_spec.md`
