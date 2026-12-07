---
name: x-scraper
description: "仅显式调用。使用 Apify 指定 Actor 对 X 执行有数量、费用和时间上限的数据导出。排除一般研究、官方 API、Xquik 和账号写操作。"
disable-model-invocation: true
metadata:
  version: "1.0.0"
---

## 执行流程（Workflow）

1. 确认用户指定 Apify。明确查询、条数、可接受的美元费用上限和超时时间。缺少任一必要范围时先澄清。使用[上游说明](../../x-scraper/SKILL.md)中的查询语法，跳过其中的自动升级提示和轮询脚本。
2. 从本入口真实目录运行[导出工具](scripts/export.py)。例如 `python3 -I -B scripts/export.py --query "from:NASA" --limit 50 --budget-usd 1 --timeout 300`。示例仅预览，参数按实际要求替换。说明 Actor、预览输入、费用与结果范围。仅在明确授权该次收费任务后加 `--execute`，只向 api.apify.com 发送 APIFY_TOKEN，不把令牌放在命令参数中。
3. 仅成功终态读取数据集，按帖子 ID 去重。报告 run ID、读取数、去重数、是否达到读取上限和数据位置。0 条或少量正常返回不是套餐判断依据。根据明确的 HTTP 或服务限制提示处理，无法判断时保持未知。超时或通信失败先查已有任务，不能自动重新付费启动。

## 边界（Limits）

需 Python 3.12+。单次只执行一个检索表达式。预算参数用于支持按事件收费的 Actor，提交前核对[服务约束](https://docs.apify.com/api/v2/actors-runs-post)。无法确认预算有效时仅预览。客户端停止等待不保证远端已取消。

## 维护（Maintenance）

这是本项目的同名适配入口。保留[上游快照及来源](../../upstream/SOURCE.md)原文。安装时使用指向本目录的相对软链接，按真实路径解析资源。升级后复核来源、依赖和授权边界。
