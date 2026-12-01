# Architecture Decision Records

项目 ADR 的规范来源是 `../spec/OPC实现基准文档.md` 第 4.1 节。新增 ADR
必须同步更新该表、相关需求和验收。

| ADR | Title | Status | Date |
|---|---|---|---|
| 001 | PDF 使用 pdfplumber 并隔离解析子进程 | Accepted | 2026-11-29 |
| 002 | SQLite WAL + FTS5 + jieba，仅使用 BM25 | Accepted | 2026-11-29 |
| 003 | 原生 HTML/CSS/JS，无前端构建链 | Accepted | 2026-11-29 |
| 004 | 单 uvicorn 进程与串行解析任务 | Accepted | 2026-11-29 |
| 005 | 生成层使用 OpenAI 兼容 HTTP 接口 | Accepted | 2026-11-29 |
| 006 | 本地优先，外发能力显式开启 | Accepted | 2026-11-29 |
| 007 | Apache-2.0，禁止强 copyleft 运行时依赖 | Accepted | 2026-11-29 |
| 008 | 通用能力复用，差异化核心自持 | Accepted | 2026-11-29 |
| 009 | 循文拥有核心领域边界和品牌身份 | Accepted | 2026-11-29 |
| 010 | 许可清单由锁定环境生成 | Accepted | 2026-11-29 |
| 011 | 逐 chunk 绝对覆盖率和最低命中数决定知识库状态 | Accepted | 2026-11-29 |
| 012 | 摘要使用并发上限为 1 的独立线程池 | Accepted | 2026-11-29 |
| 013 | 数据库迁移使用 PRAGMA user_version | Accepted | 2026-11-29 |
| 014 | 匿名分享和 API Token 使用进程内限流 | Accepted | 2026-11-29 |
| 015 | 查找文本使用确定性 Unicode NFKC 与连字符归一化 | Accepted | 2026-11-29 |
| 016 | chunk 以页码为硬边界，短块不跨节或跨页合并 | Accepted | 2026-11-30 |
| 017 | 中文年月日归一化为 ISO 日期 | Accepted | 2026-11-30 |
| 018 | 工作区级 IDF 加权覆盖率与节标题权重 | Accepted | 2026-11-30 |
| 019 | 确定性候选排序；P0 暂不启用节标题权重 | Accepted | 2026-11-30 |
| 020 | M1 应用工厂、单 worker 与固定健康/worker 契约 | Accepted | 2026-12-01 |
| 021 | JWT 仅覆盖 `/api/*`，tenant claim 只作一致性断言 | Accepted | 2026-12-01 |
| 022 | `/evidence` 为长期非流式证据接口；复用一个 EvidenceService、citation DTO 与 chunk 详情 | Accepted | 2026-12-01 |
| 023 | DOCX 同页相邻短节受限合并，需通过完整 45 题门禁 | Accepted | 2026-12-01 |

## Creating a New ADR

1. 确认决策涉及 API、数据库、许可、安全、用户可见行为或核心算法。
2. 在基准文档唯一事实位置增加 ADR 编号和明确规则。
3. 更新本索引和相关 `FR / AC`。
4. 先让对应测试失败，再实现。
