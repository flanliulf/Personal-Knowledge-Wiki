---
name: delivery-tech-design-doc
description: "Draft or revise customer-facing delivery technical documents for 微盛 (Wshoto) 企微管家 SCRM private-deployment projects, or any project that delivers a standard product plus customization: the overall technical design (总体技术方案) and sibling documents such as 部署方案, 运维手册, 安全方案, 容灾切换预案, 接口对接说明. Covers the whole job or any single stage: intake checks, revision plan, comment-by-comment ledger, outline and figure list, chapter writing, diagrams drawn with archify, and Word generation from the customer's own docx template. Use when the user mentions '总体技术方案', '交付技术方案', '部署方案', '运维手册', '行方批注', '评审意见修订', '批注对账', '按批注改一版', '套客户模板生成 Word', 'overall technical design', 'comment ledger', hands over a customer-reviewed delivery document to revise, or resumes such work from a handoff. Not for bid responses, contracts, acceptance reports, internal detailed design, new-system tech selection, plain Word editing (use docx), recovering architecture from code (use brownfield-context-builder), or a standalone diagram (use archify)."
allowed-tools: Read, Write, Edit, Bash, Grep, Glob
metadata:
  version: "1.0.0"
  author: "fancyliu"
---

## 技能说明（Overview）

在微盛（Wshoto）企微管家 SCRM 的私有化交付项目里，或其他“标准产品私有化部署加定制开发”的交付项目里，编制或修订交给客户评审的技术文档：《总体技术方案》，以及同一项目里的部署方案、运维手册、安全方案、容灾切换预案、接口对接说明等同类文档。读者是客户的网络、系统、安全、运维四条线：他们要靠这份文档申请机器和网络策略、审查互联网入口的保护措施、接手发布与排障。所以这份文档的成败标准只有一个：**不在项目组里的人能不能直接看懂并据此办事**。

交付物有四样，缺一样都不算做完：

1. 正文 Markdown 源（按章分文件）和按客户模板生成的 Word。
2. 图集：逐图规格、可编辑图源、插入 Word 的 PNG。
3. 内部对账文件：修订方案、设计口径决定、批注逐条对账、发出前内部核实项。它不发给客户。
4. 一段如实的交付说明：做了什么、核对了什么、哪些没有验证。

## 两种入口（Entry Points）

| 入口 | 判断依据 | 差别 |
|---|---|---|
| 从零编制首版 | 没有客户评审过的上一版 | 没有批注对账；大纲取客户模板，客户没有模板时取 `references/outline-template.md` 的默认骨架（总体技术方案见第 2 节，同类文档见第 10 节）。 |
| 按评审意见修订 | 客户退回了带批注或修订痕迹的上一版 | 章节编号必须沿用上一版，保证批注锚点不动；每条批注在对账表里有处理方式和落点。 |

两种入口后续步骤相同。拿不准是哪一种时看客户给的 docx 里有没有批注：运行 `scripts/docx_intake.py`。

用户只要其中一段时（只做批注对账、只出大纲和图清单、只把已有 Markdown 套模板生成 Word、接手做到一半的修订），从对应步骤进入，不必从头走。这时只需要那一段用得到的材料，其余材料没有提供的在报告里列出来；对用到的每份 docx 做接收核验和最后的如实报告不能省。

## 执行流程（Workflow）

脚本都在本技能包的 `scripts/` 下，从技能包根目录解析路径；产物写到项目里用户指定的文档目录，不写进技能包。

1. **核验前置材料。** 读 `references/intake-checklist.md`，对照清单确认五类材料到位；对每份 docx 运行 `scripts/docx_intake.py` 记录 SHA-256、批注条数、修订处数、内嵌图数。有交接文档时逐项核对它声称的事实（校验值、条数、引用的提交是否存在），核对不上的先讲清楚再往下做。必需材料缺失且无法替代时停下来问。
2. **确认写作立场和品牌露出。** 写作立场默认“以交付为目的”，品牌默认露出公司和产品名称（各见下面两节）。用户在开工时另有明确要求的按用户的来，并把两项的取法和依据写进内部对账文件“修订方案”一节。
3. **提取意见并定修订方案。** 修订入口：用 `docx_intake.py --ledger --insertions --extract-media` 导出批注骨架、客户写进正文的文字和客户参考图，三样都要对账，不要只看批注。然后按 `assets/internal-ledger-template.md` 起内部对账文件，先写修订方案和设计口径决定表：凡是影响多个章节或多张图的口径（部署模式、节点规模、入口与端口、认证方式、留存期等）先定下来，再动正文。
4. **搭大纲。** 客户有模板或上一版时，章节编号以它为准，新增小节放在不打乱已有编号的位置。读 `references/outline-template.md`，按其中每节“要回答的评审问题、必备的表和图”检查大纲有没有漏项。写的是部署方案、运维手册等同类文档时看它的第 10 节；项目已有总体技术方案的，名称和数字以总体技术方案为出处，不另写一套。
5. **查事实。** 需要的产品事实到项目接入的产品知识库里查，按固定提交读取；范围大时分给只读子代理，要求每条结论带证据路径和原文短引用，查不到就写“未找到”，不许用常识补。按下节“事实分级”给每条内容定级。
6. **写正文。** 读 `references/writing-rules.md`。按章写 Markdown，每节先回答读者的问题，再给表和示例；数字给算式。写完一章就把该章用到的关键数字记进对账文件的数字台账。
7. **制图。** 读 `references/diagram-guide.md`。先写逐图规格（模板见 `assets/figure-spec-template.md`），再用 `archify` 技能逐张制图，图多时分给子代理并行。出图用 `scripts/archify_png.py`，它同时报告图中文字在版心宽度下的实际字号。
8. **图文回查。** 每张图出来后，拿图逐项对正文：顺序、对象、方向、数量、时刻、名称。不一致时以正文口径为准改图；如果图暴露的是正文自己前后矛盾，改正文并同步其他章节。这一步每次都能查出问题，不能省。
9. **生成 Word 并核对。** 读 `references/build-and-verify.md`。先 `scripts/lint_sources.py` 查悬空引用、图号顺序和内部用语，报出的问题先改源；再 `scripts/build_docx.py` 套客户模板生成，最后 `scripts/verify_docx.py` 核对图数、表数、批注与修订清零。
10. **交付说明。** 向用户报告：产物位置、修订方案要点、替用户定的口径、内部核实项里排在最前的几条、核对结果，以及没验证的事项（最常见的是没有在 Word 或 WPS 里实际打开）。

遇到问题先查 `references/pitfalls.md`。

## 写作立场（Writing Stance）

默认立场是**以交付为目的**：给客户一份可以直接评审和照着申请资源的方案，不把问题抛回给客户。

- 没有客户批复或实测的数值，一律给**规划值**，并在正文当处写明假设条件和计算方法，说明什么时候按实测校准。
- 正文不出现“待确认”“待核实”清单，也不用“须核对”“应验证”这类验收口吻；改成设计陈述。
- 己方拿不准的事项不进正文，放进内部对账文件的“发出前内部核实项”，由项目组自己核实。
- 确实只能由客户提供的值（网段、IP、行内系统的规范细节），写明“由某团队分配后填入”或“按某规范执行”，这是分工说明，不算待确认清单。

客户明确要求列出待确认事项，或用户说这一版只是内部讨论稿时，改用用户指定的立场。立场不清楚时问一句，不要自己猜。

## 品牌露出（Brand Naming）

默认**露出**：正文写出公司名称和产品的正式名称、基线版本号，叫法与投标文件和合同一致，首次出现写全称，简称（如“标品”）在术语表里定义。

只有用户在开工时明确说文档里不要出现公司或产品名称，才采用**去品牌**写法：公司写“实施方”，产品写“标准产品”“本平台”，带品牌字样的服务名、包名、图中节点名换成中性的职责名。用户没有提就按默认，不必追问。两种写法的细则和检查办法见 `references/writing-rules.md` 第 8 节；去品牌时交付前用脚本查一遍品牌词。

## 事实分级（Fact Grading）

每条写进正文的技术内容，先定级再决定写法。级别记在内部对账文件里，不写进客户正文。

| 级别 | 判断 | 正文写法 | 对账文件登记 |
|---|---|---|---|
| 有据事实 | 产品知识库、基线配置、合同或客户书面材料有记载 | 直接陈述 | 修订方案的事实来源里写明出处和版本 |
| 推断 | 按名称、候选工程或同类项目经验推出，没有直接证据 | 写成设计陈述，不加“可能”“大概” | 进内部核实项，写明需核实的事实 |
| 规划值 | 没有批复或实测的数字、名称、端口 | 标明规划值，给假设和算式 | 进内部核实项，写明校准条件 |
| 本项目实现 | 知识库没有记载标品具备这项能力，方案里承诺要做 | 写成“本项目实现”或“属技术适配范围” | 进内部核实项并**排在最前**，因为它影响工作量和合同承诺 |

知识库没有记载不等于产品没有这个能力，也不等于有。写成本项目实现并提醒项目组核实评估范围，是两头都不吃亏的写法。

## 数字自洽（Numeric Consistency）

客户会拿计算器核。容量、连接数、留存期、恢复指标、步骤时刻这类数字必须满足三条：

- **有算式**：数字旁边写出“谁乘谁”，读者能自己重算。
- **有唯一出处**：每个数字只在一个小节定义，其他地方引用该小节，不重新写一个近似值。
- **互相对得上**：合计等于分项之和；步骤时刻单调递增且终点等于恢复时间目标；连接池上限之和加预留不超过数据库最大连接数；容量表用的保留期与清理策略表一致；图上的数量与表一致。

`scripts/lint_sources.py --numbers` 列出所有带单位的数字及位置，用来找“同一个量在两处写了不同的值”。算术关系它不查，要人工逐条过。核对清单见 `references/writing-rules.md`。

## 交付前检查（Pre-delivery Checks）

- `lint_sources.py` 无问题；`verify_docx.py` 通过，图数、表数与源一致，批注和修订为 0。
- 对账表里每条批注都有处理方式和落点，没有空行；客户写进正文的意见单独成表并已处理。
- 内部核实项按“对工作量和承诺的影响”排序，前几条在交付说明里单独点出。
- 客户正文里没有内部用语，没有 IP、口令、令牌和真实客户数据；图里同样没有。采用去品牌写法时，正文、图、页眉页脚和文档属性里没有品牌词。
- 如实写明没验证的部分。只用系统预览看过就写“只用系统预览核对过版式”，不写“已检查”。

## 资源索引（Resources）

| 文件 | 什么时候读 |
|---|---|
| `references/intake-checklist.md` | 开工时，核验前置材料 |
| `references/outline-template.md` | 搭大纲、检查各节是否漏了必备的表和图；同类文档的骨架在第 10 节 |
| `references/writing-rules.md` | 写正文前；处理具体批注时查“常见意见类型与改法”；确定品牌露出写法时看第 8 节 |
| `references/diagram-guide.md` | 制图前；图中文字偏小时 |
| `references/build-and-verify.md` | 准备环境、生成和核对 Word 时 |
| `references/pitfalls.md` | 命令挂起、生成结果异常、archify 报错时 |
| `assets/internal-ledger-template.md` | 起内部对账文件时复制 |
| `assets/figure-spec-template.md` | 起图集说明和逐图规格时复制 |
| `assets/build-config.example.json` | 写 `build_docx.py` 配置时复制 |

## 注意事项（Notes）

- **依赖**：`python3`；`build_docx.py` 需要 python-docx，`trim_png.py` 需要 Pillow，装在虚拟环境里；出图需要 Chrome 或 Chromium；制图依赖 `archify` 技能，没有时改用项目已有的制图工具，逐图规格和图文回查照做。
- **客户模板不进技能包**：客户的 docx 每次作为输入传给脚本。不要把任何客户文件、域名、账号名、库名写进本技能。
- **只读边界**：客户原件、己方原稿和知识库只读。生成的 Word 用新文件名，不覆盖客户原件；脚本在输出路径与模板相同时会拒绝执行。
- **提交**：只在用户要求时提交，且只提交本次产物。
- **停止条件**：必需材料缺失且无替代；写作立场或核心口径有两种都说得通的选择且影响承诺；模板样式探测失败且用户未指定；发现材料之间有无法自行裁决的冲突（例如两份材料对同一合同指标写法不同）。停下时说清楚缺什么、已经做完什么。
- 每换一份客户模板，先跑 `build_docx.py --inspect` 看样式探测结果，不要沿用上一个项目的配置。
