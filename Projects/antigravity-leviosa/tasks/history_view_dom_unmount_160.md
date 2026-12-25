---
id: history_view_dom_unmount_160
title: 历史视图关闭时卸载列表 DOM 并在重开时从内存缓存瞬时重建
status: completed
priority: high
tags:
- performance
- dom
- battery
- frontend
session: conversation://d4d8265a-22cb-43e5-b22a-f62d8a9b6cf3
---

## 背景与根因
CDP 实时 DOM 审计发现 `#leviosa-history-view` 关闭（`display: none`）后，其内部的 `#leviosa-history-list` 仍长期滞留 **8,296 个 DOM 节点**（`#leviosa-history-view` 总计 8,342 个节点，含 `#leviosa-completed-archived-list` 664 个），将整页 DOM 节点数撑至 34,369 个，显著放大原生动画与交互下的 `RecalcStyle` 遍历开销。

## 改造范围（仅修改执行目录 `/Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/history_view.js`）
1. 在历史视图关闭（`toggleHistoryView(false)` / `close`）时，卸载/清空 `#leviosa-history-list`（以及已挂载的归档/隐藏列表子容器）中的 DOM 节点，彻底释放 ~8,300 个隐藏 DOM 节点；同时完整保留内存中的数据缓存、搜索词、筛选条件与折叠状态等。
2. 在历史视图重新打开时，优先直接从内存缓存毫秒级重渲染 `#leviosa-history-list`（仅当内存缓存为空或用户主动刷新时再发起网络请求），并保留滚动/筛选/搜索/归档操作体验。
3. 严格保留 12 月 18 日 `ResizeObserver`、幂等定位样式写入、持久 `MutationObserver` 噪声过滤与全部既有功能；注意防坑铁律（`kb/dom-manipulation.md` 与 `kb/graveyard/mutation_observer_perpetual_loop_and_style_thrashing.md`）：关闭态若重复调用 close，清空前检查 `childNodes.length > 0` 保证幂等，绝不触发多余 DOM 变更。

## 验收标准
- 关闭历史视图后 `#leviosa-history-list` 子节点数为 0，内存数据缓存完整保留；
- 重新打开后可无网络请求直接从内存缓存完整重渲染列表；
- `node --check` 与 Node 单元测试全部通过。

## 验证结论
### 1. 质量验证（单测 + 线上 CDP 实测）
- **语法与单元测试（复用 Dev 沙箱证据）**：
  - `node --check /Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/history_view_task_160.js`：通过（exit 0）。
  - `node /Users/kael/.gemini/antigravity/brain/2fed5705-248d-4e94-bd05-7e162526aa28/scratch/test_history_view_task_160.mjs`：**11 passed, 0 failed**。
- **热重载后线上 CDP 实测**：
  - `Uncaught exceptions`：**0**。
  - 打开态：`#leviosa-history-list` `81` 组 / `8,290` 个节点，整页 DOM `11,125`。
  - 关闭后：`#leviosa-history-list` **`0` 子节点 / `0` 后代节点**，整页 DOM 立即下降 **`-8,290`**（降至 **`2,835`**）。
  - 重开 50ms 内：直接从内存缓存瞬时完整重建 **`81` 组 / `8,290` 个节点**。

### 2. 交付追踪
- 已由 `merger` 备份至 `web/history_view.bak.js` 并合并至 `/Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/history_view.js`，已热重载生效。
- 待用户验收后标记 `completed` 并视需要同步 Git 仓库。

### 3. 最终交付与推送记录
- **用户验收**：已确认通过。
- **Git 同步与推送**：已将 `web/history_view.js` 同步至 `/Users/kael/Projects/antigravity-leviosa`，随 `#159`、`#161` 一并提交 `339025c` 并推送至 `origin/main`（`48206d5..339025c`）。
