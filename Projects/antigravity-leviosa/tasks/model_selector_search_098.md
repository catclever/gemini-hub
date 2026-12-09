---
id: model_selector_search_098
title: 模型选择器扁平化极速搜索面板（方案 A）
status: completed
priority: high
tags:
- ui
- model-selector
- search
- taichi
session: conversation://8ed3fdc7-8a93-41ed-9e51-a288c19ec814
---

# 模型选择器扁平化极速搜索面板（方案 A）

## 任务目标与背景
为 Antigravity 模型选择器新增扁平化极速搜索与思考深度胶囊面板（方案 A），彻底消除 2～3 层级联悬停菜单操作痛点。

## 核心架构与交互设计
1. **数据与原生切换通路**：通过 `getLatestCommittedFiber` 从 `[data-testid="model-selector-trigger"]` 向上读取 ModelSelector Context Provider（`memoizedProps.value` 含 `setSelectedModel`、`modelOptions`、`effortIndex`、`groups`、`orchestratorPick`、`orchestratorPlanners`、`orchestratorPlannerIndex`、`orchestratorDefaultPlanner`、`lockedReason`、`setIsOpen`）。
   - 切换普通模型：`provider.setSelectedModel(option)`
   - 切换 Orchestrator + 规划器：`provider.orchestratorPick?.select?.(plannerOption.value)` + `provider.setSelectedModel(canonicalOrchestratorOption)`
2. **唤起方式**：
   - 捕获阶段拦截 `[data-testid="model-selector-trigger"]` 的 `pointerdown`/`mousedown`/`click` 直接打开 Leviosa 面板（锁定态时放行/提示 `lockedReason`）；
   - 全局快捷键 `Cmd+Shift+M`（macOS）/ `Ctrl+Shift+M` 随处开关；
   - 面板右上角提供「原生菜单」按钮，通过 `provider.setIsOpen(true)`（兜底 `bypassNative` + click）无缝打开官方菜单。
3. **双态高效交互**：
   - **搜索态**：弹出自动聚焦输入框，支持多关键词与简写模糊搜索（如 `neon xh`、`carb h`、`orch neon`、`opus m`、`flash`、`hyd`、`gpt`），将全部 27 个普通模型 + Orchestrator 规划器组合拍平展示，`↑↓` / `Enter` 一键切换。
   - **浏览态（空搜索词）**：顶部展示「⭐ 置顶 / 最近使用」（`localStorage` 持久化，支持星标一键置顶/取消）；下方按基座分组一行展示，右侧平铺 `[L] [M] [H] [XH]` 深度胶囊按钮（以及 Orchestrator 专属分组/行），鼠标 1 次点击直达任意基座+深度，并清晰标识当前选中项、`New`/`Leaving Soon` 标签及配额耗尽提示。
4. **工程规范与防坑约束**：
   - 执行目录严格限定在 `/Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/`（新建 `model_search.js` 并接入 `main.js`）；
   - 全局单例挂载 `document.body` + `position: fixed; z-index: 999999`，通过 `getBoundingClientRect()` 向上锚定并做视口夹紧；
   - 注入高优先级 ID 作用域 `<style id="leviosa-model-search-style">`，显式覆写 `background.js` 对 `input` 和 `button:hover` 的全局 `!important` 规则；
   - 纯 ES Module 严格模式，隔离 IME (`e.isComposing`)、`keydown`/`keyup` 冒泡及 `mousedown` 焦点抢夺；
   - rAF 节流持续 `MutationObserver` + `window.__leviosaModelSearchCleanup` 热重载清理钩子。

## 参考知识库
- `~/.gemini/Projects/antigravity-leviosa/kb/dom-manipulation.md`
- `~/.gemini/Projects/antigravity-leviosa/kb/cdp_direct_debugging.md`
- `~/.gemini/Projects/antigravity-leviosa/kb/graveyard/kb-trigger-silent-crash-and-clipping.md`
- `~/.gemini/Projects/antigravity-leviosa/kb/graveyard/dom_injection_loose_regex_and_scope_bleeding.md`

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论（等待用户最终验收）
- **沙盒语法与单测（由 `dev` 单次执行复用）**：`node --check` 校验 `model_search.js` / `main.js` 草案退出码 `0`；ESM 单测脚本 `test_model_search_098.mjs` **10 passed, 0 failed (10/10)**，覆盖 27 模型 + 13 Orchestrator 规划器归一化、`model === 0` 默认规划器回退、多词/别名/缩写搜索（`neon xh` / `n4x` / `c4h` / `a4m` / `orch carb m` / `编排 超高` 等）、排序权重、防跨段误匹配、`localStorage` 偏好去重与容错、React 双缓冲 Fiber 提取及双回调切换逻辑。
- **线上 CDP 无刷热加载冒烟实测**：`debug_probe.js --eval` 动态导入 `http://127.0.0.1:9216/src/apps/com.google.antigravity/web/model_search.js` 成功，`loadedOk: true`，`triggerMarked: "1"`，`normalRows: 8 / orchestratorRows: 4 / flatEntries: 37`，浏览态渲染 `12 行 / 36 颗深度胶囊`，`input` 计算样式成功隔绝 `background.js` 全局覆写，输入 `orch carb h` 精准命中 `Orchestrator · Gemini 4 Carbon · High`，`Esc` 正常关闭。
- **运行目录交付路径**：`/Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/model_search.js`、`/Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/main.js`（已备份 `main.bak.js`；尚未同步至 Git 仓库，待验收后执行）。

## 布局迭代验证（三段折叠 + 贴底搜索栏）
- **沙盒单测（由 `dev` 单次执行复用）**：`node --check` 退出码 `0`；ESM 单测 `test_model_search_098.mjs` **12 passed, 0 failed (12/12)**，新增 `partitionBrowseRows` 完整覆盖首开种子行、置顶/MRU 去重与深度胶囊保留、上次使用深度默认回显及搜索态仅显示命中项断言。
- **线上 CDP 无刷热加载实测**：
  - 默认折叠态：`placement: "above"`，总尺寸 `376 × 255px`（距触发按钮顶部 `761px` 仅 `8px` 间距），`searchBarIsAtBottom: true`（搜索栏 `y=714..753` 紧贴底部）；
  - 三段结构：上段 `最近模型`（直接含内联深度胶囊）、中段 `▸ 展开其他模型 (7)`（点击展开至 `12 行 / 380px` 且 `inputStillFocusedAfterExpand: true`）、下段 `ORCHESTRATOR`（全部 4 组编排器模型）；
  - 搜索态（`neon xh`）：仅展示 `命中 2 项`（无最近模型与折叠按钮），面板自动向下贴底收缩至 `121px`，`Esc` 正常关闭。
- **更新文件**：`/Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/model_search.js`（旧版已备份至 `model_search.bak.js`）。

## 混排最近模型 + 双折叠组迭代验证
- **沙盒单测（由 `dev` 单次执行复用）**：`node --check` 退出码 `0`；ESM 单测 `test_model_search_098.mjs` **12 passed, 0 failed (12/12)**，验证普通与编排器按 `${kind}:${baseId}` 共存混排（上限 4 项 + 完整深度胶囊）、活跃编排器置顶可见及两组完整返回。
- **线上 CDP 无刷热加载实测**：
  - 默认折叠态：`376 × 264px`，`searchBarIsAtBottom: true`；顶部 `最近模型` 混排展示 4 行（`ORCH Gemini 4 Carbon`、`Gemini 4 Carbon`、`ORCH Gemini 4 Neon`、`Gemini 4 Neon`，均带完整 `L/M/H/XH` 胶囊）；
  - 双折叠组：`▸ 全部模型 (8)` 与 `▸ 编排器模型 (4)` 默认均收起，分别点击可原地展开（`376px` / 上限 `400px`）且 `focusKeptAfterOrch: true`；
  - 搜索态（`carb h`）：`togglesCount: 0`，仅展示 `命中 2 项`（`Gemini 4 Carbon · High` 与 `Orchestrator · Gemini 4 Carbon · High`），面板自动贴底收窄至 `146px`，`Esc` 正常关闭。
- **更新文件**：`/Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/model_search.js`（旧版备份于 `model_search.bak.js`）。

## 纯图标双按钮 + 原生风格配额窗口验证
- **沙盒单测（由 `dev` 单次执行复用）**：`node --check` 退出码 `0`；ESM 单测 `test_model_search_098.mjs` **15 passed, 0 failed (15/15)**，新增 `getQuotaRingMetrics`、`formatResetCountdown`（兼容 BigInt/string/number/ISO）、`normalizeQuotaSummary`（原生响应与 `modelOptions` 兜底）及 `extractCloudCodeService` BFS 探测断言。
- **线上 CDP 无刷热加载实测**：
  - 底部搜索栏右侧两颗按钮均严格为 `28×28` 纯 SVG 图标（`quotaBtnIconOnly: true`、`nativeBtnIconOnly: true`）；
  - 点击配额图标后搜索面板自动收起并打开 `#leviosa-model-quota-overlay`（`document.body` 单例、`400 × 460px`），成功直连 `cloudCodeService.retrieveUserQuotaSummary` 渲染 `Gemini Models`（周限额 `34%` / 5h 限额 `97%`）与 `Claude and GPT models`（`100%` / `100%`）两张原生风格卡片、精确刷新说明及 `32×32` 环形进度条；
  - `Esc` 正常关闭（`quotaClosedAfterEsc: true`）。
- **更新文件**：`/Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/model_search.js`（旧版备份于 `model_search.bak.js`）。

## 统一「全部模型」折叠栏 + 多选标签迭代验证
- **沙盒单测（由 `dev` 单次执行复用）**：`node --check` 退出码 `0`；ESM 单测 `test_model_search_098.mjs` **16 passed, 0 failed (16/16)**，新增 `filterUnifiedBrowseRows` 四态组合验证（全选 12、仅单模型 8、仅编排 4、全不选 0）。
- **线上 CDP 无刷热加载实测**：
  - 默认折叠态：`376 × 237px`，唯一 `28px` 折叠栏单行展示 `▸ 全部模型 (12)` + 右侧多选标签 `单模型` / `编排`（默认均 `aria-pressed="true"`，`y=686, h=20` 完美齐平）；
  - 多选联动：取消 `编排` 自动展开为 `▾ 收起全部模型 (8)` 且 `focusKept: true`；切至仅选 `编排` 显示 `▾ 收起全部模型 (4)` 且展开区内 4 行编排模型均带 `ORCH` 标签；`Esc` 正常关闭。
- **更新文件**：`/Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/model_search.js`（旧版备份于 `model_search.bak.js`）。

## 精简原生配额弹窗迭代验证
- **沙盒单测（由 `dev` 单次执行复用）**：`node --check` 退出码 `0`；ESM 单测 `test_model_search_098.mjs` **17 passed, 0 failed (17/17)**，新增 `formatCompactBucketLabel` 与 `normalizeQuotaSummary` 精简标签（`Weekly limit`/`5h limit`）及无 `resetTime` 保持单行断言。
- **线上 CDP 无刷热加载实测**：
  - 弹窗尺寸由 `400×460px` 精简至 **`256×220px`**（顶部工具条 `30px`，无外框卡片 `hasCardBoxes: 0`、无底部免责声明 `hasFootnote: 0`）；
  - 1:1 还原原生网格行与 **`16×16`** 圆形进度环：`Gemini Models`（`Weekly limit · 34% left / Resets in 4d 16h`、`5h limit · 95% left / Resets in 2h 42m`）与 `Claude and GPT models`（`Weekly limit · 100% left`、`5h limit · 100% left`，单行无多余换行）；
  - `Esc` 正常关闭。
- **更新文件**：`/Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/model_search.js`（旧版备份于 `model_search.bak.js`）。

## 双面板并列 + 联动关闭迭代验证
- **沙盒单测（由 `dev` 单次执行复用）**：`node --check` 退出码 `0`；ESM 单测 `test_model_search_098.mjs` **18 passed, 0 failed (18/18)**，新增 `computeSideBySideQuotaPos` 验证右贴、右边界自动左贴、窄视口夹紧及 `above` 底齐/`below` 顶齐定位。
- **线上 CDP 无刷热加载实测**：
  - 双面板并列共存：`bothOpen: true`、`quotaBtnActive: true`、`inputStillFocused: true`；
  - 精确几何对齐：模型面板 `right=792, bottom=754`，配额小窗 `x=800, w=256, h=220, bottom=755`（水平间距精确 `8px`，底部基准线对齐误差 `1px`）；
  - 配额顶栏已移除返回按钮，仅留 `刷新实时配额` 与 `关闭`；点击配额窗内部不误关模型面板（`bothOpenAfterQuotaClick: true`），选模型 / `Esc` / 点击外部同步关闭两面板（`bothClosedAfterEsc: true`）。
- **更新文件**：`/Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/model_search.js`（旧版备份于 `model_search.bak.js`）。

## 分区顺序调整验证（「全部模型」置上，「最近模型」置下）
- **改动位置**：`/Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/model_search.js`
  - `.lms-all-models-group` 由上分隔线改为下分隔线（`margin-bottom: 4px; padding-bottom: 4px; border-bottom: 1px solid rgba(255, 255, 255, 0.07)`）。
  - `renderBody()` 浏览态渲染顺序调整为先渲染「全部模型」折叠栏，再渲染「最近模型」使其紧贴底部搜索栏。
- **验证结果**：
  - `node --check /Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/model_search.js` 退出码 `0`。
  - 线上 CDP 无刷热加载实测：折叠态 `allGroupRect (y=628..661)` → `recentSecRect (y=665..710)` → `headerRect (y=714..753)`，`allAboveRecent: true`、`recentAboveHeader: true`；展开后仍保持 `allAboveRecentExpanded: true` 且 `closedAfterEsc: true`。

## 最终交付与同步流向记录（`常用模型` 改名 + Git 发布）
- **文案优化验证**：已将底部推荐组标题由 `最近模型` 改为 `常用模型`，`node --check` 退出码 `0`；线上 CDP 无刷热加载实测 `sectionHeaderText: "常用模型"`、`allGroupText: "▸ 全部模型 (12)"`、`closedAfterEsc: true`。
- **双库同步与 Git 推送**：
  - 仅同步交付 `web/model_search.js`（SHA-256 `1034976c7e599d301a15095bffa82aa8ff19fbfa1a41fc5adb964098b7d19dfb`）与 `web/main.js`（SHA-256 `2044d45407e551acf112f30cc1cc2025ae969faf1ddf607d71ee2ec07905598d`）至 `/Users/kael/Projects/antigravity-leviosa`，仓库原有 4 个未提交改动文件（`web/history_view.js`、`web/project_opener.js`、`web/project_permissions.js`、`web/topbar_color.js`）保持原样未动；
  - Commit SHA: **`3e4ee13`**（`feat(model-search): add flattened model search popover and side-by-side quota panel (#098)`）；
  - 推送目标：`origin/main`（`https://github.com/catclever/antigravity-leviosa.git`，`711759e..3e4ee13 main -> main`）。
