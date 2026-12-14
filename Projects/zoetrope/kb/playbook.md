---
title: Zoetrope 运维与批处理手册（Playbook）
description: Operational playbook for Zoetrope local Mac Metal GPU 640p reel baking,
  preview server startup, and core unit test commands.
date: '2026-12-14'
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
```
