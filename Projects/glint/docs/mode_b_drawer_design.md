# Glint Mode B · 常驻工具窗 — v1 设计蓝图

> 状态：设计已和用户对齐，等待开工确认 · 范围：只做「📮 邮箱」一个 Deck，但 Deck / 滚动侧栏的结构一次搭好

## 1. 与规格书 §4 的差异（用户已拍板）

| 规格书原文 | v1 决定 |
|---|---|
| `⌥Space` 全局呼出抽屉，`⌥1~6` 直达 | **不要任何全局热键**。像 Ferdium 一样通过 Alfred 打开 Glint 来唤起 |
| 四重“真保活”，所有工具常驻 | **默认全部休眠**（闲置 5 分钟后释放渲染进程）；**钉住**要手动设置，钉住的才真保活 |
| 固定 4~6 个槽位 | 侧栏**可上下滚动、槽位不限**；工具按 **Deck** 分组 |
| 默认共享存储，按配置隔离 | 默认共享；隔离沙盒**手动配置**（config 或右键菜单） |
| 未读角标 | **v1 不做** |
| 失焦自动收起（`hideOnFocusLoss`） | **去掉**，只能主动关闭 |
| 每个工具单独记宽度 | 改为记住整个窗口的位置和大小 |

## 2. 唤起规则

| 唤起方式 | 结果 |
|---|---|
| Alfred 打开 Glint（不带网址，也就是 reopen / 激活事件） | 显示 Mode B 窗口：侧栏 + Deck 切换器 |
| 在 Mode B 里点一个工具 | 打开该工具网页，Deck 切换器收起，剩下 侧栏 + 网页 |
| Velja 转来外链（带网址） | **只开 Mode A**，不弹 Mode B |
| Mode B 开着时来了外链 / 在邮件里点了外链 | Mode A **浮在最上层**盖住 Mode B；Esc 关掉 A 后回到 B |

- Glint 仍然是 `LSUIElement`：**没有 Dock 图标，也不进 `⌘Tab`**（这两个在 macOS 上是绑定的）
- 已经在运行的 Glint 被 Alfred 再次打开时会收到 `kAEReopenApplication`，要接住这个事件来显示 Mode B；冷启动不带网址时同样显示 Mode B

## 3. 窗口形态

- **悬浮窗口**：无边框 `NSPanel`，`.floating` 层级 + `.canJoinAllSpaces + .fullScreenAuxiliary`；层级**低于** Mode A
- 默认位置：贴屏幕右边缘、上下居中、高度占可见区域 88%，宽度 = 44pt 侧栏 + 580pt 网页区
- 可以拖动（拖侧栏空白处 / 顶部区域）、可以拖边缘调整大小；**记住位置和大小**
- 外观沿用 Mode A：14pt 连续圆角、Obsidian Glass 毛玻璃侧栏；边框和激活指示条用 **Pulse Amber `#F59E0B`**，和 Mode A 的电弧青区分开
- **有关闭按钮**（用户明确要求；Mode A 维持没有鼠标关闭按钮）：放在侧栏顶部

```
┌────┬──────────────────────────┐
│ ✕  │  ← 关闭按钮
│ 📮 │  ← 当前 Deck（点开切换）
├────┤                          │
│ G  │                          │
│ V ▌│   当前工具的 WKWebView    │  ▌ = 琥珀色激活指示条
│ 1  │                          │  📌 = 钉住角标
│ Q📌│                          │  半透明图标 = 已休眠
│ 阿 │                          │
│ ⋮  │  ← 可滚动                 │
└────┴──────────────────────────┘
```

## 4. 关闭方式

| | Mode A 预览窗 | Mode B 工具窗 |
|---|---|---|
| `Esc` | ✅ 关闭（阅后即焚） | ❌ 交给网页（Gmail 关撰写框等要用） |
| `⌘W` | ✅ | ✅ 隐藏（不释放，休眠计时照常） |
| 关闭按钮 | ❌ 没有 | ✅ |
| 三指捏合 | ✅ | ✅ |
| 失焦 | 不关 | 不关 |

**三指捏合（要先做原型）**：用 `NSView.allowedTouchTypes = [.indirect]` 或 `NSEvent.allTouches()` 读取触摸板触点；3 个触点同时出现，且到质心的平均距离缩小到起始值的约 60% 以下，就触发关闭。双指缩放网页不受影响。
风险：如果用户在系统设置里把三指手势给了系统（三指拖移、三指切换桌面 / 调度中心），触点可能被系统截走。**第一步先做原型在用户机器上验证**；不行就回到用户这里重新定方案。

## 5. 休眠模型

| 状态 | 含义 | 切回来 |
|---|---|---|
| 未加载 | 启动后还没点过（启动时一个都不加载） | 冷加载 |
| 活跃 | `WKWebView` 存在，挂在宿主视图里，切换只改 `isHidden`，**禁止** `removeFromSuperview` | 0ms |
| 休眠 | 渲染进程已释放；登录态、磁盘缓存保留在持久化存储里 | 热加载 |

- 工具**不在屏幕上**（被切走或者窗口隐藏）就开始累计闲置时间，超过 `hibernateAfterMinutes`（默认 5）就休眠；钉住的永不休眠
- 设置入口：`config.json` 写默认值；**右键侧栏图标**：钉住 / 取消钉住 · 休眠时间 5 / 15 / 30 / 60 分钟 / 永不 · 立即休眠 · 重新加载 · 沙盒（共享 / 新建 / 选一个已有的）。右键改的设置存进 UserDefaults，优先级高于 config
- 有钉住的工具时持有 `ProcessInfo.beginActivity(.userInitiatedAllowingIdleSystemSleep)`，防止 App Nap 冻结后台
- 渲染进程崩溃：当前可见就自动重载，不可见就标成休眠

## 6. 存储

- 持久化 `WKWebsiteDataStore(forIdentifier:)`；默认所有工具共享一个 UUID
- 工具写 `"profile": "<名字>"` 就用名字算出一个固定 UUID，拿到独立沙盒（手动配置，默认不隔离）
- 所有持久化存储都挂上 `ProxySettings.resolveProxyConfiguration()`

## 7. 链接分流

| 行为 | 去处 |
|---|---|
| 非用户点击的导航（站内跳转、登录跳转） | 原地放行 |
| 用户点击 / `target=_blank`，目标在工具自身的根域名（eTLD+1）下 | 原地打开 |
| 用户点击，目标是外部域名 | 弹 **Mode A** |
| `⌘ + 点击`，或者目标命中 `directToMainBrowserDomains` | 交给 **Zen** |

## 8. Mode B 内的快捷键（只在窗口有焦点时生效）

`⌘W` 隐藏 · `⌘R` 刷新 · `⌘[` / `⌘]` 后退 / 前进。工具和 Deck 的切换全部用鼠标。

## 9. 配置（`~/.config/glint/config.json`）

```json
{
  "proxyUrl": "http://127.0.0.1:7898",
  "directToMainBrowserDomains": ["github.com", "linear.app"],
  "decks": [
    {
      "id": "mail", "name": "邮箱", "icon": "envelope.fill",
      "tools": [
        { "id": "gmail",  "name": "Gmail",      "url": "https://mail.google.com" },
        { "id": "163vip", "name": "163 VIP",    "url": "https://vip.163.com" },
        { "id": "163",    "name": "163",        "url": "https://mail.163.com" },
        { "id": "qqmail", "name": "QQ 邮箱",    "url": "https://mail.qq.com" },
        { "id": "aliyun", "name": "阿里企业邮", "url": "https://qiye.aliyun.com" }
      ]
    }
  ]
}
```

工具字段：`id`、`name`、`url` 必填；`icon`、`profile`、`pinned`（默认 false）、`hibernateAfterMinutes`（默认 5，`0` = 永不休眠）可选。
侧栏图标：优先用 favicon（通过代理抓取并缓存），抓不到就退回「名字首字 + 彩色圆底」。`proxyUrl` 保持在根级，和现有的 `ProxySettings` 兼容。

## 10. 代码拆分

| 文件 | 内容 | 单测 |
|---|---|---|
| `GlintCore/GlintConfig.swift` | config 的 Codable 模型、默认值、读取、profile → UUID | ✅ |
| `GlintCore/HibernationPolicy.swift` | 纯函数：输入各工具状态和当前时间，输出该休眠哪些 | ✅ |
| `GlintCore/DrawerLinkPolicy.swift` | 纯函数：原地 / Mode A / Zen 判定 + eTLD+1 | ✅ |
| `GlintCore/PinchGestureDetector.swift` | 纯函数：输入触点序列，判断是不是三指捏合 | ✅ |
| `Glint/ToolWindowPanel.swift` | Mode B 悬浮窗口：拖动、调大小、记住位置 | — |
| `Glint/ToolRailView.swift` | 可滚动侧栏、关闭按钮、Deck 切换器、右键菜单、状态样式 | — |
| `Glint/ToolWindowController.swift` | WebView 池、休眠计时、Deck 管理、链接分流 | — |
| `Glint/TrackpadPinchMonitor.swift` | 读触点并接上检测器，Mode A 和 Mode B 共用 | — |
| `Glint/GlintApp.swift` | reopen / 不带网址启动 → Mode B；带网址 → Mode A | — |

## 11. 开发顺序与验收

1. **原型**：三指捏合检测，在用户机器上验证能不能收到触点 → 结果回报
2. `swift test` 全部通过（config / 休眠 / 链接分流 / 捏合检测四组新单测）
3. 用 `CGWindowListCopyWindowInfo` 确认：Alfred / `open -a Glint` 不带网址 → Mode B 在屏；带网址 → 只有 Mode A 在屏
4. 5 个邮箱都能登录，切换不白屏
5. 临时把某个工具的休眠时间调到 1 分钟，确认渲染进程被释放、切回来热加载而且不用重新登录
6. 邮件里点外链弹出 Mode A 盖在上面，Esc 回到邮件；`⌘ + 点击` 交给 Zen
7. **测试网址用 Google / 百度，不用 GitHub**
