# last30days 来源记录（Source Record）

## 来源与范围（Source and Scope）

- [上游仓库](https://github.com/mvanhorn/last30days-skill) 的[固定提交](https://github.com/mvanhorn/last30days-skill/tree/d2c8949ad189929c0423d3d67018ae1326fc6a31/skills/last30days) 为 `d2c8949ad189929c0423d3d67018ae1326fc6a31`。原收录日期为 2026-11-16，2026-12-07 整理目录并重新核验。
- [源包](../last30days/SKILL.md) 按上游 `skills/last30days/` 完整保存 187 个文件。名称取自上游入口，保留原文和文件模式。
- 另收录仓库级说明与许可共 6 份，见 [LICENSE](source/LICENSE)、[README.md](source/README.md)、[README.zh-CN.md](source/README.zh-CN.md)、[CONFIGURATION.md](source/CONFIGURATION.md)、[CONCEPTS.md](source/CONCEPTS.md)、[SECURITY.md](source/SECURITY.md)。仅选取使用、配置或许可相关资料，未镜像其余仓库内容。原文相对链接保留上游目录语义，未收录的目标请回到固定提交查看。
- 仓库级 MIT 许可在 [source/LICENSE](source/LICENSE)。包内的 [Bird 客户端许可](../last30days/scripts/lib/vendor/bird-search/LICENSE) 也按原路径保留。5 个媒体文件以 Git 树为准，下载归档中未包含它们。本仓库根许可不替代上游许可。

## 核验记录（Verification）

按 [Git 文件树](https://api.github.com/repos/mvanhorn/last30days-skill/git/trees/d2c8949ad189929c0423d3d67018ae1326fc6a31?recursive=1) 比较路径、Git blob 哈希和源包文件模式。[清单](UPSTREAM-MANIFEST.json) 的 `files` 相对内层源包，`upstream_documents` 相对本文件所在目录，逐项记录上游路径和 SHA-256。

本轮阅读入口的触发、资源路由与安全边界、许可及相关配置，检查文件清单和本地引用。未通读所有说明或脚本，未验证接口、价格、宿主调用或真实抓取。使用项目 skills-lint 4.2.0 按 base 和 Codex 规则只读检查，逐条记录保存在本机 `skills/last30days/output/review-2026-12-07/validation.md`，不随仓库分发。

## 使用边界（Usage Boundaries）

这是第三方快照，不属于本项目维护的 canonical source。上游指令仅供参考，检查结果不回写快照。本项目的 [x-arc-research](../../x-arc-research/x-arc-research/references/dependency-contract.md) 使用该固定版本。变更快照或清单时需同步核验依赖契约。
