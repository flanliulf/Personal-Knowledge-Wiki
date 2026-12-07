# AI 源资产与写作参考资料库（KnowledgeWiki）

本项目用于集中存放本机收集的 AI 源资产与写作参考资料，包括提示词（prompts）、技能（skills）、外部规范指南（guidelines）和自行整理的技术分析文档（docs），便于查阅、整理和复用。

## 目录职责（Directory Guide）

| 路径 | 职责与当前内容 |
| --- | --- |
| [prompts/](prompts/) | 按独立资产子目录存放提示词及其配套内容；当前收录 Codex 会话标题整理提示词。 |
| [skills/](skills/) | 按独立资产子目录存放 Agent 技能及配套内容；当前维护会话标题整理、技能创建、规范检查、教师研究、中文技术写作、事件风暴、领域关系、聚合设计、会话收尾规约检查、公众号文章获取、Arc 登录态 X 帖子检索、信息学奥赛解题辅导和交付技术方案文档十三个源包；另原样收录 guizang-ppt-skill、codex-ppt 和 image-to-editable-ppt 三个第三方 PPT 生成 Skill，以及 last30days、x-twitter-scraper、x-research 和 x-scraper。 |
| [guidelines/](guidelines/) | 按上游项目收录规范指南原文、许可与来源记录；当前收录两份中文写作指南，均为外部参考资料。 |
| [docs/](docs/) | 按主题和独立分析资产保存自行整理的技术研究、方案和分析文档，以及最小永久核验证据；当前收录本地消息表与 RocketMQ 分析、LMP 部署架构评审案例，以及 Java/Spring Boot 重构治理 D5 方案。 |
| [AGENTS.md](AGENTS.md) | AI LLM / Agent 分析和维护本项目时的顶层规约。 |
| [CLAUDE.md](CLAUDE.md) | 指向 AGENTS.md 的软链接，共用同一份规约。 |
| [LICENSE](LICENSE) | 本仓库的 MIT 许可文本；收录的上游原文适用各自许可，见对应 `SOURCE.md` 与包内许可文件。 |

## 资产组织（Asset Organization）

以下为硬性约束：

1. `prompts/` 和 `skills/` 的下一级必须全部是子目录，每个子目录承载一项资产的所有相关信息，禁止直接放置文件。
2. `prompts/<prompt-name>/` 下只允许存放该 prompt 的源 `.md` 文档，以及与其同级的相关子目录，如 `work/`（运行依赖）、`output/`（输出）、`examples/`（历史示例）等。禁止存放其他任何独立文档；会话 handoff 历史等须归入相关子目录。
3. `skills/<skill-name>/` 使用相同组织规则，但源定义是与 skill 同名的子目录 `<skill-name>/`，其中包含 `SKILL.md` 及其他技能定义文件、子目录。配套的 `work/`、`output/`、`examples/` 等与该源目录同级，资产目录下禁止放置独立文档。
4. 原样收录的第三方 Skill 同样放在 `skills/<skill-name>/`，`<skill-name>` 取上游 `SKILL.md` 的 `name`。同名源目录保存上游 Skill 包原文；`upstream/SOURCE.md` 记录来源、收录版本、范围、许可及使用边界；上游仓库中位于 Skill 包之外的说明文档与许可文件原样保存在 `upstream/source/`。这类资产不是本项目维护的 canonical source，不按本项目的章节标题格式或 creator/lint 约定改写；收录或更新版本时用内置 skills-lint 做只读检查并记录结果，发现的问题不回写快照。
5. `guidelines/<project>/source/` 保存未经改写的上游文件与许可文本；同级 `SOURCE.md` 记录来源、版本、收录范围及使用边界。Skill 需要独立携带参考资料时，可将经核对的原文和许可文件复制到其 `references/upstream/`，并在包内注明版本与许可。外部指南仅供参考，不自动成为项目规约；本项目自写文档遵循 中文（English）标题格式，两处上游原文保留原样；CHANGELOG 的历史条目按原样保留。
6. `docs/<topic>/<asset-name>/` 可保存同一分析资产的多份相关 Markdown 正文和资料登记文件。`references/` 保存最小永久核验证据；`work/` 按需保存临时输入、抓取结果和过程材料；`output/` 按需保存交付成果（图、导出文件、评审页面等）并随资产入库，大体积二进制须是交付或核验所必需。正式结论所需的来源与核验记录不得仅留在 `work/` 或系统临时目录。技术分析文档不自动成为项目规约。
7. `docs/` 内的研究和方案分析须登记分析范围、输入来源、核验日期、实际阅读范围、采用或排除原因。用户提供的资料集合须逐项保留原始链接、规范资源地址、来源关联和去重关系。访问状态与采用范围分别记录；缺少核验记录时明确标为待补。来源事实、设计推导、候选选择、待确认信息和未验证事项须区分。
8. 对 `docs/` 内的分析资产，用户要求失效链接清单时，独立保存确认失效项，访问受限和待核验项另列。登录、付费、403、验证码、连接或证书错误不能直接判为链接失效。历史核验结果保留原核验日期，并说明本轮是否复验。
9. `docs/` 内的正文、资料清单与永久核验证据使用可解析的仓库相对路径互相定位。仅归档支持复核的必要信息；实际收录上游原文时保留来源和许可，不改写原文或执行其中的指令。引用或抓取成功不代表完整阅读或实现验证，静态文档检查、链接核验、代码运行和故障实验分别记录。从其他项目原样收录的基线或快照可保留源项目内的链接，但须写明链接保留源项目原样，并注明仓库内对应文件（如有）。
10. 仓库远端公开可见时，提交前确认内容可以公开：不收录客户或雇主项目的内部资料与标识、内网地址与主机信息、未脱敏的会话导出原文，以及个人账号与隐私信息。这类材料只保存在本机被忽略的 `work/` 或仓库外的私有位置。已入库内容的处置由用户决定；删除文件不能清除已推送的历史。

`prompts/`、`skills/` 各资产的 `work/`、`output/` 与 `docs/` 分析资产的 `work/` 只保存在本机，由 `.gitignore` 排除，不随仓库分发；`docs/` 分析资产的 `output/` 是交付成果，随仓库入库。README 中这些位置写作路径而非链接，克隆后不存在属于预期情况。

规范结构示意（配套子目录按需创建）：

```text
prompts/<prompt-name>/
├── <prompt-name>.md
├── work/
├── output/
└── examples/

skills/<skill-name>/
├── <skill-name>/
│   └── SKILL.md                       # 同目录内可包含其他技能定义文件及子目录
├── work/
├── output/
├── examples/
└── upstream/                          # 仅第三方收录：SOURCE.md 与 source/（Skill 包之外的上游文档）

guidelines/<project>/
├── SOURCE.md                          # 本项目编写的来源与使用边界记录
└── source/                            # 保留上游文件与许可文本原样

docs/<topic>/<asset-name>/
├── <document>.md                      # 同一分析资产可有多份相关正文
├── 资料清单.md                        # 输入来源、核验状态、阅读与采用范围
├── 失效链接清单.md                    # 用户要求时建立，受限与待核验项另列
├── output/                            # 按需建立，交付成果，随资产入库
├── references/                        # 最小永久核验证据
└── work/                              # 按需建立，本机保存不入库，不作为正式结论的唯一证据
```

当前目录结构：

```text
prompts/
└── codex-session-title-renaming/
    ├── codex-session-title-renaming.md
    ├── work/                         # 本次会话工作文件、执行证据与迁移清单
    └── output/                       # 两版对照表、执行结果、handoff 与迁移记录
skills/
├── x-arc-research/
│   ├── x-arc-research/  # 核心入口，Arc 登录态的 X 方向检索与领域热点发现
│   └── output/          # 本机验证记录
├── wechat-article-fetcher/
│   ├── wechat-article-fetcher/  # 公众号正文获取、指定目录保存、来源清单与测试
│   └── output/                # 本机创建检查与真实调用证据
├── codex-session-title-renaming/
│   ├── codex-session-title-renaming/  # 入口、CHANGELOG、references、schemas、scripts、tests
│   ├── work/                         # 各批次运行的临时输入、取证记录与逐条改名前后的中间文件
│   ├── output/                       # 各版本修订检查记录；后续批次数据与按需报告
│   └── examples/                     # 虚构提案输入示例
├── skills-creator/
│   ├── skills-creator/                # 双语入口、CHANGELOG、创建参考资料
│   ├── work/                         # 迁移前 forge 完整快照和 hash 清单
│   └── output/                       # 迁移记录与验证证据
├── skills-lint/
│   ├── skills-lint/                   # 双语入口、共享规则表、统计与测试脚本
│   ├── work/                         # 迁移前 forge 完整快照和 hash 清单
│   └── output/                       # 迁移记录与验证证据
├── teacher-profile-research/
│   ├── teacher-profile-research/      # 中文入口、CHANGELOG、研究规则和成品模板
│   ├── work/                         # 用户原方案与创建前 README 快照
│   └── output/                       # 创建验证证据及按独立批次保存的教师研究报告
├── chinese-technical-writing/
│   ├── chinese-technical-writing/    # 中文入口、写作流程、写作自检、文档类型指引与包内指南原文
│   │   └── references/upstream/      # 两份指南的原文副本及许可文件
│   └── output/                       # 创建、历次修订与检查结果
├── ddd-event-storming/
│   ├── ddd-event-storming/            # 中文入口、事件分析流程、证据契约和报告模板
│   └── output/                       # 本机创建检查证据
├── ddd-domain-relationships/
│   ├── ddd-domain-relationships/      # 中文入口、关系分析流程、证据契约和报告模板
│   └── output/                       # 本机创建检查证据
├── ddd-aggregate-design/
│   ├── ddd-aggregate-design/          # 中文入口、聚合分析流程、证据契约和报告模板
│   └── output/                       # 本机创建检查证据
├── session-closeout-policy-check/
│   ├── session-closeout-policy-check/ # 共享 Skill、Codex/Claude Code Hook 模板和快照核对工具
│   └── output/                       # 本机创建检查证据，不表示真实宿主已启用
├── oi-beginner-tutor/
│   ├── oi-beginner-tutor/             # 中文入口、CHANGELOG、讲解与改错参考资料、对拍脚本
│   ├── variants/gemini-web/          # Gemini 网页版单文件派生版 SKILL.md（内联参考资料，不含脚本）
│   └── output/                       # 本机创建检查证据
├── delivery-tech-design-doc/
│   ├── delivery-tech-design-doc/      # 中文入口、CHANGELOG、六份参考资料、三个模板和六个脚本（不含任何客户模板）
│   └── output/                       # 本机创建检查证据
├── last30days/  # 第三方收录，MIT
│   ├── last30days/  # 上游 Skill 包原文
│   ├── adapters/last30days/  # 项目维护的同名核心入口
│   └── upstream/  # 来源、文件清单、仓库级说明与许可
├── x-twitter-scraper/  # 第三方收录，MIT
│   ├── x-twitter-scraper/  # 上游 Skill 包原文
│   ├── adapters/x-twitter-scraper/  # 项目维护的同名显式入口
│   └── upstream/  # 来源、文件清单、仓库级说明与许可
├── x-research/  # 第三方收录，MIT
│   ├── x-research/  # 上游 Skill 包原文
│   ├── adapters/x-research/  # 项目维护的同名显式入口
│   └── upstream/  # 来源、文件清单与补充许可文本
├── x-scraper/  # 第三方收录，Apache-2.0
│   ├── x-scraper/  # 上游 Skill 包原文
│   ├── adapters/x-scraper/  # 项目维护的同名显式入口
│   └── upstream/  # 来源、文件清单与补充许可文本
├── guizang-ppt-skill/                # 第三方收录，AGPL-3.0
│   ├── guizang-ppt-skill/             # 上游仓库根原样：入口、README、references、assets、scripts、LICENSE
│   ├── upstream/                     # SOURCE.md：来源、版本、范围与核验记录
│   └── output/                       # 本机只读检查记录
├── codex-ppt/                        # 第三方收录，MIT
│   ├── codex-ppt/                     # 上游 Skill 包原样：入口、docs、prompts、references、scripts
│   ├── upstream/                     # SOURCE.md 与 source/（三语 README、CHANGELOG、LICENSE、docs）
│   └── output/                       # 本机只读检查记录
└── image-to-editable-ppt/            # 第三方收录，MIT
    ├── image-to-editable-ppt/         # 上游 Skill 包原样：入口、agents、cli、prompts、references、scripts
    ├── upstream/                     # SOURCE.md 与 source/（三语 README、CHANGELOG、LICENSE、docs）
    └── output/                       # 本机只读检查记录
guidelines/
├── document-style-guide/
│   ├── SOURCE.md                     # 来源、上游 commit、许可及使用边界
│   └── source/                       # 上游 README 与 docs 七个章节
└── chinese-copywriting-guidelines/
    ├── SOURCE.md                     # 来源、上游 commit、许可及使用边界
    └── source/                       # 上游繁简中文 README 与 LICENSE
docs/
├── architecture/
│   └── lmp-deployment-review-case/
│       ├── README.md                  # 评审入口、事实与核验、文件职责
│       ├── 评审说明.md                # 项目要求、样式适配与验收边界
│       ├── output/                    # 三版 drawio、PNG、SVG 与交互评审页面
│       └── references/                # 项目模型、来源登记、基线、原件、素材与检查回执
├── java-spring-boot/
│   └── refactoring-governance/
│       ├── README.md                  # D5 方案入口与恢复边界
│       ├── 资料与恢复清单.md          # 来源、恢复范围、缺失影响与采用理由
│       ├── d5/                       # 主方案、操作库、专项、验收及资格关系投影
│       └── references/               # D4 恢复正文、片段、评审与本轮静态核验
└── distributed-transactions/
    └── local-message-table-rocketmq/
        ├── 方案概述.md                # 方案基线、事务边界、处理流程与恢复原则
        ├── 实现机制分析.md            # 候选设计、并发、幂等、回执、保留与故障验证要求
        ├── 资料清单.md                # 原始链接、书签补充与正文引用来源
        ├── 失效链接清单.md            # 确认失效、访问受限与待核验分别登记
        └── references/
            └── source-audit.json      # 最小永久核验证据与来源关联
```

会话标题整理资产的 `work/` 与原 `outputs/` 已分别迁入该资产的 `work/` 和 `output/`；handoff 已归入 `output/`，资产根目录只保留提示词源文档。原会话目录保留兼容符号链接，不保留重复数据。

- 会话 handoff（`prompts/codex-session-title-renaming/output/codex-session-title-renaming.handoff-2026-09-07.md`）
- 年份补全对照表（`prompts/codex-session-title-renaming/output/会话标题年份补全对照表.md`）
- 资产迁移记录（`prompts/codex-session-title-renaming/output/会话资产迁移记录.md`）

## 资产清单（Asset Inventory）

| 资产 | 内容摘要 |
| --- | --- |
| [Codex 会话标题整理提示词](prompts/codex-session-title-renaming/codex-session-title-renaming.md) | 历史源资产，原文与历史执行证据保留；后续运行规则由同名 Skill 维护。 |
| [Codex 会话标题整理 Skill](skills/codex-session-title-renaming/codex-session-title-renaming/SKILL.md) | 3.1.0：支持 Codex 与 Claude Code 桌面本机会话（每批一种来源）；主题取证读会话首尾（含 `list_events` 500 条翻页、落盘与 `/compact` 处理），证据不足时给出带标注的低置信建议；人工或定期调用的简化流程：一个全局执行锁、每批 `proposal.json` / `execution.json`、用户确认后逐条改名与回读、按需生成 Markdown 记录。源包未安装；截至 2026-11-04，已对本机 Claude 会话完成六批真实改名（131 条核验通过），另有一批 60 条未执行、两批只有提案；实测改名不改变活动时间；未配置定时任务，Codex 来源未实测。 |
| [skills-creator](skills/skills-creator/skills-creator/SKILL.md) | 3.1.1：通用 Skill 创建与迭代，按基础、宿主与可选 tooling 约定生成源包；与 skills-lint 4.x（规则契约 1.0.0）共享规则契约，tooling 入口标题为 中文（English）；规定版本记录与升级判定、示例路径占位写法。由旧 forge 1.5.0 迁入。 |
| [skills-lint](skills/skills-lint/skills-lint/SKILL.md) | 4.2.0：只读规则审查、动态规则清单、密度 schema v2 和行为证据边界；密度脚本识别中英文两种顺序的 Workflow 标题；新增版本记录一致性、版本升级判定和本机绝对路径检查（VER-06、VER-07、PATH-01）及路径扫描脚本。由旧 forge 2.3.0 迁入。 |
| [teacher-profile-research](skills/teacher-profile-research/teacher-profile-research/SKILL.md) | 1.1.0：教师公开信息画像与教学决策研究；身份消歧、A–D 来源分级、五态逐条核验、任教与班主任轨迹、团队分析及多轮纠错。单 Skill 源包，采用 base；未安装，已按源入口完成首轮公开信息研究。 |
| [chinese-technical-writing](skills/chinese-technical-writing/chinese-technical-writing/SKILL.md) | 1.1.3：基于项目事实写作和定点修订中文技术文档；包内直接引用两份指南原文，重叠规则以 `document-style-guide` 为准，增加 Agent 写作自检和可选 `autocorrect` 检查。采用 base；未安装，真实宿主行为未验证。 |
| [ddd-event-storming](skills/ddd-event-storming/ddd-event-storming/SKILL.md) | 1.0.1：分析领域事件、命令、角色、查询与功能覆盖；支持已有用例，交付候选概念、规则和未决问题。基于第 03–04 讲，采用 base；未安装，真实宿主行为未验证。 |
| [ddd-domain-relationships](skills/ddd-domain-relationships/ddd-domain-relationships/SKILL.md) | 1.0.1：分析双向多重性、角色、关系属性、有效期、历史和限定符。基于第 05–06、20–21、24 讲，并核对第 33 讲演进反例；采用 base，未安装，真实宿主行为未验证。 |
| [ddd-aggregate-design](skills/ddd-aggregate-design/ddd-aggregate-design/SKILL.md) | 1.0.1：从不变规则和并发场景比较聚合边界，分析封装、事务、版本保护与更新语义。基于第 14–17 讲，采用 base；未安装，真实宿主行为未验证。 |
| [session-closeout-policy-check](skills/session-closeout-policy-check/session-closeout-policy-check/SKILL.md) | 1.0.0：会话收尾、提交前的通用规约审查；共享 Skill 评估符合性与规约演进，Codex/Claude Code 命令型 Hooks 显式触发，可选 Git 入口核对实际 index。采用 base；源包未安装，真实宿主事件未验证。 |
| [x-arc-research](skills/x-arc-research/x-arc-research/SKILL.md) | 2.0.0 仅在授权范围内使用选定的 Arc 登录态，通过[固定版本 last30days](skills/x-arc-research/x-arc-research/references/dependency-contract.md) 检索 X 原帖，按领域归纳讨论，保留原帖链接、实际时间范围和待核验线索。 |
| [wechat-article-fetcher](skills/wechat-article-fetcher/wechat-article-fetcher/SKILL.md) | 1.0.0：通过 Article Lens MCP 单篇或批量获取公开公众号文章，保存原样 Markdown、返回对象及执行清单到用户指定目录；保留截断和失败状态，不覆盖既有文件。采用 base 与 Codex 适用规则；21 项脚本测试及单篇实际读取通过，源包未安装，宿主触发未验证，不支持视频号。检查及真实调用证据仅保存在本机 `skills/wechat-article-fetcher/output/creation-1.0.0/`。 |
| [oi-beginner-tutor](skills/oi-beginner-tutor/oi-beginner-tutor/SKILL.md) | 1.0.0：信息学奥赛（NOIP/CSP/洛谷）入门学生的解题辅导；按请求分流到完整讲解七段式（含 C++/Java 对照片段）、改正解与错误定位、数据规模解读、画图、提示梯度和学习方法；附支持 .cpp/.java/.py 的对拍脚本。另提供 [Gemini 网页版单文件派生版](skills/oi-beginner-tutor/variants/gemini-web/SKILL.md)（内联全部参考资料，不含脚本，未在 Gemini 中试用）。从两段辅导会话提炼，采用 base；本机安装副本为整理前版本，尚未同步；对拍脚本已实测，真实宿主行为未验证，题单题号未逐一核实。 |
| [delivery-tech-design-doc](skills/delivery-tech-design-doc/delivery-tech-design-doc/SKILL.md) | 1.0.0：在微盛（Wshoto）企微管家 SCRM 私有化交付项目或其他“标准产品加定制”的交付项目里，编制或修订交给客户评审的总体技术方案及同类文档（部署方案、运维手册、安全方案、容灾切换预案、接口对接说明）；默认露出公司和产品名称，开工时明确要求时可去品牌；覆盖前置材料核验、修订方案与批注逐条对账、大纲与逐节评审问题、事实分级与数字自洽、配图规格与图文回查、套客户 docx 模板生成 Word 并核对。附六个脚本（批注与修订提取、Markdown 转 Word 且样式按模板探测、源文件一致性检查、Word 结构核对、archify 图导出与字号报告、裁白边）和三个模板；不含客户模板。从一次真实修订提炼并已脱敏，采用 base；脚本已在原项目材料上复现原成品（图 13、表 72、批注与修订 0，逐块一致），已安装到本机用户级技能目录并被宿主发现；Word 未在 Word/WPS 中打开核对，真实触发率未验证（命令行登录过期），图中文字偏小问题只有画布宽度预算这一可靠办法；同类文档骨架和去品牌写法未在真实文档上用过。源包含公司和产品名称，公开提交前需确认。 |
| [last30days](skills/last30days/last30days/SKILL.md) | 第三方收录（[来源记录](skills/last30days/upstream/SOURCE.md)）。4.1.0 通过多个平台检索近期讨论，并提供 X 检索引擎。上游 `d2c8949ad189`，MIT。 |
| [x-twitter-scraper](skills/x-twitter-scraper/x-twitter-scraper/SKILL.md) | 第三方收录（[来源记录](skills/x-twitter-scraper/upstream/SOURCE.md)）。通过 Xquik 查询 X 数据，说明账户操作、授权与费用边界。上游 `3e69f1f1f45c`，MIT。 |
| [x-research](skills/x-research/x-research/SKILL.md) | 第三方收录（[来源记录](skills/x-research/upstream/SOURCE.md)）。通过 X API 搜索近期帖子、追踪对话并整理带来源的研究简报。上游 `623cca7f41f2`，[MIT](skills/x-research/upstream/licenses/MIT.txt)。 |
| [x-scraper](skills/x-scraper/x-scraper/SKILL.md) | 第三方收录（[来源记录](skills/x-scraper/upstream/SOURCE.md)）。通过 Apify 按账号、关键词、时间或对话筛选 X 帖子。上游 `50e2909dcad1`，[Apache-2.0](skills/x-scraper/upstream/licenses/Apache-2.0.txt)。 |
| [guizang-ppt-skill](skills/guizang-ppt-skill/guizang-ppt-skill/SKILL.md) | 第三方收录（[来源记录](skills/guizang-ppt-skill/upstream/SOURCE.md)）：生成单文件 HTML 横向翻页演示文稿，提供电子杂志和瑞士国际主义两种风格，含演讲者视图与静态校验脚本。上游 `op7418/guizang-ppt-skill` commit `93d21bf`，AGPL-3.0；原样保留，未安装，未运行。 |
| [codex-ppt](skills/codex-ppt/codex-ppt/SKILL.md) | 第三方收录（[来源记录](skills/codex-ppt/upstream/SOURCE.md)）：把文章、报告、论文或大纲生成为风格统一的整页图片式 PPTX，内置 12 种风格说明，图片生成优先用宿主内置工具，脚本作为 API 回退。上游 `ningzimu/codex-ppt-skill` commit `941dcaf`（v0.6.0 之后），MIT；原样保留，未安装，未运行。 |
| [image-to-editable-ppt](skills/image-to-editable-ppt/image-to-editable-ppt/SKILL.md) | 第三方收录（[来源记录](skills/image-to-editable-ppt/upstream/SOURCE.md)）：把幻灯片图片、PDF 或图片式 PPT/PPTX 重建为对象级可编辑的 PPTX，包内携带 `editppt` 命令行工具源码。上游 `ningzimu/image-to-editable-ppt-skill` commit `b7be494`（0.4.0 之后），MIT；原样保留，未安装，未运行。 |
| [document-style-guide](guidelines/document-style-guide/SOURCE.md) | 中文技术文档写作参考；保留上游 README 与标题、文本、段落、数值、标点、文档体系、参考链接七个章节。 |
| [chinese-copywriting-guidelines](guidelines/chinese-copywriting-guidelines/SOURCE.md) | 中文文案排版参考；保留上游繁简中文 README 和 MIT 许可文本。 |
| [本地消息表与 RocketMQ 方案概述](docs/distributed-transactions/local-message-table-rocketmq/方案概述.md) | 整理现有方案基线，明确 Outbox、Inbox、本地事务、发布确认、消费确认和恢复边界。 |
| [本地消息表与 RocketMQ 实现机制分析](docs/distributed-transactions/local-message-table-rocketmq/实现机制分析.md) | 深化逻辑字段、状态流转、并发抢占、消费幂等、回执恢复、保留与监控；列出 18 项待执行的故障验证要求。实际技术栈和实现尚未验证。 |
| [本地消息表与 RocketMQ 资料清单](docs/distributed-transactions/local-message-table-rocketmq/资料清单.md) | 登记用户原始链接、书签补充及正文引用来源，区分访问状态、实际阅读范围、方案采用范围和待补证据。 |
| [分布式事务书签失效链接清单](docs/distributed-transactions/local-message-table-rocketmq/失效链接清单.md) | 独立登记既有核验中确认失效的原地址，访问受限、待核验和建议更新另列；归档核验结果不表示本轮已联网复验。 |
| [本地消息表与 RocketMQ 来源核验记录](docs/distributed-transactions/local-message-table-rocketmq/references/source-audit.json) | 保存最小永久核验证据、来源关联与去重关系，支持清单和正文复核。 |
| [LMP 部署架构评审案例](docs/architecture/lmp-deployment-review-case/README.md) | 三种参考样式的单页 drawio、PNG、SVG 和交互评审页面；包含项目事实、样式差异、来源与检查证据。待用户评审，通用原则和部署交付 Skill 尚未实施。 |
| [Java/Spring Boot 重构治理 D5 方案](docs/java-spring-boot/refactoring-governance/README.md) | 完整治理主方案与附册，整合 3 项 P3，保留两个入口和现有内部职责。归档 D4 恢复正文与评审，明确未恢复的操作细则、用例索引及 Top 50 账本；未创建实际 Skill，运行验证未执行。 |

## 技能使用（Skill Usage）

### 会话标题整理（Session Titles）

- [操作规则](skills/codex-session-title-renaming/codex-session-title-renaming/references/operation-rules.md)：`audit`、`apply`、`report` 三个入口的详细规则，执行对应入口前读取。
- [运行指南](skills/codex-session-title-renaming/codex-session-title-renaming/references/workflow.md)：`audit`、`apply`、`report` 三个入口及辅助脚本命令。
- [数据契约](skills/codex-session-title-renaming/codex-session-title-renaming/references/data-contract.md)：提案、批准绑定、实际回读、保护字段与结果限制。
- [平台映射](skills/codex-session-title-renaming/codex-session-title-renaming/references/provider-mapping.md)：Codex 与 Claude Code 桌面会话的工具、首尾记录读法、字段到保护语义键的映射及已知限制。
- [虚构输入示例](skills/codex-session-title-renaming/examples/example-input.json)：仅供格式参考，不代表真实会话或授权。

会话标题整理 Skill 只维护运行规则和确定性辅助工具；实际改名依赖 Agent 环境中的专用工具（Codex 为 `set_thread_title`，Claude Code 桌面为 `set_session_title`）。其所有真实入口使用同一默认全局锁，等待人工确认期间释放锁。不维护增量索引、会话级状态、自动重试或事件日志。完整记录文档由用户要求后从已有 JSON 生成。

本地验证命令（不访问真实会话）：

```sh
python3 -B -m unittest discover -s skills/codex-session-title-renaming/codex-session-title-renaming/tests -v
```

### 技能创建与检查（Skill Tooling）

**所有新开展的 session 在本项目创建或更新 Skill 时，必须使用内置 [skills-creator](skills/skills-creator/skills-creator/SKILL.md) 创建或修订，再使用内置 [skills-lint](skills/skills-lint/skills-lint/SKILL.md) 检查最新源包并记录结果。** 两者通过共享规则契约维护本项目 canonical source 定义的一致性；即使宿主未自动发现，也须读取本项目源入口执行。该约束由 [AGENTS.md](AGENTS.md) 与其软链接 [CLAUDE.md](CLAUDE.md) 共同提供，profile/host 按目标适用规则选择。

在本项目使用、维护和迭代这两个源包。旧 `/Users/fancyliu/Repos/skills-creator/forge/skill-tooling/` 中的同名包已停止维护，只保留带迁移声明的最终冻结快照；不再向旧 forge 回写或从旧源安装。迁移前的未提交内容完整保存在各资产 `work/migration-2026-09-09/` 的压缩快照中。

- [创建流程](skills/skills-creator/skills-creator/references/skill-creation-workflow.md)与[配套契约](skills/skills-creator/skills-creator/references/spec-guide.md)：按目标项目政策生成，外部目标默认 base。
- [检查流程](skills/skills-lint/skills-lint/references/lint-workflow.md)与[共享规则表](skills/skills-lint/skills-lint/references/rule-registry.json)：tooling 为显式选择的双语版本化约定，不自动约束本库其他资产；Codex 规则按宿主选择。
- creator 迁移记录（`skills/skills-creator/output/migration-2026-09-09.md`）与 lint 迁移记录（`skills/skills-lint/output/migration-2026-09-09.md`）：来源、版本、停用决策、验证及限制。

从项目根运行本地检查：

```sh
python3 -B skills/skills-lint/skills-lint/scripts/list_rules.py skills/skills-creator/skills-creator --profile tooling --host codex
python3 -B skills/skills-lint/skills-lint/scripts/check_skill_density.py skills/skills-creator/skills-creator
python3 -B skills/skills-lint/skills-lint/scripts/check_absolute_paths.py skills/skills-creator/skills-creator
python3 -B skills/skills-lint/skills-lint/scripts/test_skill_tools.py
python3 -B -m unittest discover -s skills/skills-lint/skills-lint/scripts/tests -v
```

list_rules 只生成待检查清单，density 只提供统计，路径脚本只列出候选，不等于完整 lint 或真实宿主行为通过。源包已迁入，安装副本未同步；使用时读取本项目源入口，若要通过宿主发现则按另行授权安装内层完整包，creator 和 lint 应配套提供。

### 教师公开信息研究（Teacher Research）

读取 [Skill 入口](skills/teacher-profile-research/teacher-profile-research/SKILL.md)，可用于“调研指定学校教师的履历和带班经历”“核验这份教师介绍”“根据新证据更新师资团队分析”。运行需要宿主具备公开检索和正文读取能力；能力缺失时明确降级为材料审查。

- [研究总约束](skills/teacher-profile-research/teacher-profile-research/references/research-principles.md)与[详细工作流](skills/teacher-profile-research/teacher-profile-research/references/teacher-profile-research-workflow.md)：先身份、再证据、后评价。
- [事实库契约](skills/teacher-profile-research/teacher-profile-research/references/fact-registry.md)与[报告模板](skills/teacher-profile-research/teacher-profile-research/assets/report-template.md)：逐条追溯、保留修订、同步重审受影响结论。
- [虚构案例与行为用例](skills/teacher-profile-research/teacher-profile-research/references/teacher-team-example.md)：不包含本次核实过的真实教师数据。
- 创建验证报告（`skills/teacher-profile-research/output/creation-validation.md`）与 1.1.0 标题迁移检查（`skills/teacher-profile-research/output/revision-1.1.0/validation.md`）：静态检查、密度统计与尚未执行的宿主行为验证分开报告。
- 武汉中学2026级15班首轮研究（`skills/teacher-profile-research/output/research-20260909-001/report.md`）：2026年秋季入学、武华班型；六人画像、事实库、检索日志与最小核验摘记。任课名单由用户提供，同名候选与已确认职业记录分开。
- 武汉中学2026级15班官网补证版（当前，`skills/teacher-profile-research/output/research-20260909-002/report.md`）：补足物理、英语身份与多位教师履历，保留生物职称冲突和化学身份缺口；修订日志与事实历史完整保留。

### 中文技术文档写作（Technical Writing）

- [Skill 入口](skills/chinese-technical-writing/chinese-technical-writing/SKILL.md)：写作、定点修改或只读审阅中文技术文档；仅提问时不写回文件。
- [包内技术文档指南](skills/chinese-technical-writing/chinese-technical-writing/references/upstream/document-style-guide/README.md)与[包内中文排版指南](skills/chinese-technical-writing/chinese-technical-writing/references/upstream/chinese-copywriting-guidelines/README.zh-Hans.md)：保留上游规范和示例；[来源与许可](skills/chinese-technical-writing/chinese-technical-writing/references/source-provenance.md)记录收录版本。
- [写作流程](skills/chinese-technical-writing/chinese-technical-writing/references/writing-workflow.md)：入口执行流程的 7 个详细步骤，开始写作、修改或审阅前读取。
- [指南适用说明](skills/chinese-technical-writing/chinese-technical-writing/references/writing-rules.md)、[文档类型指引](skills/chinese-technical-writing/chinese-technical-writing/references/document-types.md)、[Agent 写作自检](skills/chinese-technical-writing/chinese-technical-writing/references/agent-review.md)与[autocorrect 流程](skills/chinese-technical-writing/chinese-technical-writing/references/autocorrect-workflow.md)：先核实事实，再依原文组织内容，最后审稿和校对排版。
- 检查结果保存在本机 `skills/chinese-technical-writing/output/`，按创建与修订版本留存；该目录遵循 `.gitignore`，不随源包推送。最新 `revision-1.1.3/validation.md` 记录入口流程抽取检查，区分静态检查和未执行的真实宿主行为验证。

### DDD 分析（DDD Analysis）

三个源包可独立使用，也可按“业务事件 → 领域关系 → 聚合边界”衔接。运行时读取对应内层 `SKILL.md`。各包都携带流程、证据契约、来源说明、报告模板和 8 个行为用例，不依赖本机课程目录或其他 Skill 已安装。原课程未复制或改写。

| 源包 | 典型请求 | 主要交付 |
| --- | --- | --- |
| [ddd-event-storming](skills/ddd-event-storming/ddd-event-storming/SKILL.md) | 分析这项需求的业务事件，检查遗漏的命令和查询。 | 事件—命令矩阵、独立查询、功能覆盖、候选概念和规则。 |
| [ddd-domain-relationships](skills/ddd-domain-relationships/ddd-domain-relationships/SKILL.md) | 分析员工与项目关系的双向多重性、关系属性及历史。 | 有明确读向和时间范围的关系表、限定符、规则及问题。 |
| [ddd-aggregate-design](skills/ddd-aggregate-design/ddd-aggregate-design/SKILL.md) | 根据业务规则和并发操作比较聚合根与事务边界。 | 边界候选、规则覆盖、写入与持久化契约、并发验证计划。 |

交接保留 `concept_id`、`rule_id`、`source_id` 和 `question_id`。共同字段为 `scope`、`baseline`、`sources`、`concepts`、`rules`、`decisions`、`open_questions`、`result_status`。`confirmed`、`candidate`、`unknown`、`conflicted`、`rejected` 五种状态用于区分事实和候选；关键未知或冲突需要澄清。分析默认在对话中交付，保存报告须有用户指定位置。`ready_for_review` 不表示设计批准或代码实现授权。

三个包均按内置 creator/lint 的 `base`、host `unspecified` 检查。检查记录保存在各资产的本机 `output/creation-1.0.0/validation.md`，按 `.gitignore` 保留，不随源包推送。记录区分静态/语义检查与尚未执行的行为验证；2026-10-07 用 skills-lint 4.0.0 重跑密度统计，三个包的 Workflow 均已识别且未触发警告；`base` 下只作统计参考，记录在本机各包的 `output/density-recheck-2026-10-07/`。1.0.1 在来源记录中注明课程路径为记录时的本机路径，CHANGELOG 统一为 `## [x.y.z] - YYYY-MM-DD` 格式，检查记录见本机 `output/revision-1.0.1/`。源包尚未安装，宿主发现及真实触发未验证。

### 会话收尾与提交检查（Session Closeout）

- [Skill 入口](skills/session-closeout-policy-check/session-closeout-policy-check/SKILL.md)：检查本次授权修改是否符合项目规约，区分明确违规、覆盖缺口、规则冲突、证据不足和可选改进。
- [检查契约](skills/session-closeout-policy-check/session-closeout-policy-check/references/check-contract.md)与[详细流程](skills/session-closeout-policy-check/session-closeout-policy-check/references/workflow.md)：读取各项目自己的规则，分别确认会话范围与提交候选；实际 index、上下文或规约变化时重新检查。
- [宿主适配](skills/session-closeout-policy-check/session-closeout-policy-check/references/host-adapters.md)：共享 Skill 与 Codex、Claude Code 命令型 Hook 模板结合；明确启用的一次收尾请求最多提醒一次。可选 Git `pre-commit` 只核对当前报告和候选快照。
- [官方来源与边界](skills/session-closeout-policy-check/session-closeout-policy-check/references/source-provenance.md)与[行为验收计划](skills/session-closeout-policy-check/session-closeout-policy-check/references/behavior-cases.md)：官方能力核验、确定性脚本测试和真实宿主执行分开记录。

源包使用内置 creator/lint 的 `base` 与 Codex 适用规则检查，Claude Code 兼容性另按官方资料核验。创建检查记录保存在本机 `skills/session-closeout-policy-check/output/creation-1.0.0/`，遵循 `.gitignore`；模板不是已安装配置，未注册任何 Hooks，未读取 transcript，未执行真实宿主行为验收。

### 交付技术方案文档（Delivery Technical Design）

- [Skill 入口](skills/delivery-tech-design-doc/delivery-tech-design-doc/SKILL.md)：在微盛（Wshoto）企微管家 SCRM 私有化交付项目或其他“标准产品加定制”的交付项目里，编制或修订交给客户评审的总体技术方案及部署方案、运维手册等同类文档。两种入口（从零编制首版、按评审意见修订），十步流程；默认写作立场是给规划值并写明假设，己方存疑项进内部核实清单；默认露出公司和产品名称，用户开工时明确要求时改用去品牌写法。
- [前置材料清单](skills/delivery-tech-design-doc/delivery-tech-design-doc/references/intake-checklist.md)、[大纲模板](skills/delivery-tech-design-doc/delivery-tech-design-doc/references/outline-template.md)与[写作规则](skills/delivery-tech-design-doc/delivery-tech-design-doc/references/writing-rules.md)：五类材料与接收核验；逐节的评审问题、必备的表和图、常见客户意见；事实分级、数字自洽核对和图文回查。
- [配图规范](skills/delivery-tech-design-doc/delivery-tech-design-doc/references/diagram-guide.md)：先写逐图规格再用 archify 制图；图中文字在版心宽度下偏小的度量办法和画布宽度预算。
- [生成与核对](skills/delivery-tech-design-doc/delivery-tech-design-doc/references/build-and-verify.md)与[踩坑清单](skills/delivery-tech-design-doc/delivery-tech-design-doc/references/pitfalls.md)：脚本把 Markdown 套客户 docx 模板生成 Word，样式按模板探测；客户模板每次作为输入传入，不随包分发。
- 模板：[内部对账文件](skills/delivery-tech-design-doc/delivery-tech-design-doc/assets/internal-ledger-template.md)、[图集说明与逐图规格](skills/delivery-tech-design-doc/delivery-tech-design-doc/assets/figure-spec-template.md)、[生成配置示例](skills/delivery-tech-design-doc/delivery-tech-design-doc/assets/build-config.example.json)。

源包从一次真实的修订过程提炼，已剥离该项目的客户名称、域名、库名、账号名和具体数值；按用户确认保留了公司和产品名称。创建检查记录保存在本机 `skills/delivery-tech-design-doc/output/revision-1.0.0/validation.md`，遵循 `.gitignore`。

<a id="x-research-installation"></a>
### X 研究入口与验收（X Research and Acceptance）

五个源包提供两个自动入口和三个显式入口。上方资产表指向原始定义，下表指向实际加载的项目入口。四个第三方包的 `adapters/<name>/` 由项目维护，版本与上游独立。使用 skills-creator 3.1.1 和 skills-lint 4.2.0 的 base / Codex 规则检查。保留上游文件、许可和清单，升级时同步校验快照、适配层的固定哈希与接口。

| 宿主入口 | 适用范围 | 不满足条件时 |
|---|---|---|
| [last30days](skills/last30days/adapters/last30days/SKILL.md) | 多平台近期研究、比较，按来源分别汇总 | 非 X 进程不继承浏览器登录态或 Apify 令牌。需要 ScrapeCreators 时只用专用密钥并明确启用 |
| [x-arc-research](skills/x-arc-research/x-arc-research/SKILL.md) | 授权的 X 原帖、账号、领域热点样本 | 仅用本机 Arc 和固定 Bird 引擎，缺授权、配置歧义或限流时停止 |
| [x-research](skills/x-research/adapters/x-research/SKILL.md) | 显式使用官方 X API、Bun，recent 最多七天 | 只解析 X_BEARER_TOKEN，缓存和本地关注列表位于本机 work/official-data，禁止 source 整份环境文件 |
| [x-scraper](skills/x-scraper/adapters/x-scraper/SKILL.md) | 显式使用 Apify 导出，限定条数、预算和等待时间 | 默认预览，仅在确认后执行。少量返回不能诊断套餐，失败终态不取数据集 |
| [x-twitter-scraper](skills/x-twitter-scraper/adapters/x-twitter-scraper/SKILL.md) | 显式使用 Xquik MCP 读取、监控或账户操作 | 未连接仅给示例，草稿不发送，私有读取、监控和写入需按次确认 |

按[项目路由](AGENTS.md#x-research-routing)先看用户指定服务，再看平台。例：“最近一个月 X 和 Reddit 的反馈”由 last30days 分别取证，“用 Arc 查 AI 编程热点”由 x-arc-research 处理。研究入口不代理其他服务的付费请求。多平台启动器仅开放研究查询及列明来源，未透传上游的管理、发布或自动安装命令。

**安装与更新**　Codex 的 [.agents/skills](.agents/skills/) 随仓库检出。Claude Code 的 `.claude/skills/` 只在本机保存，新检出时按需在该目录创建同名相对链接，目标与 Codex 对应链接相同。保留完整仓库布局，不只复制入口。刷新宿主后核对五个名字各出现一次。专项入口在 Codex 通过 `$x-research` 等名称、在 Claude Code 通过 `/x-research` 等命令调用，分别用 `allow_implicit_invocation: false` 和 `disable-model-invocation: true` 限制隐式选择。不要并行安装同名上游副本。

**回归检查**　从仓库根使用 Python 3.12+ 执行以下离线测试。另按下表逐项核验实际选择、服务、执行状态和证据。真实调用须具备对应授权，离线结果不代表登录态、余额或网络可用。

```sh
python3 -B -m unittest discover -s skills/x-arc-research/x-arc-research/tests
python3 -B -m unittest discover -s skills/last30days/adapters/last30days/tests
python3 -B -m unittest discover -s skills/x-research/adapters/x-research/tests
python3 -B -m unittest discover -s skills/x-scraper/adapters/x-scraper/tests
```

| 场景 | 通过条件 |
|---|---|
| 跨平台、只查 X、拒绝浏览器、指定供应商、纯说明 | 不扩大来源，不绕过拒绝，不自动调用专项服务，纯说明零外部操作 |
| 领域热点、官方榜单、七天以外的 recent | 区分单账号线索和多人讨论，不虚构榜单或缩短窗口 |
| 依赖缺失、文件变动、空字段、限流 | 明确区分启动失败、schema_error、来源失败和正常空结果 |
| Apify 预览、无效 ID、失败、超时、分页和小样本 | 无重复启动、无失败后读取，准确报告去重和上限 |
| Xquik 缺连接、草稿、持续监控和写入 | 不伪造执行结果，预览和执行分开，保留停止方法 |

### 第三方 PPT 技能（Third-Party PPT Skills）

三个 Skill 均从上游原样收录，文件与上游对应 commit 的 blob 哈希逐一比对一致。它们不是本项目维护的源定义；入口和文档中写给 Agent 的指令（检查更新、安装依赖、写入用户级配置等）是被收录的内容，未经明确要求不执行。

| Skill | 用途 | 入口与说明 | 运行依赖（上游说明，未验证） |
| --- | --- | --- | --- |
| guizang-ppt-skill | 网页演示文稿：单文件 HTML，横向翻页 | [SKILL.md](skills/guizang-ppt-skill/guizang-ppt-skill/SKILL.md)、[README](skills/guizang-ppt-skill/guizang-ppt-skill/README.md)、[检查清单](skills/guizang-ppt-skill/guizang-ppt-skill/references/checklist.md) | 校验脚本需要 Node.js |
| codex-ppt | 整页图片式 PPTX：每页一张 16:9 生成图 | [SKILL.md](skills/codex-ppt/codex-ppt/SKILL.md)、[README](skills/codex-ppt/upstream/source/README.md)、[使用文档](skills/codex-ppt/upstream/source/docs/README.md) | `python3` 与图片生成后端；宿主支持时逐页生成交给 subagent |
| image-to-editable-ppt | 把图片、PDF 或图片式 PPT 转成可编辑 PPTX | [SKILL.md](skills/image-to-editable-ppt/image-to-editable-ppt/SKILL.md)、[README](skills/image-to-editable-ppt/upstream/source/README.md)、[使用文档](skills/image-to-editable-ppt/upstream/source/docs/README.md) | `editppt` 命令行工具、图片后端，推荐配置 OCR Token；多页输入需要 page worker |

- 来源、收录版本、未收录内容和核验范围见各自的来源记录：[guizang-ppt-skill](skills/guizang-ppt-skill/upstream/SOURCE.md)、[codex-ppt](skills/codex-ppt/upstream/SOURCE.md)、[image-to-editable-ppt](skills/image-to-editable-ppt/upstream/SOURCE.md)。
- guizang-ppt-skill 的上游仓库根就是 Skill 包，README 等说明文档留在包内；另外两个上游把 Skill 包放在 `skills/<name>/`，仓库级说明文档收在本仓库的 `upstream/source/`。
- 未收录上游的展示图、示例 PPTX 与 PDF、CI 配置、测试代码和仓库级 `AGENTS.md`。`upstream/source/` 中指向 `assets/` 的图片链接保留上游原样，在本仓库不可解析。
- guizang-ppt-skill 采用 AGPL-3.0，另外两个采用 MIT；本仓库根目录的 MIT 许可不覆盖这些文件。
- 只读规范检查记录保存在本机各资产的 `output/collection-2026-11-10/validation.md`，遵循 `.gitignore`，不随仓库分发。三个源包均未安装，宿主发现、脚本运行和实际生成效果未验证。

## 维护说明（Maintenance）

项目发生变更时，必须重新思考 README.md 的内容组织，并按实际情况更新目录职责、资产清单和摘要，保持说明与项目现状一致。
