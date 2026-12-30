---
title: Zoetrope 运维与批处理手册（Playbook）
description: Operational playbook for Zoetrope local Mac Metal GPU 640p reel baking,
  preview server startup, core unit test commands, and Live 2.0 one-click multi-character
  onboarding pipeline (scripts/add_character.py).
date: '2026-12-30'
---

# Zoetrope 运维与批处理手册（Playbook）

## 1. 本地 Mac Metal GPU 640p 多层衣橱灯筒烘焙标准配方
- **环境约束**：
  - 必须在沙盒外执行（`BypassSandbox: true`，主聊天窗提权），否则 macOS IOKit/Metal 设备枚举在沙盒内会触发 `SIGSEGV (exit 139)`；
  - 必须显式设置 `CYCLES_METAL_DISABLE_BINARY_ARCHIVES=1`（同时已在 `garments/bake_layered_reels.py` 顶部导入 `bpy` 前兜底），规避 Blender 5.0 macOS >= 15.4 Metal UAF 崩溃；
  - 多套灯筒必须**顺序逐套独立子进程执行**，防止 Metal GPU 显存争抢或 OOM。

### Step 1：Metal GPU 可用性 2 秒探针（严防静默回落 CPU）
```bash
CYCLES_METAL_DISABLE_BINARY_ARCHIVES=1 .venv/bin/python -c "import bpy, sys; prefs=bpy.context.preferences.addons['cycles'].preferences; prefs.compute_device_type='METAL'; prefs.get_devices(); devs=[(d.name, d.type) for d in prefs.devices]; print('CYCLES_DEVICES:', devs); sys.exit(0 if any(t=='METAL' for _, t in devs) else 2)"
```

### Step 2：单套 640p 转盘 / 动作烘焙命令模板（Apple M2 Max 约 13–14 分钟/套）
```bash
# 360° 16 视角伪连续转盘灯筒
CYCLES_METAL_DISABLE_BINARY_ARCHIVES=1 .venv/bin/python garments/bake_layered_reels.py \
  --character xiaoan --camera full_body --turntable-360 --cell-size 640 --register-index

# 标准 52 骨动作灯筒（idle_breathe / walk_casual / wave_hello / chin_rest / sip_tea / twirl_spin / sit_idle）
CYCLES_METAL_DISABLE_BINARY_ARCHIVES=1 .venv/bin/python garments/bake_layered_reels.py \
  --character xiaoan --camera full_body --action walk_casual --cell-size 640 --register-index
```

## 2. 本地 WebGL2 预览台启动
```bash
.venv/bin/python server.py
# 监听 http://127.0.0.1:18090/
```

## 3. 核心自动化测试套件
```bash
# Stage 3 后端 + 前端 + 多视角头模全量单测
.venv/bin/python -m unittest discover -s tests -p test_turntable_and_multi_action_backend.py -v
.venv/bin/python tests/test_turntable_and_multi_action_web.py -v
.venv/bin/python -m unittest -v Tests/test_multiview_head_pack_024.py

# 多角色注册表 + 前端能力门控 + 3D 头嫁接 & 一键追加 CLI 单测（#098–#100）
uv run python -m unittest -v Tests/test_multichar_registry_098.py Tests/test_multichar_frontend_099.py Tests/test_multichar_pipeline_100.py
```

## 4. Live 2.0 一键追加新角色管线（`scripts/add_character.py`）
- **配置模板**：复制 `assets/characters/character_spec_template.json` 为 `<char_spec.json>`，填写 `id`、`short_label`、`label`、`mannequin_preset`、`body_preset`、`colors` 与 `capabilities`（默认 `live_only`，跳过 2D 多视角精绘头与 640p 离线灯筒）。
- **注意**：涉及 Blender/bpy 步骤（`mannequin` / `live_assets` / `graft_head` / `sockets`）在 macOS 上需沙箱外运行；脚本会自动注入 `CYCLES_METAL_DISABLE_BINARY_ARCHIVES=1`。

```bash
# 1. 预检配置与完整执行计划（零副作用）
uv run python scripts/add_character.py --config <char_spec.json> --head-glb <head.glb> --dry-run

# 2. 方式 A：已有 Hunyuan3D / 外部完整 3D 精模头 GLB，一键全链路接入
uv run python scripts/add_character.py --config <char_spec.json> --head-glb <head.glb>

# 3. 方式 B：提供正/侧/背三视图，由管线调用 Colab Hunyuan3D-2mv 建头后一键接入
uv run python scripts/add_character.py --config <char_spec.json> \
  --front-image <front.png> --side-image <side.png> --back-image <back.png>

# 4. 方式 C：仅微调 head_graft 参数（发色阈值/五官框/缩颈/缩放）后秒级重嫁接与刷新肤色
uv run python scripts/add_character.py --config <char_spec.json> --head-glb <head.glb> --retune-head

# 5. 单独生成纯 Live 2.0 元数据（零 bpy / 零 Cycles 渲染）
uv run python garments/bake_layered_reels.py --character <char_id> --manifest-only --register-index

# 6. 清理非内置测试角色（拒绝删除 builtin xiaoan/kaelina）
uv run python scripts/add_character.py --unregister <char_id>
```
