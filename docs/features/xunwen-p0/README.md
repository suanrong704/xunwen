# 循文 P0 Feature Track

## Current Status

M0 工程基线、M1 核心闭环与 M2 无模型证据闭环已完成，M3 尚未开始。当前已具备
注册登录、租户隔离、工作区、上传、七种格式解析、页内切片、事务化 FTS5/IDF 索引、
citation 事件、chunk 原文详情和三栏证据界面。完整 P0 仍在开发中。

## Source of Truth

- 产品与技术基准：`../../spec/OPC实现基准文档.md`
- 开发流程：`../../spec/OPC开发流程.md`
- M0 实施计划：`../../superpowers/plans/2026-11-29-m0-foundation.md`
- 评测命题手册：`../../evaluation/45题命题模板与核对清单.md`
- 架构决策索引：`../../adr/README.md`
- M0 代理审计：`../../reports/m0-proxy-audit.md`
- M1 门禁：`../../reports/m1-gate.md`
- M2 门禁：`../../reports/m2-gate.md`

## Current Behavior

- 注册、登录和个人空间租户隔离可用。
- 工作区可创建、列出和删除；删除先提交 DB，再清理文件。
- PDF、DOCX、XLSX、CSV、PPTX、TXT、MD 可上传并串行解析。
- 扫描件失败为 `ocr_required`；零 chunk 失败为 `empty_text`。
- chunks 不跨页、不跨节，短结构块记录 `short_chunk`。
- chunks、FTS5 和 workspace 级 `token_df` 同事务维护。
- BM25 + IDF 加权覆盖率检索和 `kb/none` 判定可用。
- M1 冻结 12 题预检通过；45 题报告仅作观测。
- `/evidence` 返回规范 citation，`/api/chunks/{id}` 返回租户隔离的完整原文。
- 三栏页面可完成注册、建库、上传、证据查询和 citation 点击回看。
- M2 45 题达到 hit 96.7%、none 100%、首位页 96.7%、state 97.8%。

## Decisions

- 完整 P0 是最终交付范围。
- 按 M0–M6 分阶段实施，每个里程碑独立验收。
- M0 未完成前不进入 M1 业务实现。
- 数据存储采用 SQLite/FTS5 显式 SQL，不使用 ORM。
- 查找文本先做 NFKC 和大小写折叠，只合并拉丁字母与数字之间的连接符。
- chunk 不得跨页；短结构块优先保持页码正确并记录 `short_chunk`。
- 中文年月日与 ISO 日期使用同一规范化形式。
- 知识库 `kb/none` 门禁使用工作区级 IDF 加权覆盖率和可配置的节标题权重。
- P0 节标题权重因尚无真实 section 且净收益为零，暂设为 `1.0`；候选排序使用确定性五级 tie-break。

## Known Risks

- AAS 数据存储域没有适用于 SQLite/FTS5 的技能，数据层需要按基准自行实现。
- M0 语料和 45 题已冻结；后续变更必须使用 `CHG` 并重跑 AC-22。
- 当前 Windows Git 到 GitHub 的 HTTPS 连通性曾出现一次超时，推送前需要再次验证。
- 第一轮语料页密度不足，候选题集已作废重做，生成摘要与冻结记录。
- 第二轮审核发现原始覆盖率不可分、首位引用页码不足；候选题集与指标再次返工，仍不得冻结。
- 第三轮审核发现代理 section 与并列顺序问题；P0 禁用标题加分并增加确定性排序。
- M1 真实 chunk 中 `study-08`、`create-03` 因 docx 短节覆盖率低于 0.40 未命中。
- M1 45 题首位 citation 目标准确率为 0.933，低于 M2/G3 的 0.95 要求。
- 单文档工作区召回不承诺与冻结三文档工作区一致。
- `study-06` 首条 citation 是 PDF 泛化评分段，具体权重和时间在第二位 XLSX。
- `study-08` 仍是跨文档单 chunk 覆盖率导致的 `none`。

## Changelog

- 2026-11-29: 建立特性跟踪，接管公开仓库并导入 P0 规格。
- 2026-11-30: 接受第一轮评测审核，重做语料并变更切片与日期规则。
- 2026-11-30: 接受第二轮评测审核，切换 IDF 覆盖率并修正 9 道题面锚点。
- 2026-11-30: 接受第三轮评测审核，修正三题、禁用代理标题权重并固定排序。
- 2026-11-30: 产品负责人确认冻结；生成评测摘要并完成 M0 依赖、资产和许可门禁。
- 2026-12-01: 完成 M1 认证、工作区、上传、串行解析、chunker、索引、检索和预检门禁。
- 2026-12-01: CHG-07 允许小表格与同页同节文本聚合成一个 citation chunk。
- 2026-12-01: 完成 M2 evidence API、citation 契约、chunk 详情和三栏证据界面。
- 2026-12-01: CHG-10 DOCX 短节合并通过完整 45 题门禁；M2/G3 通过。
