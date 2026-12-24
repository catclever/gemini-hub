---
id: frontend_web_workbench_and_pipeline_015
title: 前端 Web 工作台规划、音准可视化与后端管线打通
status: completed
priority: high
tags:
- frontend
- workbench
- pipeline
- handoff
session: conversation://3a95fcbd-19e8-4d77-8161-0070e3bbf47c
---

# 前端 Web 工作台规划、音准可视化与后端管线打通

## 任务目标与背景
承接已完成的全套后端原子能力，规划并搭建 Rameau 前端 Web 工作台（`frontend/`），同时打通后端 `worker.py` 完整异步管线。

### 交接背景（来自会话 conversation://9b1ec537-65ba-4f06-9bee-455defcf0637）
- **仓库与拓扑**：`PVE-Native`，GitHub 公开仓 `https://github.com/catclever/Rameau`，最新 `origin/main` Commit `342f1fe`（PVE 路径 `/root/Projects/Rameau`，Mac 通过 Mutagen 同步 `/Users/kael/Projects/Rameau`，不在 Mac 本地 init git）。
- **主题色**：勃艮第酒红 `#722F37`（配套 `#933C46`、铜绿 `#2F6E62`、暖纸白 `#FAF7F2`）。
- **测试基线**：PVE `uv run pytest` 全量 **90/90 passed**，`ruff check src tests` **0 errors**。

### 已就绪的后端独立接口（`/api/v1`）
- 系统与曲库：`GET /health`、`GET /songs`、`GET /songs/{id}`、`GET /songs/{id}/audio`（支持 Range）、`GET /jobs`、`GET /jobs/{id}`
- 双轨入库：`POST /songs/from-chordpro`、`POST /songs/from-audio`、`POST /songs/upload`
- 搜歌与洛雪（CT 107 `172.16.51.7`）：`GET /search/songs`（QQ 9502 / 网易云 9501 / YouTube yt-dlp / `all`）、`GET /music/resolve`、`POST /music/download`、`GET /music/lyric`
- 和弦与看谱：`GET /songs/{id}/chords?semitone_shift=N`、`POST /sheets/align`、`GET /songs/{id}/sheet?semitone_shift=N&capo=M&format=json|chordpro|text|html`
- 三乐器指法：`GET /chords/voicing?chord=...&instrument=guitar|ukulele|piano|all&include_svg=true`
- 清唱定调：`POST /align/vocal`、`POST /songs/{id}/align-vocal`（`crepe-tiny.onnx` + Subsequence DTW 跨八度折叠 / 色度兜底）
- 旋律与简谱：`POST /melody/jianpu`（可选 `Kim_Vocal_2.onnx` 人声分离 + 量化 + 首调简谱）
- 音准分析：`POST /analyze/intonation`、`POST /songs/{id}/analyze-intonation`（纯结构化 JSON + ~20Hz `contour_points`；`key_scale` 默认按 `A4=440Hz` 不自动补偿，`reference_dtw` 默认补偿）

### 用户已明确的交互与产品偏好
1. **和弦指法交互**：不要把整排指法卡片铺在谱面最前面，优先放在**和弦悬停浮窗（hover popover）+ 当前高亮和弦提示**，或默认折叠。
2. **搜歌源优先级**：CT 107 上 QQ 音乐（`tx`）命中率最高，前端默认优先 QQ 音乐。
3. **三行弹唱谱**：支持「和弦 + 首调简谱 + 歌词」切换显示；移调时首调简谱数字不变，仅更新 `1=<目标调>`；播放时实时高亮当前句/当前和弦并支持点击跳转。
4. **音准可视化**：基于后端返回的 `contour_points` 绘制交互式音高曲线（参考线 + 简谱刻度 + 准/偏着色）；可考虑提供「严格（25c）/ 练唱（35–40c）」容差档位切换。
5. **待打通管线**：目前 `worker.py` 仅串起了 `audio_io -> Chordino -> KeyAligner -> chords.json`，尚未串联 `lx://` 下载、LRC 歌词缓存、`Kim_Vocal_2.onnx` 人声分离、`vocal_pitch.npy` 与简谱自动入库，新对话需与公主一起规划前端架构（Vite + React/Svelte）、多页/工作台交互与管线串联节奏。

### 必读参考
- 项目铁律：`~/.gemini/Projects/Rameau/IRON_RULES.md`
- 知识库：`kb/architecture_and_topology.md`、`kb/pve_audio_stack_and_chordino.md`、`kb/pve_ct107_music_services.md`、`kb/crepe_onnx_pve_setup.md`、`kb/mdx_vocal_sep_pve_setup.md`
- 产品蓝图：`docs/design.md`、`docs/architecture.md`
- 待公主确认验收的遗留 `in_review` 卡片：`melody_quantizer_and_jianpu_012`、`vocal_intonation_analysis_013`

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 已确认架构与产品决策（2026-12-24）
1. **前端技术栈**：`Vite + React 19 + TypeScript + Tailwind CSS`（勃艮第酒红 `#722F37` / `#933C46`、铜绿 `#2F6E62`、暖纸白 `#FAF7F2`）。
2. **工作台布局形态**：一体化工作台（左侧可折叠曲库与双轨搜歌/入库栏 + 右侧「弹唱谱 / 音准练唱」双视图 + 底部吸底全局播放器；支持独立清唱测评）。
3. **后端管线策略**：先打通后端 `worker.py` 全管线，入库默认**极速模式**（`lx://` 下载+LRC缓存 → Chordino → 定调 → 秒出和弦与歌词谱），人声分离（`Kim_Vocal_2.onnx`）与音高/简谱（`crepe-tiny.onnx` + `melody_notes.json`）在工作台**按需点击触发**（独立 `extract_vocals_and_melody` 异步任务）。
4. **构建与部署**：开发期 Vite 反向代理 `/api` 到 PVE 后端；生产期 `vite build` 静态产物直接由 PVE FastAPI 同端口托管（单地址即开即用）。

## 分阶段拆解
- Phase 1：后端 `worker.py` 极速入库 + 按需人声/简谱任务 + `/stems/{stem}` + `chordpro` 看谱 + 曲目删除 + FastAPI 静态前端托管
- Phase 2：前端一体化工作台（曲库/QQ默认搜歌/上传/ChordPro、三行弹唱谱同步高亮、全局 Key/Capo 总线、和弦悬停浮窗+折叠迷你指法条、三轨播放器）
- Phase 3：交互式音准可视化工作室（麦克风录制/上传、`contour_points` 简谱刻度音高曲线、严格±25c/练唱±35-40c前端即时切换、唱一句定调）
- Phase 4：PVE 生产构建、同端口托管与端到端联调验收

## 验证结论
- **质量与功能验证**：
  - 后端单测与 Lint（PVE）：`/root/.local/bin/uv run pytest` **97 passed, 0 failed**；`/root/.local/bin/uv run ruff check src tests` **0 errors**。
  - 前端类型检查与生产构建（PVE Node 22）：`npx tsc --noEmit && npm run build` **0 errors**（1.69s 产出 `frontend/dist/index.html` 0.42 kB、`dist/assets/index-B-inpqq6.css` 43.50 kB、`dist/assets/index-DLMweHEx.js` 378.72 kB）。
  - PVE 端到端真实联调（5/5 全通）：SPA 同端口托管（`/` 200、静态 JS 378 KB、`/api/v1/nonexistent` 404）；CT 107 QQ 搜歌（`晴天 - 周杰伦` `lx://tx/0039MnYb0qxYhV`）；极速入库 **7.5s**（`G Major`→`A Major`、59 行歌词对齐、8 档 Capo 推荐）；ChordPro 看谱与三乐器 SVG 指法正常；按需 ONNX 人声分离 + 简谱 + `reference_dtw` 音准分析闭环 **13.5s**（`has_jianpu=True`、`1=G`、stems 200/200、108 `contour_points`）。
- **交付与环境流向**：
  - 子任务 `016`（Commit `93e4193`）、`017`（Commit `6a2bc42`）、`018`（Commit `77e7271`）已全部提交至 PVE `main` 并推送至 `origin/main`（`catclever/Rameau`），已同步记录运维命令至 `kb/playbook.md`。
