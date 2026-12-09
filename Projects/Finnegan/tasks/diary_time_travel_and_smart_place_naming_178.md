---
id: diary_time_travel_and_smart_place_naming_178
title: diary_time_travel_and_smart_place_naming
status: completed
priority: medium
tags:
- diary
- geo
- frontend
- ux
session: null
---

## 变更
1. **时空穿梭 (DiarySpatiotemporalBar)**: 右键时间区域弹出日期+小时选择器，可回溯任意历史时刻写日记，确认后联动天气重查
2. **地址智能兜底命名 (places.go)**: fetchOSMLandmarks 结构化地址拼接 (amenity→building→road+house_number→neighbourhood→suburb→city→坐标格式化)，替代 'Unknown Landmark'
3. **自动采用 landmark (DiarySpatiotemporalBar)**: 无已保存地点时自动采用第一个 landmark 名字，不再显示'位置未知'

## 改动文件
- modules/geo/places.go (fetchOSMLandmarks 兜底命名)
- frontend/src/components/omnibar/DiarySpatiotemporalBar.svelte (右键穿梭 + landmark 自动采用)

## 验证结论
- go test ./modules/geo/... ./modules/diary/... → ok
- node --test diaryGeo.test.ts diaryScroll.test.ts → 12 pass, 0 fail

## 变更
1. **时空穿梭 (DiarySpatiotemporalBar)**: 右键时间区域弹出日期+小时选择器，可回溯任意历史时刻写日记，确认后联动天气重查
2. **地址智能兜底命名 (places.go)**: fetchOSMLandmarks 结构化地址拼接，替代 'Unknown Landmark'
3. **自动采用 landmark**: 无已保存地点时自动采用 landmark 名；有坐标无名字时显示经纬度
4. **点击外部关闭**: backdrop 遮罩 + dismissAllPopovers
5. **配色修复**: 时空穿梭面板改亮色跟位置面板一致

## 验证
- go test geo/diary ok
- node --test 12 pass 0 fail
