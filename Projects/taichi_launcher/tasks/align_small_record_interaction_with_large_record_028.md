---
id: align_small_record_interaction_with_large_record_028
title: 优化灵动岛小唱片交互与热区：左键播控右键唤起播放器与大唱片保持一致
status: completed
completed_at: 2026-11-22T02:02:44.244Z
priority: medium
tags:
- island
- media
- ux
session: conversation://c34786fa-6f15-421a-95b4-9f7f7976af63
---

### 任务目标
使灵动岛（收起态 / 切歌态 / 置顶歌词态）左侧展示的小唱片图标交互与展开面板中的大唱片完全保持一致：
- **左键单击**：立即播放/暂停（0ms 延迟）；
- **右键单击（或 Control+左键）**：唤起/前置打开当前播放器 App 窗口。

### 根因排查与优化要点
1. **小唱片热区过窄**：原先 `IslandView.idleContent` 中小唱片仅 `26x26` 且 `RecordClickNSView.hitTest` 限制为半径 `13pt` 圆形，周围 `12pt` 左侧边距及上下边缘区域点击全部失灵；现将其扩展至完整左翼热区（`40 * notchScale × baseNotchHeight`），通过 `RecordClickOverlay(circularHitTest: false)` 覆盖整个左侧图标槽位，与右侧波形图标热区对齐，大唱片保持 `80x80` 圆形判定。
2. **鼠标节流丢失末端进入事件导致穿透**：`IslandManager.startGlobalHoverTimer()` 50ms 节流未做尾随补偿（Trailing Debounce），快速滑入小唱片后停止移动会导致最终坐标未刷新，`window.ignoresMouseEvents` 仍为 `true` 而将点击穿透至背后菜单栏；补充尾随补偿并确保媒体活跃时 `notchMinY` 覆盖完整 `baseNotchHeight`（~38px）。
3. **透明扩展层防护**：为 `IslandView` 顶部扩展 `Color.clear` 覆盖层显式添加 `.allowsHitTesting(false)`。

## 验证结论
1. **质量验证 (Quality Verification)**：
   - 语法校验：`swiftc -parse Sources/TaiChi/Island/ExpandedPanelView.swift Sources/TaiChi/Island/IslandView.swift Sources/TaiChi/Island/IslandManager.swift` 返回 `exit code 0`；
   - 全量编译与打包：`bash build_app.sh` 全量构建通过（`Build complete! (9.70秒)`），成功生成并签名 `TaiChi.app`（遵循打包铁律未执行 `killall` 或自动重启进程）。
2. **交付追溯 (Delivery Trace)**：
   - 修改文件：
     - `Sources/TaiChi/Island/ExpandedPanelView.swift`（`RecordClickOverlay` 支持 `circularHitTest: Bool`，大唱片维持圆形判定，小唱片启用全槽位矩形热区）
     - `Sources/TaiChi/Island/IslandView.swift`（`idleContent` 小唱片封装进 `40 * notchScale × baseNotchHeight` 左翼槽位并对齐左键播控 / 右键唤起 App，增加封面回退及顶部透明延展层 `.allowsHitTesting(false)`）
     - `Sources/TaiChi/Island/IslandManager.swift`（`mouseMoved` 50ms 节流增加 60ms 尾随校准防止快速滑入时丢失 `ignoresMouseEvents = false`；媒体活跃态 `notchMinY` 覆盖完整 `baseNotchHeight`）
   - 应用包产物：`/Users/kael/Projects/taichi_launcher/TaiChi.app` 已就绪，待用户手动重启验证。
