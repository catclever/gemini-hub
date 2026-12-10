---
id: fix_file_editor_base64_percent_decoding_corruption_114
title: 修复文件编辑器保存时 Base64 未 URL 解码导致比特移位与 U+FFFD 损毁的严重 Bug
status: completed
priority: high
tags:
- bugfix
- file_editor
- encoding
- worker
session: conversation://661bb096-4060-4e62-91f9-f1c576521907
---

## 根因定位
- `web/file_editor.js` 通过 `encodeURIComponent(b64)` 传递 `content_b64` / `chunk_b64`（Base64 中的 `+`、`/`、`=` 被编码为 `%2B`、`%2F`、`%3D`）。
- TaiChi Worker 网关向 `worker/antigravity_file_api.js` 传入未经过 URL 解码的原始 `query` 参数；`write`（L149-150）与 `write_chunk`（L196）仅执行 `.replace(/ /g, '+')`，遗漏了 `decodeURIComponent`。
- Node.js `Buffer.from(..., 'base64')` 会静默跳过非 Base64 字符 `%`，将 `%2B`/`%2F`/`%3D` 中的 `2B`/`2F`/`3D` 视作合法 Base64 字符拼接进流中，导致从首个 `+`/`/`/`=` 起后续字节流发生 6-bit 错位，最终被 `.toString('utf-8')` 替换为 `U+FFFD` 并直接覆写原文件。

## 修复内容
1. `worker/antigravity_file_api.js`：新增 `normalizeBase64QueryParam`、`decodeStrictUtf8FromBase64` 与 `writeFileAtomically`，在 `%` 存在时先执行 `decodeURIComponent`，校验 Base64 字符集与长度模 4，使用 `TextDecoder('utf-8', { fatal: true })` 严格解码（拒绝将损毁流写入磁盘），并通过同目录临时文件 + `fs.renameSync` 原子写入；同时补全 `write_chunk` 的 `index`/`total` 边界校验。
2. `worker/antigravity_kitty_api.js`：同步修复 `send_chunk`（`chunk_b64`）与 `send`（`cmd_b64`）未使用 `safeDecodeURIComponent` 的同类隐患。
3. 同步更新至 `/Users/kael/Library/Services/taichi/apps/com.google.antigravity/worker/`。

## 验证结论
- 质量验证：执行 Node 回归测试（5 项用例全部通过：`ALL 5 FILE API TESTS PASSED`），覆盖含 `data_dir: "~/.config/antigravity"` 与 `+ / =` 的单次 `write`、空格还原模式、>3000 字符跨块 `write_chunk`、空文件写入，以及非法 `%` 编码 / 非法 UTF-8 字节流拒写保护（原文件保持完整未被覆写）；`node -c` 语法校验通过。
- 交付状态：已完成源码仓 `/Users/kael/Projects/antigravity-leviosa` 与运行态 `/Users/kael/Library/Services/taichi/apps/com.google.antigravity` 双端同步（`diff -q` 零差异），尚未 commit/push 至远端仓库。
