---
title: 主庭院 36F 集成、PsyGardenBridge 协议与 Botanist Studio 360° 工坊架构
description: 路线 1（主庭院 36F 混编自动集成、中文图鉴手植、植物点选详情卡、window.PsyGardenBridge 双向通信协议）与路线
  3（Botanist Studio 360° 立体转盘工坊 REST API 与前端预览台）架构与接口契约。
date: '2026-11-24'
---

## 1. 主庭院 360° 36F 立体转盘集成与混编庭院 (`godot/Garden.gd`, `godot/Plant.gd`)

- **注册表自动装载**: `Garden._ready()` 延迟并加载 `assets/turntable_lab/video36_index.json`（`_load_video36_registry()` -> `video36_by_id`），通过 `_initial_garden_auto_seeded` 与 `_upgrade_active_plants_to_video36()` 防护异步 HTTP 返回顺序：无论 `manifest.json` 或 `video36_index.json` 谁先返回，常规 36 株混编庭院均可确保优先播撒已发布的 36F 物种（上限 6 株，当前包含 `plant_0000`、`plant_0003`、`plant_0005`、`plant_0177`）并保留严格 `can_place_plant` 非重叠校验，其余物种沿用 3 层静态切片。
- **缩放与占地换算**: `_attach_video36_to_plant()` 将 1024px 级 `manifest` 的 `root_width` 按 `atlas_root_w = root_w * (atlas_crown_h / max(raw_h, 1.0))` 换算到 `220x220` 雪碧图格子尺度，保持 2.5D 椭圆占地完全一致。
- **选中高亮与手植预览**: `Plant.gd` 新增 `plant_uid`、`golden_sentence`、`custom_tint_color`、`is_selected`（底部绘制金色选区外环）、`set_custom_tint()` 与 `hit_test_screen()`；`Garden.gd` 在常规模式下允许左键点击/长按（`>= 350ms`）拾取植物（`pick_plant_at_screen_pos` / `_select_plant`），并在 `planting_species_id != ""` 时在 `_draw_zen_ground()` 实时绘制绿/红 2.5D 椭圆落点预览。
- **Strict ASCII 与保护文件约束**: `godot/Garden.gd` 与 `godot/Plant.gd` 保持纯 ASCII（Godot WebGL 不含中文字体），`LAB_ASSET_VER = "047"`；`src/styles.css`、`src/assets/plants/manifest.json`、`tools/root_anchor_calibrator.py` 严禁改动。

## 2. `window.PsyGardenBridge` 双向通信协议（供路线 2 对话玩法集成）

宿主页面 [`src/light_demo.html`](../../src/light_demo.html) 对外暴露 `window.PsyGardenBridge`，封装 Godot `JavaScriptBridge`（`window.__psyGardenGodotCommand`）与 `window.postMessage`（UTF-8 Base64 `Marshalls.utf8_to_base64` -> `TextDecoder` 解码，不丢中文 `golden_sentence`）。页面同时派发全局 `CustomEvent("psygarden:event", { detail: rawMsg })`。

### JS -> Godot 指令 API
| 方法 | 底层 `type` | 参数 (`payload`) | 说明 |
| :--- | :--- | :--- | :--- |
| `PsyGardenBridge.isReady()` | — | — | 返回 Godot 是否已发送 `godot_ready`（未就绪前指令自动入队并在 `godot_ready` 时冲刷） |
| `PsyGardenBridge.send(type, payload)` | 自定义 `type` | `object` | 发送任意指令到底层 `Garden.handle_bridge_command()` |
| `PsyGardenBridge.spawnPlant(opts)` | `spawn_plant` | `{ plant_id, courtyard_x?, courtyard_y?, golden_sentence?, tint_hex?, height_px?, uid?, force? }` | 在指定庭院坐标或随机空位种植，支持 36F 与静态全品类植物、金句归档与色彩染色 |
| `PsyGardenBridge.setPlantingMode(plantId)` | `set_planting_mode` | `{ plant_id }` | 进入手植落点模式；传 `""` 退出 |
| `PsyGardenBridge.clearGarden()` | `clear_garden` | `{}` | 清空当前庭院全部植物与占地记录 |
| `PsyGardenBridge.randomGarden(count)` | `random_garden` | `{ count }` | 随机生成 `count` 株庭院（默认 36，混入已发布 36F 物种） |
| `PsyGardenBridge.setOrbit(angleDeg, snap)` | `set_orbit` | `{ angle_deg, snap }` | 旋转庭院视角（36F 植物同步切换 36 帧朝向） |
| `PsyGardenBridge.setWeather(preset)` | `set_weather` | `{ preset }` | 切换天气：`day` / `sunset` / `night` / `dark` |
| `PsyGardenBridge.getState()` | `get_state` | `{}` | 返回 Promise，解析为 `{ ok, orbit_deg, mode, plant_count, planting_species_id, video36_ids, plants }` |
| `PsyGardenBridge.on(eventType, handler)` | — | 事件名或 `'*'` | 订阅 Godot 事件，返回取消订阅函数 |

### Godot -> JS 事件列表 (`source: "psy_garden_godot"`)
- `godot_ready`: `{ version }`
- `video36_ready`: `{ ids }`
- `plant_selected` / `plant_long_press`: `{ uid, plant_id, display_name, scientific_name, plant_type, growth_habit, botanical_height_m, brief, is_video36, screen_x, screen_y, courtyard_x, courtyard_y, visual_height, fp_w, fp_h, golden_sentence }`
- `selection_cleared`: `{}`
- `planting_mode_changed`: `{ plant_id }`
- `hand_plant_result`: `{ ok, reason?, plant_id?, ... }`
- `plant_placed`: 含完整 `_build_plant_payload(p)` + `ok: true`
- `garden_cleared` / `garden_randomized` / `state_snapshot`

## 3. Botanist Studio 360° 立体转盘工坊 (`tools/botanist_studio.py`, `tools/plant_video36_pipeline.py`)

- **并发服务器**: 升级为 `ThreadingStudioServer(socketserver.ThreadingTCPServer)`，支持后台异步生成任务期间页面正常轮询与静态资源访问。
- **REST API**:
  - `GET /api/video36/list`: 聚合 `manifest.json`、生成跑批目录 (`tools/candidates/video36_runs/<id>`)、图集目录 (`src/assets/turntable_lab/<id>_video36`)、`video36_index.json` 发布状态及任务进度。
  - `GET /api/video36/file/<plant_id>/<filename>`: 受白名单（`VIDEO36_FILE_ALLOWLIST`）与路径段校验保护，按 MIME（`.webp`, `.mp4`, `.jpg`, `.png`, `.json`）返回预览图及图集。
  - `POST /api/video36/run`: 触发后台 `plant_video36_pipeline.py` 任务（支持 `stages`: `prep`/`video`/`atlas`/`all`、`mode`: `2half`/`4quarter`、`key_mode`、`force`、`mirror_q0_for_270`），同 `plant_id` 运行中返回 `409` 锁冲突，正常返回 `202`。
  - `GET /api/video36/jobs` / `/api/video36/jobs/<job_id>`: 返回任务状态与尾部 80 行实时日志 `log_tail`。
  - `POST /api/video36/publish`: 非破坏性切换 `metadata.json` 中的 `published` 布尔值，并调用 `plant_video36_pipeline.rebuild_video36_index()` 重建 `video36_index.json`（保留 `atlas_36.webp` 物理文件）。
- **工坊 UI (`<dialog id="video36Dialog" closedby="any">`)**: 资产区支持 `🔄 360° 转盘` 筛选与卡片级 `🔄 36F工坊` 入口；弹窗内置 HTML5 `<canvas>` 36 帧旋转预演/角度拖动与红色枢轴+占地椭圆叠加、轴心追踪指标与阶梯式生成日志。
