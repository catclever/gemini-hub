---
id: pm_board_instant_open_perf_161
title: 优化 PM 看板秒开缓存、动画错峰提层、侧栏探测与三列独立滚动
status: completed
priority: high
tags:
- performance
- gpu
- ux
- frontend
session: conversation://d4d8265a-22cb-43e5-b22a-f62d8a9b6cf3
---

## 背景与问题
用户在体验 PM 看板（`#159` 合并后）时反馈展开/收起动画存在轻微延迟/卡顿。代码诊断定位 4 处精确根因：
1. `fetchAndRenderData()` 每次打开先将 `boardNode.innerHTML` 清空为「正在拉取...」，再在 0.3s 下滑动画中途硬塞 3 列、65 张卡片（1,286 个 DOM 节点）导致掉帧。
2. `display: none` -> `display: flex` 后同帧同步 `void panel.offsetHeight` 并立刻设 `translateY(0)`，首帧未提交 GPU 合成层/壁纸纹理。
3. `togglePanel()` 调 `updateLayout(true)` -> `detectRightSidebar(true)` 全文档遍历 `.flex-col` 并逐个 `getBoundingClientRect()` 强制回流。
4. 3 个列容器缺少 `min-h-0` 导致被撑至 `2,891px`（面板高度 6 倍），GPU 需对 `112 万 px²`/列做 `blur(24px)`。

## 改造方案（①+②+③+④，仅修改执行目录 `/Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/panel_inject.js`）
1. **① Stale-While-Revalidate 按项目秒开缓存**：按项目名缓存 `{ tasks, path, signature }`；打开同一项目时若命中缓存且已渲染则保留现有 DOM，若切换项目/未渲染则立即用缓存渲染（不再闪「正在拉取...」）；后台静默 `fetch`，仅在签名实际变化时更新 DOM。顶部加一根极细的微光进度条指示后台刷新；仅首次无缓存时显示轻量骨架屏。
2. **② 动画期临时提层 + 错峰渲染**：
   - `display: flex` 后临时设置 `panel.style.willChange = 'transform'`，隔一帧 `requestAnimationFrame` 再设 `translateY(0)` 启动平滑下滑（保留中途取消/防竞态逻辑）。
   - 动画结束（`transitionend` + `340ms` 兜底）后立刻移除 `will-change`（恢复 `auto`/`''`），平时零显存占用。
   - 若后台 `fetch` 在展开动画进行中返回，延迟到 `transitionend`（或 `340ms` 兜底）后再 patch 看板 DOM，彻底消除动画中途插卡掉帧。
3. **③ 精简 `detectRightSidebar()`**：优先精准查询 `[data-testid="aux-pane-split"]`、`[data-side-panel-focus-scope]`、`aside`、`section` 等语义容器，彻底去掉宽泛的 `.flex-col` 全文档扫描；仅在无语义容器命中时才走窄范围兜底。
4. **④ 三列独立滚动 + 模糊面积瘦身**：外层网格加 `h-full min-h-0 overflow-hidden`，3 个列容器加 `h-full min-h-0 overflow-hidden`、内部卡片区 `flex-1 min-h-0 overflow-y-auto`（独立滚动）；外层 2 个高磨砂列 `blur(24px) saturate(160%)` 微调为 `blur(14px) saturate(150%)`，模糊面积从 `112 万 px²`/列骤降至可视区 `~18 万 px²`/列（-84%）。

## 验收标准
- 展开动画丝滑无明显掉帧，打开有缓存项目不闪「正在拉取...」；
- `panel.style.willChange` 在静置态为空/auto，仅动画期临时为 `transform`；
- 3 列高度被面板可视高度限制并各自独立滚动，模糊面积显著下降；
- `node --check` 与 Node 单元测试全部通过，CDP 线上复测无异常。

## 验证结论
### 1. 质量验证（单测 + 线上 CDP 实测）
- **语法与单元测试（复用 Dev 沙箱证据）**：
  - `node --check /Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/panel_inject_task_161.js`：通过（exit 0）。
  - `node /Users/kael/.gemini/antigravity/brain/b42c00c6-42e0-411f-9167-a554c2335d29/scratch/test_panel_inject_task_161.mjs`：**9 passed, 0 failed**。
- **热重载后线上 CDP 实测**：
  - `Uncaught exceptions`：**0**。
  - **④ 三列独立滚动 + 模糊瘦身**：单列尺寸从 `389×2891`（`1,123,833 px²`, `blur(24px)`）压至 **`389×440`（`171,035 px²`, `blur(14px)`，面积 -84.8%）**；`active`（`scrollH: 1482`）与 `completed`（`scrollH: 10649`, 174 张卡片）均在 `clientH: 378` 可视区内独立滚动，**174 张卡片 `cardsWithBlur: 0`**。
  - **② `will-change` 生命周期**：初始 `""` → 展开动画期 `"transform"` → 静止 `""` → 收起动画期 `"transform"` → 关闭后 `""` + `display: "none"` + `visibility: "hidden"`。
  - **① 秒开 SWR 缓存 + 微光同步条**：第二次打开 **10ms 内**即直接挂载全部 **174 张卡片**（`hasGrid: true`, `hasLoadingText: false`, `syncBarActive: true`），后台刷新完毕后 `syncBarActiveAfterSettle: false`。

### 2. 交付追踪
- 已由 `merger` 备份至 `web/panel_inject.bak.js` 并合并至 `/Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/panel_inject.js`（SHA-256 `bdecf1ccb2432640a0e05d5ec31a99f2a530d2fd9aa1936d2fbb3e0fc7f3630b`），已热重载生效。
- 待用户验收后标记 `#159`、`#160`、`#161` 为 `completed`。

### 3. 最终交付与推送记录
- **用户验收**：已确认通过。
- **Git 同步与推送**：已将 `web/panel_inject.js` 同步至 `/Users/kael/Projects/antigravity-leviosa`，随 `#159`、`#160` 一并提交 `339025c` 并推送至 `origin/main`（`48206d5..339025c`）。
