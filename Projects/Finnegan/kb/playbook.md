---
title: Finnegan Operational Playbook
description: Finnegan macOS 自签打包安装与 PVE 构建标准运维手册
date: '2026-12-07'
---

# Finnegan Operational Playbook

## 1. macOS 正式打包、自签与 `/Applications` 安装

每次需要打包 macOS 桌面应用时，在项目根目录 `/Users/kael/Projects/Finnegan` 执行：

```bash
./scripts/build_finnegan.sh --all --install
```

### 执行动作说明
1. **前端与主程序编译**：同步 Go 依赖、`frontend` `npm install` + `vite build`，并以 `wails build -trimpath` 生成 `build/bin/Finnegan.app`。
2. **外部插件构建**：依次执行 `scripts/build_plugin_curio.sh` 与 `scripts/build_plugin_agora.sh`，输出至 `~/Documents/Finnegan/.finnegan/plugins/{curio,agora}.plugin`。
3. **自签代码签名**：自动探测登录钥匙串中的 `"Finnegan Self-Signed"` 证书，对 `Finnegan.app`（`--force --deep`）及上述 `.plugin` 二进制签名并运行 `codesign --verify --deep --strict` 校验（保持定位 CoreLocation、本地网络与 Documents 访问权限在更新时不失效）。
4. **安装到应用程序目录**：若旧进程正在运行则先优雅终止，随后通过 `ditto` 同步至 `/Applications/Finnegan.app`、清除隔离属性并再次校验签名。

### 常用可选参数
- `--dev`：开发调试模式构建（保留调试符号）
- `--sign "<Identity>"`：指定自定义代码签名证书
- `--no-sign`：跳过自签，仅保留 Wails 默认 ad-hoc 签名

## 2. Linux (PVE) 编译与测试

- PVE 构建：`wails build -tags webkit2_41`
- Go 单元测试：`go test ./...`
