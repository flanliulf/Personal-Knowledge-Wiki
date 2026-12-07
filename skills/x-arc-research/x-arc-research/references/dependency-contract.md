# 依赖契约（Dependency Contract）

默认从检索脚本所在包向上定位仓库的 `skills/last30days/last30days/`。独立安装时，用 `--engine-root` 传入含 `SKILL.md` 的这个内层目录，并保留同级的 `upstream/UPSTREAM-MANIFEST.json`。目录从脚本位置解析，显式相对路径从调用者的工作目录解析。

脚本先核对清单的固定 SHA-256，再以源目录为根校验 `files` 中全部 187 个文件。清单中的 `upstream_documents` 供归档核验，仓库级说明和许可不参与引擎加载。仅显式指定旧快照且没有包外清单时，接受原固定哈希的包内清单并校验全部 188 项。清单不符或文件缺失、被改动时停止，不能降级到未校验的引擎。

升级时先按上游 Git 文件树核对来源和文件，再同步清单、脚本中的 `PIN` 与 `MANIFEST`，复测默认及显式路径和拒绝用例。

固定上游为 [last30days-skill 4.1.0 源码](https://github.com/mvanhorn/last30days-skill/tree/d2c8949ad189929c0423d3d67018ae1326fc6a31/skills/last30days)。版本更新时复核以下接口。

- `scripts/last30days.py` 的 `doctor --cached --json` 是运行前诊断，实际查询是否成功以报告的 X 来源状态为准。`--research-only --search=x --plan=- --json-profile=raw` 提供研究接口。`--max-source-fetches` 随实际查询数设置。
- [范围适配脚本](../scripts/scoped_engine.py) 在子进程内收窄上游站点、配置选择和诊断探测。Arc 登录处理沿用上游实现。适配仅对固定版本有效。
- `scripts/lib/schema.py` 定义来源状态、原帖、候选、分组、互动和日期。对缺失或无法识别的结构报告错误，避免将依赖变更当成无结果。
- 回归验证应含一个正向领域、一个狭窄方向、精确词候选、缺少授权、配置选择、限流、部分结果和超出日期窗口的帖子。检查输出中只出现允许导出的字段，然后用项目内置 skills-lint 检查最新源包。

## 宿主安装与异常验收（Host Installation and Failure Tests）

仓库安装链接指向内层源包。运行脚本从真实路径解析依赖，不通过另一个宿主入口寻找引擎。单独复制两个内层目录会漏掉包外清单。升级时同时复查 scoped_engine.py 使用的浏览器配置表、配置目录枚举、来源限制和 doctor 探针。保留对选定配置以外路径的拒绝测试。

返回成功、部分成功或无结果时，来源记录、分组和排序结果必须是数组，日期窗口必须有效。结构异常时报告 schema_error 并退出 1，覆盖计数保持为零，不能据此判断 X 没有帖子。来源明确报告授权失败或限流时保留原错误分类。
