---
name: xiaodou-invite-watch
description: 查看公开小豆邀请码数据源，筛选近期候选并去重提醒，无需 X API Token。
---

从技能目录运行 `python3 scripts/watch.py` 单查，或运行 `python3 scripts/watch.py --watch --notify` 持续观察。候选未做兑换验证，不自动提交邀请码。不向公共频道推送。默认只提醒 15 分钟内的候选。遇到上游故障，报告错误，不当作零库存。详细安装和限制见 README.md。
