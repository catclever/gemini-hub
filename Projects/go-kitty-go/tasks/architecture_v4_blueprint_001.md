---
id: architecture_v4_blueprint_001
title: 设计并沉淀 CyberMemex v4.0 (GhostCat) 编辑器宿主架构蓝图
status: completed
priority: high
tags:
- architecture
- v4
- libghostty
- neovim
session: conversation://a06336c1-21ab-4c16-b6cd-89b5f2febdbe
---

# 设计并沉淀 CyberMemex v4.0 (GhostCat) 编辑器宿主架构蓝图

## 变更概述
制定并沉淀 CyberMemex v4.0 ("GhostCat" / 赛博幽灵猫) 架构蓝图 (`dev_docs/architecture_v4.md` 及知识库 `architecture_v4.md`)。明确从 Kitty+Tmux+Wails+Hammerspoon 跨进程拼装向基于 libghostty/libghostty-vt 的控制反转（Inversion of Control）编辑器原生宿主演进方案，涵盖单一多态分屏树、Main Stage Neovim 双向 Msgpack-RPC 桥接、Side Deck 7-Pane 零拷贝置换栈（满血复活 grab/pick）、以及原生 NSPanel 跨桌面幽灵猫控制台。

## 验证结论
- [x] 核心逻辑已实现并通过验证
