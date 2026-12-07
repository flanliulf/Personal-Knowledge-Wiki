# x-research 来源记录（Source Record）

## 收录范围（Scope）

[上游仓库](https://github.com/rohunvora/x-research-skill) 的[固定提交](https://github.com/rohunvora/x-research-skill/tree/623cca7f41f2fb859bdd01dd7328b7b15da110ed) 为 `623cca7f41f2fb859bdd01dd7328b7b15da110ed`。原收录日期为 2026-11-16，2026-12-07 按[入口](../x-research/SKILL.md)的 `name` 整理目录并重新核验。上游仓库根目录就是 Skill 包，完整收录 12 个文件，包括 [README](../x-research/README.md)、变更记录、TypeScript 代码与示例数据。

## 许可与归属（License and Attribution）

[包内 README](../x-research/README.md#license) 的 [License 声明](https://github.com/rohunvora/x-research-skill/blob/623cca7f41f2fb859bdd01dd7328b7b15da110ed/README.md#L220-L222) 指定 MIT。上游没有单独的许可文件，也未给出版权年份和权利人署名。保留 SPDX 标准文本中的版权占位符，未将仓库账号推定为权利人。

本项目从[标准文本来源](https://raw.githubusercontent.com/spdx/license-list-data/main/text/MIT.txt) 补充 [MIT 全文](licenses/MIT.txt)，与上游快照分开保存。分发时请随包保留上游声明、归属与许可全文。本仓库根目录的许可不替代该许可。

## 核验与边界（Verification and Limits）

按固定提交的 [Git 文件树](https://api.github.com/repos/rohunvora/x-research-skill/git/trees/623cca7f41f2fb859bdd01dd7328b7b15da110ed?recursive=1) 核对路径、文件模式和 Git blob 哈希。[核验清单](UPSTREAM-MANIFEST.json) 的 `files` 相对内层源包，`upstream_documents` 与 `supplemental_licenses` 相对本文件目录，均记录 SHA-256。

本轮检查入口、许可声明、资源引用和目录结构，未逐行审计所有代码。使用项目 skills-lint 4.2.0 按 base 和 Codex 规则只读检查，记录保存在本机 `skills/x-research/output/review-2026-12-07/validation.md`。未验证真实宿主触发或在线抓取。

这是第三方原文快照，不属于本项目维护的 canonical source。检查发现的问题仅记录，不回写上游文件。入口假定 CLI 位于 `~/clawd/skills/x-research`，并使用特定环境文件和输出目录。本项目的相对安装链接不创建这些路径。使用前需另核实 Bun、路径和 X API 访问权限。
