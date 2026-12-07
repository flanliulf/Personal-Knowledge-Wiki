---
name: last30days
description: "研究近期多平台讨论、比较产品或汇总跨来源证据。适用于最近一个月、跨平台趋势和用户口碑。仅查 X 原帖或 Arc 样本交给 x-arc-research，指定供应商、官方榜单、账户操作及纯说明不触发。"
metadata:
  version: "1.0.0"
---

## 执行流程（Workflow）

1. 核对主题、窗口、语言与平台。默认近 30 天。按用户指定范围选源，不把 X 单平台扩成全网。比较任务给各对象使用相同窗口和查询条件。
2. 仅把非 X 来源交给[隔离启动器](scripts/research.py)。从当前入口的真实目录执行 `python3 -I -B scripts/research.py --topic "开发工具" --sources reddit,hackernews --days 30`。替换为实际主题、平台和天数。可重复传入最多四个 `--query`。常用来源还有 github、youtube、bluesky、arxiv。来源不可用时记录缺口，不自行换平台。
3. 包含 X 时，按[项目路由](../../../../AGENTS.md#x-research-routing)单独处理 X 子查询。已有 Arc 授权时调用 [Arc 检索脚本](../../../x-arc-research/x-arc-research/scripts/run_research.py)，先遵守其[登录态约束](../../../x-arc-research/x-arc-research/references/session-access.md)。未授权时询问，拒绝后只处理已同意的其他平台。不要将 Arc 配置传给多平台进程。
4. 合并结果前逐来源核对状态、日期、原帖和引用。按原始链接去重，区分独立证据和转述。输出中文结论、可追溯链接、窗口、缺失平台和样本偏差。比较与发现任务按需参考[比较方法](../../last30days/references/comparison.md)和[发现方法](../../last30days/references/discovery.md)，只用其中分析方法，不照搬上游命令。无历史对照不声称增长。

## 授权与依赖（Authorization and Dependencies）

使用 Python 3.12+ 和仓库完整固定快照。启动器禁用浏览器、配置继承和系统密钥读取，默认只做研究、输出到标准输出。涉及 TikTok 或需 ScrapeCreators 时，只有用户同意该服务后才可加 `--use-scrapecreators` 并提供专用环境变量 `SCRAPECREATORS_API_KEY`。禁止借用 Apify 令牌。未支持的上游管理、发布、定时或收费能力必须明确说明，不能绕过启动器。

## 维护（Maintenance）

这是本项目的同名适配入口。保留[上游快照及来源](../../upstream/SOURCE.md)原文。安装时使用指向本目录的相对软链接，按真实路径解析资源。升级后复核来源、依赖和授权边界。
