---
title: CyberMemex v4.0 (GhostCat) 编辑器原生宿主架构规范
description: CyberMemex v4.0 (GhostCat) 核心架构规范：基于 libghostty/libghostty-vt 的控制反转编辑器原生宿主、单一多态分屏树、7-Pane
  零拷贝置换栈与原生 NSPanel 赛博幽灵猫控制台。
date: '2026-11-09'
---

# CyberMemex v4.0 ("GhostCat" / 赛博幽灵猫): 个人 AI 操作系统架构规范 (编辑器宿主与 `libghostty` 统一控制平面)

## 1. 核心架构定位
- **代号:** `GhostCat` (Ghostty 终端内核 + Kitty 协议基因与赛博小猫灵魂)
- **范式演进:** 从跨进程胶水架构（`Kitty + Tmux + Wails + Hammerspoon`）升级为基于 **`libghostty` / `libghostty-vt` 的控制反转（Inversion of Control）单进程原生多态宿主架构**。
- **第一性原理:**
  1. **文本编辑器（Neovim）是一等公民与单一事实源（Single Source of Truth）**，占据左屏 80% 主舞台（Main Stage），通过 `/tmp/memex-nvim.sock` (Msgpack-RPC) 与宿主保持毫秒级 AST/光标/诊断同步。
  2. **终端退化为受控协处理器与瞬态层**：右侧 20% Side Deck 承载 7-Pane 自动翻页栈与系统监控，底层由 `libghostty` (Metal 120Hz 渲染) 与 `libghostty-vt` (无头后台状态机) 驱动。
  3. **单一多态分屏树 (Unified Polymorphic Layout Tree)**：全局仅有一棵原生视图树，节点可为 Editor Surface、Terminal Surface 或半透明毛玻璃 Overlay。

## 2. 核心组件与交互规格
1. **Main Stage (左 80%)**：
   - 运行主 `nvim --listen /tmp/memex-nvim.sock`；
   - 支持从右侧终端 `Cmd+Click` 报错行号 0ms 驱动 Neovim 跳行；
   - 宿主统一接管跨编辑器/终端的焦点导航。
2. **Side Deck (右 20% · 7-Pane 翻页栈)**：
   - 每个 Window Page 最多容纳 7 个终端窗格，超出自动分页，关闭窗格时后续页面自动前移补齐；
   - 支持焦点在左侧时通过快捷键无感切换右侧页面；
   - **零拷贝物理置换 (`grab` / `pick` / `back`)**：通过直接交换宿主多态树中的 `NSView` (`ghostty_surface_t`) 指针实现原位互换，彻底替代旧版脆弱的 `tmux swap-pane`。
3. **The Pet / SmartPet (底部居中 · 赛博幽灵猫)**：
   - **双形态窗口**：主窗口内嵌 Bar（支持 `hold-pet` 常驻与 `full-screen` 隐藏/失焦收起） + 跨 macOS 桌面的原生 `NSPanel` (`.nonactivatingPanel` + `.canJoinAllSpaces`) 幽灵唤醒（彻底移除对 Hammerspoon 的依赖）；
   - **双击 Ctrl 状态机**：外部桌面唤出幽灵面板 / 工作台内聚焦 Pet / 已在 Pet 则切回 Main Stage。
4. **Pet 命令 DSL**：
   - `/ <prompt>`：AI 路由（自动附带 Neovim AST 与 OSC 133 `last_cmd_output`）；
   - `! <cmd>`：系统与布局控制（`full-screen`, `hold-pet`, `kill :<port>`）；
   - `new [-n <name>] [-s|--side] [-m|--main]`：创建终端节点；
   - `:[target] [-s <1-7>] [-m|--main] <cmd>`：C2 指令投递（`-s <1-7>` 仅作用于当前可见页）；
   - `grab [-s <1-7> | <name>]`：主副屏节点原位互换；
   - `send <raw_cmd>`：强制透传保留字命令（如 `exit`）。
