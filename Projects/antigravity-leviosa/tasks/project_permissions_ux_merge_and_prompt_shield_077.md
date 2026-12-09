---
id: project_permissions_ux_merge_and_prompt_shield_077
title: 优化项目权限顶栏命中提示、极简药丸视图、首层公共祖先路径合并与确认框纯盾牌快捷注入
status: completed
priority: high
tags:
- permissions
- ux
- taichi
- frontend
session: 86690a80-ace4-4152-8cb5-e2484f01d735
---

# 优化项目权限顶栏命中提示、极简药丸视图、首层公共祖先路径合并与确认框纯盾牌快捷注入

## 任务目标与背景
针对项目级权限控制（`web/project_permissions.js`）落地 5 项体验与功能升级：
1. **顶栏小盾牌正下方命中提示（Top-Anchored Hit Toast）**：将 `#leviosa-perm-toast` 从右下角改为锚定在顶栏 `#leviosa-topbar-project-perm-btn` 正下方（`rect.bottom + 6px`），滑入动效自上而下，心智与顶栏小盾牌完全一致。
2. **极简命中提示内容**：移除命中的具体规则（`reason`），仅展示 **项目名**（`🛡️ <项目>`）、**简写规则类型**（`read` / `write` / `url` / `command` / `mcp`）以及 **实际访问的文件或目标**（清理 `file://` 并保留文件名的智能中间截断）。
3. **双面板纯色药丸徽标 + 裸路径视图**：在顶栏快速面板与项目设置面板中彻底移除字面的 `ALLOW` / `DENY` 文本，仅通过药丸背景色（绿/红）+ 前置 `✓` / `×` 图标体现允许/拒绝；药丸文案简写为 `read` / `write` / `url` / `command` / `mcp`，其后仅展示剥离外层函数包裹后的具体路径/模式；同步适配原地编辑器与顶部添加栏。
4. **同动作父路径探测与首层公共祖先合并（含二次确认）**：不绑定项目目录，仅按路径结构对同 `(mode, action)` 的路径类规则（`read_file` / `write_file` / `read_url`）执行自底向上前缀树扫描，遇到**第一个（最深）公共祖先**（满足 ≥2 条未合并规则汇聚或已有祖先规则覆盖子路径）即停止向上冒泡，并拦截 `/`、`/Users`、`$HOME` 等过宽根目录及跨域名合并；点击按钮先探测并展开内联二次确认预览框（支持分组勾选与取消/确认）后再持久化。
5. **原生权限确认框 `in this conversation` 右侧纯盾牌快捷按钮**：在聊天流 `ask_permission`（`MWc` / `j0`）确认框中，仅当会话所属项目已开启项目权限（`projConfig.enabled === true`）时，在 `in this conversation` 选项右侧作为 `<label>` 同级元素注入一个**无文字纯盾牌图标按钮**；点击等价于选中 `this conversation` 并自动点击提交（`Submit`），同时将该权限规则去重写入项目权限 `allow` 集合。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 实现与联调总结
已在本地执行工作区 `/Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/project_permissions.js`（原文件已备份至 `web/project_permissions.bak.js`）完成全部 5 项体验与功能升级，并已在当前打开的 Antigravity 窗口原地热重载生效：

1. **顶栏小盾牌正下方命中提示（`showAutoApproveToast`，`L1356-L1430`）**：
   - 将 `#leviosa-perm-toast` 由右下角重定位至 `#leviosa-topbar-project-perm-btn` 正下方（`rect.bottom + 6px`），采用自上而下微动效（`translateY(-6px) -> 0`），与顶栏小盾牌心智完全统一。
2. **极简三要素命中提示内容（`approveWaitingStepRpc` `L1268` + `formatToastTarget` `L197-L264`）**：
   - 彻底剔除命中的具体规则（`reason`），仅展示 **项目名**（`🛡️ <项目>`）、**简写动作胶囊**（`read` / `write` / `url` / `command` / `mcp`）与 **实际访问目标**（自动剥离 `file://`、URL 解码并保留完整文件名的智能中间截断）。
3. **双面板纯色药丸徽标 + 裸路径展示（`renderPermissionConfigControls` `L1820-L1979` & `openInlineGrantEditor` `L2335-L2437`）**：
   - 顶栏快速面板与项目设置面板彻底移除字面 `ALLOW` / `DENY` 文字，仅以绿/红药丸底色 + 前置 `✓` / `×` 呈现允许或拒绝，药丸文案简写为 `read` / `write` / `url` / `command` / `mcp`（同步在 `matchGrantList` 兼容 `read_url` 统一匹配 `read_url` / `execute_url` / `download_url`）；
   - 药丸右侧仅展示剥离外层函数包裹后的具体路径/模式，点击药丸仍可一键切换允许/拒绝，点击路径原地编辑裸路径并防双重包裹写回磁盘；顶部添加栏同步精简为 `[✓|×]` + `[read|write|url|command|mcp]`。
4. **同动作首层公共祖先停止合并（含二次确认，`detectMergeableGrantGroups` `L456-L633` & `L2176-L2316`）**：
   - 不耦合项目目录，按 `(mode, canonicalAction)` 对路径类规则（`read_file` / `write_file` / `read_url`）构建自底向上前缀树（Post-Order Trie），在**第一个（最深）公共祖先**汇聚即标记 `consumed` 停止冒泡，并内置 `isSafeFilesystemMergeDir`（`L348-L368`）拦截 `/`、`~/`、`/Users/<user>` (`$HOME`)、`/private/tmp` 等过宽根目录及跨域名合并；
   - 双面板规则头部均新增 `🪄 合并路径` 按钮，点击先探测并展开受轮询保护（`data-merge-preview-open="true"`）的内联二次确认预览框，支持按组勾选确认或取消。
5. **原生权限确认框 `this conversation` 右侧纯盾牌快捷按钮（`maintainPermissionPromptButtons` `L2775-L2985`）**：
   - 基于 React Fiber（`MWc` `permissionSpec.resource` / `j0` `toolName === 'ask_permission'`）精准识别权限确认框，严防污染 `ask_question` 或普通单选框；
   - 严格校验当前会话所属项目是否已开启项目权限（`projConfig.enabled === true`），关闭时不注入并在切换关闭时自动移除；
   - 在 `in this conversation` 选项右侧作为 `<label>` 同级元素挂载 **零文字纯 SVG 盾牌按钮**（零冲突兼容 Radix Tooltip 与双击提交插件），点击一键将该规则加入项目 `allow` 集合落盘，同时自动选中 `this conversation` 并触发 `Submit` 提交。

## 验证结论
- **质量验证**：
  - 语法检查：`node --check /Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/project_permissions.js` 退出码 `0`（3113 行）。
  - 算法边界单测与 CDP 实机校验：通过 CDP 端口 `9222` 热重载 Taichi 模块（`http://127.0.0.1:9216/src/apps/com.google.antigravity/web/project_permissions.js`）并实测验证：
    - 面板 Chip 实测输出 `pillText: "✓ write" / "✓ read"`、`bareText: "/Users/kael/..."`，`hasLiteralAllowDeny: false`、`hasWrappedTextDisplayed: false`、`hasMergeBtn: true`；
    - `Illmined` 7 条 `write_file` 规则合并实测精准停在 `.../daa5c432/`（4->1）与 `.../5db5c644/`（3->1），跨目录 `$HOME` 边界测试返回 `0` 组（绝不合并至 `/Users/kael/`）；
    - `ask_permission` 模拟节点实测仅在开启项目权限时于 `<label>` 右侧同级生成 1 个零文字纯 SVG 盾牌按钮（`textContent: ""`, `hasSvg: true`, `insideLabel: false`），`ask_question` 节点注入数为 `0`。
- **交付留痕**：
  - 本地运行环境文件 `/Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/project_permissions.js` 已更新并热重载生效（旧版备份于 `web/project_permissions.bak.js`），等待验收确认后执行版本库同步。

### 细节优化：统一所有药丸徽标固定尺寸（2026-11-11）
- 在 `ensureStylesInjected`（`L1558-L1576`）新增通用样式类 `.leviosa-perm-action-pill`（`box-sizing: border-box; width: 72px; min-width: 72px; max-width: 72px; height: 20px; padding: 0; display: inline-flex; align-items: center; justify-content: center; font-family: ui-monospace, ...`），同步覆盖规则列表药丸（`L1974`）、合并确认预览框药丸（`L2233`）与顶栏命中轻提示药丸（`L1411`），使 `url` / `mcp` / `read` / `write` / `command` 不受字符长短影响，全部严格锁定为 `72px × 20px`，右侧路径列实现垂直精准对齐。

### 细节优化：原地编辑锁定动作类型并收缩为首字母胶囊（2026-11-11）
- 在 `openInlineGrantEditor`（`L2355-L2447`）中移除动作类型下拉框 `select[data-inline-action]`，并在保存时锁定原始动作类型（`buildNormalizedRuleFromInput(val, lockedAction, false)`），禁止编辑态修改动作类型；
- 编辑态左侧徽标自动从 `72px` 收缩为 `24px × 20px` 的单首字母胶囊（`r` / `w` / `u` / `c` / `m`，以绿/红底色区分允许/拒绝，点击仍可切换允许/拒绝），将近 `100px` 横向空间全部释放给右侧路径编辑框。

### 细节优化：移除合并提示括号文案 + 按项目维护拒绝合并父目录列表（含天花板屏障，2026-11-11）
1. **合并确认框标题精简**：移除 `（在首层公共祖先处停止，请确认）`，精简为 `🪄 检测到 N 组可合并父路径：`（`web/project_permissions.js` `L2378-L2380`）。
2. **后端按项目持久化 `rejectedMergeDirs`**（`worker/project_permissions_api.js` `L144-L191`, `L512-L559`）：
   - 在每个项目的 `~/.gemini/config/projects/<id>.json`（`taichiRejectedMergeDirs`）与 `~/.gemini/antigravity/project_permissions.json`（`projects[id].rejectedMergeDirs`）按项目独立持久化拒绝合并的父目录列表，支持普通 `save` 缺省无损保留以及清空最后一条归零。
3. **天花板屏障语义（Ceiling Barrier）**（`detectMergeableGrantGroups`，`web/project_permissions.js` `L513-L704`）：
   - 当某个公共祖先目录被拒绝时，其更深层的子目录仍可正常合并；但到达该被拒绝目录时自动拦截并消费子树内未合并规则，严禁跨过该屏障继续向更上层父目录合并。
4. **双触发拉黑与恢复管理闭环**（`web/project_permissions.js` `L2011-L2015`, `L2288-L2565`）：
   - 合并预览框每组右侧提供独立 `🚫 不再合并` 按钮一键拉黑并实时刷新候选；取消勾选某组后点击 `✓ 确认合并` 亦自动将未勾选组的父目录加入该项目拒绝列表（点底部 `取消` 仅关闭不拉黑）；
   - 当项目存在已屏蔽父目录时，规则区头部显示 `🚫 已屏蔽 N` 徽标按钮，点击可随时查看并逐条点击 `恢复`。
- **验证留痕**：直接复用 `dev` 子代理 10 组隔离单测全量 PASS 结果（Worker 存取/清空 + 4 组天花板屏障断言 + UI 基准校验），并通过 CDP 热重载实机验证 `workerOk: true, hasRejectedField: true`。

### 细节优化：屏蔽父目录入口精简为极低调无文字纯图标（2026-11-11）
- 在 `web/project_permissions.js`（`L1630-L1656`, `L2038-L2045`, `L2424-L2433`）新增 `.leviosa-perm-muted-icon-btn`（`20px × 20px` 低饱和灰石板色描边透明背景、`opacity: 0.72`），将规则区头部的已屏蔽父目录入口与合并候选行右侧的单组屏蔽按钮统一替换为**无文字、无红色高亮的极简纯单线禁用 SVG 图标**（数量与说明仅在悬浮 Tooltip 显示），并将已拒绝目录面板底色从红色调降为克制的中性灰（`L2330-L2338`）。

### 细节优化：移除面板底部常驻提示文案（2026-11-11）
- 在 `web/project_permissions.js`（`L1657-L1659`, `L2100-L2101`）中彻底移除面板底部的 `💬 点击任意规则可直接原地修改 · 本次已自动放行 X 次` 常驻提示，并为 `[data-status-msg]` 增加 `:empty { display: none !important; }`，无操作反馈时不占用任何底部留白。

### 迭代补充（同排伸缩动效 & 三级权限文案精确映射修复）
- **根因定位与修复（第 3 选项误变为 `this time`）**：对照上游 `MWc` 权限弹窗源码，确认第 3 项（`PermissionScope.GLOBAL`，如 `Yes, and always allow '...'` / `Yes, save rule ... globally`）同样以 `Yes` 开头且不以 `in this conversation` 结尾，此前宽泛的 `else if (/^yes\b/i)` 分支将其误覆盖为 `Yes, allow this time`。现新增 `simplifyPermissionOptionLabel()` 严格区分三级作用域：
  - 第 1 项（`ONCE`）：`Yes, allow this time`（下载类保留 `Yes, allow this download`）
  - 第 2 项（`CONVERSATION`）：`Yes, always allow in this conversation`（规则类为 `Yes, save rule in this conversation`）
  - 第 3 项（`GLOBAL`）：`Yes, always allow`（规则类为 `Yes, save rule globally`）
- **纯 CSS 伪元素覆写（遵循 `kb/dom-manipulation.md`）**：改用 `data-leviosa-short-label` + `::after` 渲染精简文案，不篡改 React 原生文本节点，悬停 `title` 保留完整命令/路径，同时确保 `computeCurrentPromptRule()` 仍能读取原生 `suggestedPersistPattern`。
- **同排横向伸缩（Morphing Row）**：彻底移除下拉抽屉，固定单行 `flex-wrap: nowrap`；点击右侧灰色盾牌后，左侧会话项平滑收折为 `32px` 快捷键徽标（保持选中），右侧拉开为金色 `🛡️ Always in this project ✕` 胶囊，需点击底部确认按钮或回车后才落盘项目权限并提交。
- **验证记录**：
  - `node --check web/project_permissions.js` 语法检查通过；
  - 覆盖 `MWc` 全部 16 种原生权限文案模板单测 16/16 通过；
  - 已通过 `debug_probe.js` 热重载注入当前运行中的 Antigravity 实例。

### 迭代补充（面板头部极简优化）
- **头部信息精简**：移除浮层与设置面板顶部原有的项目名称（`antigravity-leviosa`）及两行冗长副标题文案（`项目级文件与网络权限 · 权限规则 · 守护 X 个会话`）。
- **状态标签极简呈现**：左侧仅保留单一纯粹的状态胶囊徽标（`[启用]` / `[未启用]`），右侧保留开关 Toggle 与关闭按钮，界面彻底轻量化。
- **验证记录**：`node --check web/project_permissions.js` 检查通过；通过 CDP 探针热重载并验证浮层实际渲染 DOM，确认已仅显示 `[启用]` 标签及开关控件。

### 迭代补充（面板头部主体明确与优化）
- **标明主体「项目权限」**：在头部左侧明确展示 `🛡️ 项目权限`，后接状态胶囊 `[已启用]` / `[未启用]`（鼠标悬浮在「项目权限」上可查看当前项目英文名 `title`）。
- **彻底去除冗长副文本**：去除了原多行重复的项目名与冗长副标题（`项目级文件与网络权限 · 权限规则 · 守护 X 个会话`），既清晰说明了控制主体，又保持极简克制。
- **验证记录**：`node --check web/project_permissions.js` 检查通过；通过 CDP 探针重新热重载并验证 DOM 渲染为 `<span ...>🛡️</span><span ...>项目权限</span><span ...>已启用</span>`。
