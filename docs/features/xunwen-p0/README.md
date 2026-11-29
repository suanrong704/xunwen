# 循文 P0 Feature Track

## Current Status

M0 工程与评测基线处于 `active`。当前没有可运行的 API、检索或前端业务功能。

## Source of Truth

- 产品与技术基准：`../../spec/OPC实现基准文档.md`
- 开发流程：`../../spec/OPC开发流程.md`
- M0 实施计划：`../../superpowers/plans/2026-11-29-m0-foundation.md`
- 评测命题手册：`../../evaluation/45题命题模板与核对清单.md`
- 架构决策索引：`../../adr/README.md`

## Current Behavior

- 仓库公开可访问。
- 规格、开发流程、实施计划和展示材料已纳入仓库。
- M0 的依赖、数据库、分词、评测、许可和门禁产物尚未完成。

## Decisions

- 完整 P0 是最终交付范围。
- 按 M0–M6 分阶段实施，每个里程碑独立验收。
- M0 未完成前不进入 M1 业务实现。
- 数据存储采用 SQLite/FTS5 显式 SQL，不使用 ORM。
- 查找文本先做 NFKC 和大小写折叠，只合并拉丁字母与数字之间的连接符。
- chunk 不得跨页；短结构块优先保持页码正确并记录 `short_chunk`。
- 中文年月日与 ISO 日期使用同一规范化形式。

## Known Risks

- AAS 数据存储域没有适用于 SQLite/FTS5 的技能，数据层需要按基准自行实现。
- M0 语料和 45 题必须经过产品负责人审核后才能冻结。
- 当前 Windows Git 到 GitHub 的 HTTPS 连通性曾出现一次超时，推送前需要再次验证。
- 第一轮语料页密度不足，候选题集已作废重做，生成摘要与冻结记录。

## Changelog

- 2026-11-29: 建立特性跟踪，接管公开仓库并导入 P0 规格。
- 2026-11-30: 接受第一轮评测审核，重做语料并变更切片与日期规则。
