---
id: diary_seal_picker_search_and_extra_slot_224
title: 为日记印记选择器增加搜索过滤与 PickerExtraComponent 扩展槽
status: completed
priority: medium
tags:
- diary
- seal
- search
- omnibar
session: conversation://a0d7f401-26ec-4bf2-92db-79acc60f9b58
---

## 变更概述
为日记录入态钤印选择器 `DiarySealPicker` 增加搜索过滤能力，并接通预留的 `PickerExtraComponent` 自定义录入插槽：
1. **`frontend/src/lib/diarySeal.ts`**：新增纯过滤函数 `filterDiarySealRegistrations`（支持按体例 `id`/`label`/`aliases` 与选项 `value`/`label`/`group`/`subtitle` 大小写不敏感匹配）及 `findSingleFilteredSealMatch`（唯一候选直接回车选中）。
2. **`frontend/src/lib/diarySeal.test.ts`**：新增 3 项单元测试覆盖空查询全量保留、按副标题/分组/标签过滤以及唯一候选匹配。
3. **`frontend/src/components/omnibar/DiarySealPicker.svelte`**：弹窗顶部加入自动聚焦搜索框（支持 `Enter` 选中唯一候选、`Esc` 关闭及清空按钮），并接入 `reg.PickerExtraComponent` 动态挂载。

## 验证结论
1. **质量与功能验证**：
   - PVE 前端单测：`cd frontend && npm test` 全量 101 套件 359 项用例全部通过（`# tests 359, # pass 359, # fail 0`，含新增 `filterDiarySealRegistrations & findSingleFilteredSealMatch` 3 项用例）。
   - PVE 类型检查：`npm run check` 保持 42 项既有的历史文件错误未变动，`DiarySealPicker.svelte`、`diarySeal.ts`、`diarySeal.test.ts` 均为 0 error、0 hint。
2. **交付与环境流向**：
   - 通过 `mutagen sync flush Finnegan` 同步至 PVE；本地执行 `./scripts/build_finnegan.sh --all --install`（`darwin/arm64` production，8.273s）完成构建、`Finnegan Self-Signed` 签名校验并安装至 `/Applications/Finnegan.app`（同步构建 `curio.plugin` 与 `agora.plugin`）。
