# 小豆邀请码提醒

无需 X Token。读取第三方原站的[公开 JSON](https://good1uck.github.io/xiaodou-codes/codes.json)，只筛选最近 15 分钟发出、六位字母数字混合、且上游标为「可能可用」的候选。不是豆包官方工具，不抓私信，不自动兑换、不提供库存保证。上游更新慢或停止时，提醒也会慢或停止；“0 个新候选”不等于官方没有名额。只跟踪这个 JSON，不含镜像页面内额外硬编码的其他平台数据。

## 使用

支持 macOS / Linux / Windows、Python 3.8+，无第三方依赖。解压后在项目目录执行：

```sh
python3 scripts/watch.py --self-test
python3 scripts/watch.py
python3 scripts/watch.py --watch --interval 60 --notify
```

单查输出 JSON 包含数据源更新时间和候选；持续模式只输出新增候选，默认跨重启去重两天。通知为 macOS 本地弹窗（Windows 暂不支持桌面通知），不在通知预览中展示邀请码。关闭终端或机器休眠时不要依赖此提醒；常驻请在自己的在线主机启动一个实例。Ctrl+C 停止。

Codex 可将带有 SKILL.md 的整个 xiaodou-invite-watch 目录放进 ~/.codex/skills/；其他支持导入 Skill 的工具可以导入此目录，支持命令执行的助手也可直接运行脚本。客户端的后台执行和通知能力各自不同。

本仓库不包含真实邀请码列表、运行数据或凭据。代码采用 MIT 许可，第三方数据不在本许可范围内。
