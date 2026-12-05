# 循文 P0 开发流程

> 文档状态：V1.8  
> 生效日期：2026-11-29  
> 适用对象：产品负责人、开发者、代码智能体  
> 产品与技术事实源：`OPC实现基准文档.md`

本文只规定“怎样开发、怎样检查、何时算完成”，不重复定义产品行为。任何需求、接口、数据或算法问题，都应回到 `FR / NFR / ADR / AC` 编号查基准。

## 1. 工作原则

采用接近人类工程师的收敛式流程：

1. 先确认问题和验收，再选实现。
2. 先纵切一个可演示流程，再横向扩展能力。
3. 每次只推进一个可独立验收的工作项。
4. 行为变化先改规格和测试，再改实现。
5. 测试通过不等于完成，还要人工走一遍用户路径。
6. 每个里程碑结束时都能演示，而不是最后一次性集成。
7. 规格只定义一次，代码、测试和流程通过编号引用。

禁止“一次性生成整个项目，再集中修补”的推进方式。

## 2. 单一事实源在开发中的落地

### 2.1 引用而不是复述

工作项、提交信息和评审记录只写引用：

```text
实现 FR-03，满足 AC-04 和 AC-06。
```

不要在 Issue 中复制字段表、API JSON、SSE 示例或阈值。

### 2.2 事实修改顺序

当发现新需求或规格缺口：

1. 先判断是否影响 P0 范围。
2. 修改 `OPC实现基准文档.md` 中唯一负责该事实的章节。
3. 涉及 API、数据库、许可、安全或用户可见状态时增加 ADR。
4. 更新 `AC`。
5. 再修改测试和实现。

范围变化使用 `CHG-YYYYMMDD-xx`。不得在代码中留下“先这样”的隐式行为。

### 2.3 文档检查

每个里程碑结束前检查：

- 同一 API 是否只在 API 章节定义。
- 同一字段是否只在数据模型定义。
- 同一阈值是否只在配置常量表定义。
- 同一验收是否只在第 11 节定义。
- Word 展示材料是否被误当成实现契约。

## 3. 角色与决策

| 角色 | 职责 |
|---|---|
| 产品负责人 | 确认用户价值、演示范围和 P0/P1 取舍 |
| 开发者/代码智能体 | 澄清规格、设计实现、写测试、改代码、提供证据 |
| 评审者 | 对照 FR、ADR、AC 检查是否越界或遗漏 |

默认分工：

- 产品取舍由用户确认。
- 在不改变用户行为和对外契约时，工程实现由开发者决定。
- 数据库、API、许可、安全、范围变化必须显式确认。

### 3.1 AAS 技能栈

项目使用 AAS 目录 `agentic-awesome-skills@15.12.0`，compose manifest 为 `xunwen-p0-local-rag`，manifest digest 为 `sha256-bc2cea4f2373dcdfa7a244a91e455fa6f785d86d7899fe00cd9a03bbca87dba2`。

| 能力域 | 选择的技能 | 使用时机 |
|---|---|---|
| 架构与运行 | `fastapi-templates` | M0、M1 的目录结构、依赖注入和错误处理 |
| 语言与框架 | `fastapi-router-py`、`modern-javascript-patterns` | 路由、响应模型、原生前端实现 |
| 领域行为 | `rag-engineer`、`ai-engineering-toolkit` | 切片、检索、提示词、评测与上下文预算 |
| 数据与存储 | 无有效匹配 | catalog gap；严格按本基准使用 `sqlite3`、FTS5 和显式 SQL |
| 外部集成 | `api-security-best-practices` | OpenAI 兼容接口、网页抓取和 SSRF 边界 |
| 测试与质量 | `api-testing-observability-api-mock`、`api-security-testing`、`browser-testing-with-devtools` | 假模型服务器、API 安全、浏览器 E2E |
| 安全与隐私 | `auth-implementation-patterns`、`security-and-hardening`、`frontend-security-coder`、`dependency-management-deps-audit`、`007` | 认证、租户隔离、XSS、许可、漏洞和威胁建模 |
| 用户体验与无障碍 | `fixing-accessibility`、`accesslint-audit` | 键盘、焦点、对比度和 WCAG 审计 |
| 部署与运维 | `pre-ship-gate`、`windows-shell-reliability`、`powershell-windows` | Windows 路径、编码、启动脚本和发布门禁 |
| 维护与协作 | `ai-loop`、`feature-tracking`、`architecture-decision-records`、`code-review-and-quality` | 工作循环、功能状态、ADR 和合并前评审 |

使用规则：

1. 进入对应里程碑时只加载相关技能，不同时加载全部内容。
2. 技能是可修改的方法建议，不是产品事实源；与 `FR / NFR / ADR / AC` 冲突时以基准为准。
3. 不把技能中的模板、技术栈或产品文案直接复制进项目。
4. 数据存储没有合适技能，由项目自有 SQLite/FTS5 方案承担，不引入 Prisma、ORM 或外部数据库。
5. 如果 AAS 版本、技能 ID 或适用范围变化，更新本节和 manifest digest。

## 4. 标准工作循环

每个工作项按以下八步执行。小任务可以缩短每步，但不能跳过验证。

### 4.1 领取

工作项格式：

```text
标题：
FR：
AC：
预期用户结果：
涉及 ADR：
不在范围内：
```

一个工作项只对应一个主要 FR。不得把“上传、检索、生成、分享”放进同一工作项。

### 4.2 复述与澄清

开始修改前，用三到五句话说明：

1. 当前行为。
2. 目标行为。
3. 影响的文件和契约。
4. 将执行的验收。
5. 明确不做什么。

如果规格与现有代码冲突，先停下并修正规格，不在实现中“兼容着做”。

### 4.3 设计

- 单文件局部修复：给出简短设计即可。
- 新接口、新表、跨模块流程：对比 2–3 个方案，写明取舍后选一个。
- 选择完成后记录 ADR 编号；实现不得偏离 ADR。
- 先检查是否能复用成熟、维护活跃且许可允许的开源组件；通用能力不重写，循文核心边界不在第三方项目上拼装。
- 复用方案必须同时说明许可、版本、传递依赖、退出成本和自研保留部分。

### 4.4 先写失败测试

按风险从低到高建立测试：

1. 纯函数：切片、token 归一化、逐 chunk 覆盖率、引用清洗、计算器。
2. 服务：解析 worker、检索、降级、prompt 构造。
3. API：认证、租户隔离、错误格式、SSE 顺序。
4. 端到端：上传、第 7 页召回、引用跳转、分享。

测试必须先出现预期失败，再写实现。无法自动化的视觉或真实文件行为，建立固定手工检查步骤并保留证据。

### 4.5 实现最小闭环

- 只改完成当前 AC 所需代码。
- 不顺手加入 P1 功能。
- 不复制常量；从 `config.py` 读取。
- 业务逻辑放在 `services/`，router 只做鉴权、参数校验和编排。
- 所有数据库写操作使用事务。
- 所有文件 I/O 显式 UTF-8。
- 所有路径使用 `pathlib.Path`。

### 4.6 验证

至少执行：

```powershell
app\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

再按工作项执行对应 AC。网络和模型测试使用本地假服务器，不依赖真实供应商。

验证输出必须记录：

- 命令。
- 通过/失败数量。
- 手动演示路径。
- 未覆盖项及原因。

### 4.7 人工走查

自动化测试后，按用户视角走一遍：

1. 页面是否在 2 秒内给出明确状态。
2. 错误是否有中文提示。
3. 引用是否能点到正确片段。
4. 没有模型时是否仍能核对原文。
5. 刷新或重启后是否留下不可恢复状态。

### 4.8 评审、提交与看板更新

提交前对照第 6 节清单。一个提交只解决一个逻辑问题。

提交格式：

```text
feat(FR-03): implement serialized PDF parse worker
fix(AC-05): preserve page number in citation
docs(ADR-001): record pdfplumber parser decision
test(AC-09): cover SSE citation ordering
```

完成后把工作项移动到“已验证”，并附 AC 结果。只有工作项通过验收才进入下一项。

## 5. 里程碑

里程碑按依赖顺序推进，不按文件类型推进。

项目进入详细任务拆分前，必须先完成 M0 的语料、45 题和 12 题预评测清单冻结。实施 backlog 只能引用已冻结的 `evaluation/corpus.sha256`、`evaluation/cases.sha256` 和 `freeze.md`，不能先排功能任务、后补评测问题。

### M0：环境和规则基线

完成项：

- 初始化 Git。
- 建立公开骨架仓库，把可访问的仓库 URL 写入 `OPC_PROJECT_SOURCE_URL`。
- 创建 `app/.venv`、`requirements.txt` 和 `requirements.lock.txt`。
- 验证 Python 3.13、SQLite FTS5、pdfplumber 及其 pypdfium2 依赖可加载。
- 建立 `LICENSE`、`NOTICE`、`TRADEMARKS.md`、README 骨架、`.gitignore`、`.env.example`。
- 建立 `web/vendor/manifest.json`，以固定版本 vendored Pico CSS。
- 建立 `tests/` 和固定 fixture 清单；fixture 与 `evaluation/corpus/` 分开管理。
- 建立 `backend/resources/zh_stopwords.txt` 和 `token_rules.json`，并为 `GPT-4/gpt4/ＧＰＴ４` 等归一化形式写测试。
- 建立 `backend/migrations/001_init.sql`、`002_token_df.sql` 和 `PRAGMA user_version` 迁移入口。
- 建立 `evaluation/corpus/`：study、job、create 各 3–5 份实际演示文档，生成 `evaluation/corpus.sha256` 并在 `freeze.md` 记录清单。
- 语料 PDF 页密度满足 AC-22：study 至少 10 页，job、create 各至少 8 页，每页至少 400 个非空白字符；DOCX 至少 1200 字，XLSX/CSV 至少 15 个数据行。
- 基于冻结语料建立完整 `evaluation/cases.json`：45 题，每题记录一个或多个 `expected_targets: [{doc, page}]` 和可接受关键词，其中每个场景 5 道无答案题。
- 从冻结集选择 12 题写入 `evaluation/precheck.json`：三个场景各 4 题，合计 4 道无答案题；建议无答案分布为 study 2、job 1、create 1。
- 每个场景至少 3 道强负样本，并记录 `negative_strength`；至少 1 道同文档跨页题；预评测每个场景至少 1 道 XLSX 或 CSV 表格题。
- 人工审核所有题目、`expected_targets`、关键词、answerable 标签和预评测题号，写 `evaluation/freeze.md` 并生成 `evaluation/cases.sha256`；`freeze.md` 同时记录语料清单和 `precheck.json` 摘要。
- 校验每个 `expected_targets.doc` 都存在于对应场景冻结语料中，且同一场景内文件名不重复。
- 使用 `pip-licenses` 生成第一版许可数据，使用 `pip-audit` 生成漏洞结果。
- 记录 AAS 技能栈和本流程中的依赖准入规则。

出口门禁：

- AC-18 的依赖部分通过。
- 公开仓库 URL 可访问。
- 语料、45 题评测集和 12 题预评测清单已冻结，摘要、审核日期和审核人已记录。

### M1：纵切基础骨架

实现：

- 应用能启动空首页和健康检查。
- FR-01、FR-02、FR-03 的 PDF 子集。
- 数据库迁移、JWT、工作区、上传、job、解析 worker、文档列表。
- 最小后端检索闭环：chunker、chunks 表、FTS5 索引、`token_df`、`search()` 和逐 chunk IDF coverage；不实现 citation 事件契约、SSE 或右侧原文面板。
- 建立 `tools/run_eval.py`，支持 `--ids` 和 `--scenario` 子集运行；M1 用冻结的 12 个 ID 执行预评测。
- 按 `evaluation/precheck.json` 的 12 题运行预评测，其中 4 题为无答案题；使用 2–3 份实际演示材料。
- 输出 `evaluation/precheck.md`，记录每题命中的 `(doc, page)`、`best_cov_idf`、`best_hits`、first citation 是否命中 `expected_targets`、有答案题最低覆盖率、无答案题最高覆盖率及两者的差值。
- 冻结记录分别登记页面代理和 400/600/80 不跨页近似 chunk 结果，并注明二者都不是 M2 真实 chunk 验收；同时登记单文档工作区风险。

出口门禁：

- AC-01、AC-02、AC-03、AC-06、AC-20。
- AC-04 至少覆盖 PDF。
- 预评测分级判定通过，详见 G3。
- 若判定失败，停止扩展功能，先调整标题/切片粒度、停用词或数字归一化并重跑预评测；不得改 AC-22 门限绕过。

### M2：无模型证据闭环

实现：

- FR-03 全部格式。
- FR-06、citation 事件契约和右侧原文面板。
- 在 M1 检索闭环上完成 45 题全量评测与阈值回填。
- AC-22 的关键词门禁读取 citation 对应 chunk 的完整 `text`；`quote_has_keyword` 只写入报告。

出口门禁：

- AC-04、AC-05、AC-19、AC-22。
- 演示时能回答第 7 页问题，全程不接模型。
- CHG-12 后续实测 AC-22 交付引用正确率为 28/30，M2 仅功能完成、发布门禁未通过；经产品负责人批准带已知偏差进入 M3，不豁免 G3/发布验收。

### M3：流式问答

实现：

- FR-05、FR-13 的对话部分。
- SSE、三态、无模型降级、引用编号清洗。

出口门禁：

- AC-07、AC-08、AC-09。
- 三种状态可各用固定问题稳定复现。

### M4：场景能力

实现：

- FR-07、FR-08、FR-09、FR-10。
- 模板、风格记忆、摘要、四个技能。

出口门禁：

- AC-10、AC-11、AC-12、AC-13。

### M5：对外能力

实现：

- FR-11、FR-12。
- 分享、嵌入、API Token、OpenAI 兼容端点。
- 公开分享、API Token 和来源 IP 的进程内限流。

出口门禁：

- AC-14、AC-15。
- 匿名分享和外部端点都不扩大工作区边界。
- 公开页传入 `web=true` 时不触发联网，超限返回 429。

### M6：产品收口与答辩

实现：

- FR-13 剩余文案。
- FR-14 开源许可页。
- 能力开关、用量、日志、水印分支。
- 从锁定环境生成 `licenses.json` 与第三方声明。
- 完成 `README.md`、`THIRD_PARTY_NOTICES.md`、品牌说明、演示数据和最终演练。

出口门禁：

- AC-16、AC-17、AC-18、AC-21、AC-22。
- 第 13 节完成定义全部成立。

## 6. 质量门禁

### G0 依赖与许可门

- 依赖均在白名单。
- 无 AGPL/GPL 运行时依赖。
- pypdfium2 和 PDFium 许可文本已进入第三方声明。
- pdfplumber、Pillow、pdfminer.six 等实际传递依赖均有许可记录。
- `licenses.json` 与 `requirements.lock.txt` 版本一致。
- vendored 前端资产与 `web/vendor/manifest.json` 版本和摘要一致。
- 公开仓库 URL 在 M0 已配置，不在 M6 临时补。

### G1 数据与租户门

- 所有查询带 tenant/workspace 边界。
- 删除有事务和无孤儿验证。
- 日志不泄露身份凭据或正文。

### G2 摄入门

- 上传状态必然终止。
- 解析子进程串行且有超时。
- 页码、章节和字符区间可回查。

### G3 证据门

- 记 `answer_min` 为有答案题最低覆盖率，`no_answer_max` 为无答案题最高覆盖率。
- 严格分离：`no_answer_max < answer_min`，通过。
- 条件通过：存在重叠，但 `no_answer_max - answer_min <= 0.10`，且区间内除两个边界样本外最多还有 1 个额外样本；记录 `RISK-12`，进入 M2 用 45 题复核。
- 不通过：重叠带宽大于 0.10，或区间内除两个边界样本外还有至少 2 个额外样本；回到切片、停用词或归一化调整。
- `0.10` 是预评测初始带宽，不得在看到预评测结果后为本轮强行调大。
- 第 7 页测试固定通过。
- 无答案进入 none。
- citation 必须指向存在的同工作区 chunk。
- AC-22 的命中率、none 准确率和引用正确率达到发布门限。
- G3 和发布门只接受无过滤的全量 45 题报告；`--ids` 或 `--scenario` 结果只用于开发回归。

### G4 问答门

- SSE 顺序固定。
- 无模型降级不改变证据状态。
- 越界引用被剥离。

### G5 能力门

- 模板、风格、摘要和技能都有明确触发条件。
- 网络访问有 SSRF 防护。
- 对外接口有独立凭据。
- 匿名分享和 API Token 均受限流约束。

### G6 发布门

- 全部 AC 通过。
- 干净 Windows 环境可安装和启动。
- 完成端到端演示、漏洞检查和第三方许可检查。
- `/licenses` 可从首页进入并通过 AC-21。

## 7. 定义就绪与定义完成

### 7.1 Definition of Ready

工作项开始前必须满足：

- 有唯一 FR。
- 有至少一个 AC。
- 用户可观察结果明确。
- 相关 ADR 已存在。
- 输入 fixture 可获得。
- 依赖和许可已确认。
- 明确不做的相邻功能。

### 7.2 Definition of Done

工作项完成前必须满足：

- 对应 AC 自动或手工通过。
- 新增行为有测试。
- 错误路径有中文提示。
- 数据迁移可在空库和已有库执行。
- `PRAGMA user_version` 与迁移文件一致。
- 不产生孤儿数据。
- 日志无敏感内容。
- 文档只在唯一位置更新。
- 已完成人工用户路径走查。
- 提交信息引用 FR/AC。

## 8. 评审清单

### 8.1 规格一致性

- 是否只实现当前 FR。
- 是否绕过 ADR。
- 是否新增未登记依赖。
- 是否复制了另一章节的定义。
- 是否修改 P1 功能。

### 8.2 安全

- 是否验证租户和工作区。
- 是否可能路径穿越。
- 是否可能 SSRF。
- 是否把密钥写入日志或响应。
- API Token 是否绑定工作区。

### 8.3 数据

- 是否使用事务。
- 是否处理级联和文件清理。
- 是否保留 UTC 和 UTF-8。
- 是否满足 chunk 和 citation 不变量。

### 8.4 前端

- 中文是否来自 i18n。
- 是否先显示 state 和引用。
- 是否使用安全文本写入。
- 是否支持键盘和可见焦点。

### 8.5 可维护性

- router 是否只做编排。
- 常量是否集中在 config。
- 服务边界是否单一。
- 失败是否能定位到 job 或错误码。

## 9. 测试策略

### 9.1 固定 fixture

M1 开始前建立最小 fixture：

| fixture | 用途 |
|---|---|
| `page7.pdf` | 内容仅在第 7 页命中 |
| `scanned.pdf` | 无文本层 |
| `table.pdf` | 稳定表格和失败降级各一页 |
| `policy.docx` | 标题层级 |
| `jobs.xlsx` | 表格和岗位资料 |
| `notes.csv` | CSV 表格 |
| `deck.pptx` | 多页文本 |
| `plain.txt` | 纯文本 |
| `notes.md` | Markdown 标题 |

fixture 使用虚构内容，可公开提交。

`evaluation/corpus/`、`evaluation/cases.json` 和 `evaluation/precheck.json` 是同一套冻结输入。45 道题按 study、job、create 各 15 道，每个场景 5 道无答案题。每题的一个或多个 `(doc, page)` 必须来自对应场景冻结语料；关键词和 state 必须人工审核后冻结。修改语料、题目、目标或关键词都要记录原因并重跑 AC-22。

M1 的 12 题预评测必须从这份冻结集抽取，不另写临时题。预评测用于判断 IDF 覆盖率分布是否可分，并报告 first citation 页码命中情况。M2 再跑完整 45 题并按 AC-22 回填 `RAG_COVERAGE_IDF_MIN` 和 `RAG_MIN_HITS`。

评测脚本行为：

```powershell
app\.venv\Scripts\python.exe tools\run_eval.py
app\.venv\Scripts\python.exe tools\run_eval.py --scenario study
app\.venv\Scripts\python.exe tools\run_eval.py --ids q001,q004,q009
```

无参运行 45 题全量；`--scenario` 运行受影响场景 15 题；`--ids` 运行指定题目。修改切片、停用词或关键词后先跑受影响场景，通过后再在 G3 和发布前运行全量。子集报告必须带 `subset=true`，不能替换全量 `evaluation/report.md`。

精确 12 题预检使用 M1 三项门禁；无参全量使用 M2 五项门禁，其中首位引用只计实际交付且分母为全部 30 道可答题。其他子集只作观测。退出码 `0` 表示通过或观测、`1` 表示门禁失败、`2` 表示输入错误。当前全量报告预期 exit `1`，不是脚本异常。

### 9.2 测试层级

- 单元测试：纯函数、边界、拒绝路径。
- 集成测试：临时 SQLite、真实 router、临时文件目录。
- 契约测试：API 字段、错误结构、SSE 事件。
- 端到端测试：固定演示脚本，必要时人工检查视觉。

### 9.3 不允许的测试

- 依赖真实用户私密文件。
- 依赖公网搜索结果随机变化。
- 用 sleep 猜测任务完成。
- 只看 HTTP 200，不检查响应内容。
- 通过放宽阈值掩盖坏召回。
- 只改 `RAG_COVERAGE_IDF_MIN`、`SECTION_TITLE_IDF_WEIGHT`、`token_df` 维护或 `RAG_MIN_HITS` 而不重跑 AC-22。
- 把相对 BM25 `norm` 当作 `kb/none` 门禁，或跨 chunk 合并查询命中词。
- 由测试脚本自动降低命中率门限或移除 `low_discrimination` 题目；此类变化必须走显式 `CHG`。

## 10. 变更管理

### 10.1 普通修复

不改变行为的 bugfix 直接测试、修复、评审。

### 10.2 行为变更

改变用户可见结果、API、数据库、状态枚举、许可或安全边界时：

1. 创建 `CHG` 记录。
2. 更新唯一事实源。
3. 增加或修改 ADR。
4. 先让新 AC 失败。
5. 再实现。

### 10.3 范围扩张

任何 P1 功能只有在用户明确同意、删除等量 P0 工作或延长交付周期的前提下才能进入。演示压力不构成静默扩范围的借口。

## 11. 调试流程

出现失败时按以下顺序处理：

1. 复现最小失败。
2. 保留实际输入、错误码、日志和相关 ID。
3. 判断失败在规格、测试、解析、数据、网络还是界面层。
4. 写回归测试。
5. 做最小修复。
6. 重跑当前 AC 和相邻 AC。
7. 如果根因属于规格矛盾，先更新基准，再继续。

禁止通过吞异常、无限重试、放宽测试或删除断言解决失败。

## 12. 提交与版本

### 12.1 分支

建议命名：

```text
feat/fr-03-pdf-ingest
feat/fr-04-bm25-retrieval
fix/ac-05-page-number
chore/license-audit
```

### 12.2 提交

- 一个提交只表达一个逻辑变化。
- 测试和实现尽量在同一提交。
- 规格变化与实现变化可以分两个提交，但必须在同一工作项内。
- 提交前运行完整单元与集成测试。

### 12.3 版本

- P0 开发期使用 `0.x.y`。
- 全部 AC 通过并完成演示后标记 `1.0.0`。
- 数据库变更增加下一号迁移文件并更新 `PRAGMA user_version`；不允许只修改建表 SQL 而忽略已有库。

## 13. 演示与发布

### 13.1 演示脚本

演示只使用固定虚构材料，按以下顺序：

1. 注册并创建工作区。
2. 上传三份文档，展示状态变化。
3. 询问第 7 页问题，展示 state、引用和原文跳转。
4. 询问知识库外问题，展示 none。
5. 关闭生成通道，再次展示引用和无模型降级。
6. 展示模板和风格记忆。
7. 创建分享链接并在 iframe 中点开。
8. 展示 OpenAI 兼容端点的 Token 绑定边界。
9. 打开开源许可页，展示项目许可和第三方组件来源。

### 13.2 发布前

- 从空数据目录启动。
- 安装 `requirements.txt`。
- 运行全部测试。
- 执行 AC-18 许可检查。
- 执行 AC-21 许可页检查。
- 检查日志和 Git 未跟踪数据。
- 确认 `.venv`、`data/`、真实密钥和私密文档未进入提交。

### 13.3 发布后

- 记录 commit、环境版本和演示结果。
- 保留可复现的测试 fixture。
- 将已知限制写入 README，不新增口头规则。

## 14. 与代码智能体协作

每轮任务开始时，智能体必须：

1. 读取相关 FR、ADR、AC，而不是让用户重新描述。
2. 只加载第 3.1 节中当前里程碑需要的 AAS 技能。
3. 指出本次工作项和明确不做的范围。
4. 检查现有代码和测试。
5. 先报告将运行的验证命令。
6. 在规格矛盾时暂停，不自行扩张行为。

每轮结束时，智能体必须报告：

- 完成的工作项编号。
- 修改的文件。
- 实际运行的测试和结果。
- 手工检查结果。
- 未覆盖风险。
- 下一步唯一建议。

智能体不得把开发流程文档当作产品需求来源，也不得因为 Word 展示材料写得更漂亮而覆盖基准。

## 15. 关键路径与时间不足时的取舍

关键路径固定为：

```text
租户隔离
→ 文档摄入
→ 页码与切片
→ BM25 召回
→ 引用可回查
→ SSE 三态
→ 无模型降级
```

时间不足时，优先保证上述链路和 AC-01 至 AC-09。任何删减都必须更新 P0 范围和验收，不得留下“代码有入口但产品不可用”的半成品。

开发顺序可以调整，但不得跳过 G1、G3、G4 和 G6。
