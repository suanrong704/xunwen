# 循文 P0 开发规格与验收基准

> 文档状态：V3.9
> 生效日期：2026-12-05
> 适用范围：结课版 P0 的产品行为、技术契约、验收标准和发布边界  
> 自研代码许可：Apache-2.0

本文档是循文 P0 的唯一开发基准。实现行为、数据库字段、API 路径、状态枚举、算法参数和验收口径，以本文为准。

## 0. 文档权威与单一事实源

### 0.1 文档关系

| 文档 | 作用 | 是否约束实现 |
|---|---|---|
| `OPC实现基准文档.md` | 产品、技术、数据和验收的唯一规格 | 是 |
| `OPC开发流程.md` | 开发阶段、质量门禁和协作方式 | 约束过程，不另行定义产品行为 |
| `循文产品创意说明.docx` | 产品定位、用户和体验叙事 | 否；本文已吸收有效内容 |
| `循文创意说明.docx` | “回程式回答”创意与展示表达 | 否；本文已吸收有效内容 |
| `README.md` | 安装、启动和使用说明 | 后续产出；不得反向定义产品行为 |

两份 Word 文档继续保持独立，可用于结课展示。它们与本文冲突时，以本文为准。

### 0.2 单一事实源规则

同一事实只允许在下列位置定义一次：

| 事实类型 | 唯一定义位置 |
|---|---|
| 产品定位、用户和范围 | 第 1、2 节 |
| 用户流程和界面行为 | 第 3、9 节 |
| 架构决策和运行约束 | 第 4 节、ADR 表 |
| 数据字段、类型和不变量 | 第 5 节 |
| HTTP 路径、输入和输出 | 第 6 节 |
| 算法、提示规则和参数键 | 第 7、8 节 |
| 安全、许可和发布要求 | 第 10 节 |
| 可执行验收 | 第 11 节 |
| 开发顺序和门禁 | `OPC开发流程.md` |

其他章节只能通过编号引用，不复制定义。例如界面章节引用 `FR-05`，不再重写 SSE 事件格式；开发流程只引用 `AC-08`，不再重复测试步骤。

### 0.3 编号规则

- `FR-xx`：P0 功能要求。
- `NFR-xx`：非功能要求。
- `ADR-xxx`：不可静默更改的架构决策。
- `AC-xx`：可执行验收。
- `RISK-xx`：已知风险。
- `CHG-YYYYMMDD-xx`：正式范围或契约变更。

### 0.4 缺省行为

本文未定义的功能不做。发现规格空白时：

1. 停止实现该分支。
2. 在本文增加或修改明确规则。
3. 涉及 API、数据库、许可、安全或用户可感知行为时增加 ADR。
4. 再写失败测试并实现。

不得用代码注释中的临场决定替代规格。

---

## 1. 产品定义

### 1.1 一句话定位

**循文是一款面向非技术用户的 Windows 本地 Web 知识库问答软件：把文件放进工作区后，用户可以直接提问，并沿着引用回到答案所依据的页码、章节和原文。**

### 1.2 核心承诺

“答案有据，未找到就说未找到。”

每次有效回答必须完成两件事：

1. 回答用户的问题。
2. 让用户能够定位答案所依据的材料。

生成模型只负责组织语言，不负责创造事实。未配置模型时，检索、引用和原文核对仍然可用。

产品把这种体验称为“回程式回答”：问题不是终点，答案也不是终点，用户可以从结论沿引用走回原文，并保留最后的判断权。

### 1.3 目标用户与任务

| 用户 | 典型任务 | 当前困难 | 循文要交付的结果 |
|---|---|---|---|
| 学生与研究者 | 从课件、论文和笔记中找论点 | 材料多、翻页慢、上下文易漏 | 提问后返回页码与原文 |
| 求职者 | 对照岗位描述修改简历 | 建议泛泛而谈，难以说明依据 | 同时定位岗位原文与简历原文 |
| 内容创作者 | 从品牌资料和旧稿提取素材 | 资料分散、重复整理 | 在工作区内持续检索和追问 |

### 1.4 产品原则

1. **证据优先。** 状态和引用先于生成正文出现。
2. **模型可替换。** 生成层使用 OpenAI 兼容接口，不绑定供应商。
3. **无模型可验证。** 没有生成通道时仍能返回检索片段和出处。
4. **不知道就明说。** 证据不足时进入 `none`，不伪造引用。
5. **本地优先。** 文件、解析结果和数据库默认留在本机。
6. **核验一步完成。** 答案、页码、章节和原文在同一页面内联动。
7. **成熟组件复用。** 通用解析、HTTP、认证原语、测试和浏览器工具优先采用维护活跃、可商业使用的开源项目。
8. **核心能力自持。** 租户边界、证据状态、引用契约、检索编排、模板、风格记忆和界面信息架构由循文自行定义和维护。

### 1.5 产品形态

- 产品名称：循文。
- 产品类别：检索增强型知识库问答软件。
- 交付形态：Windows 10/11 本地 Web 应用。
- 访问地址：`http://localhost:8000`。
- 用户入口：浏览器。
- 首发范围：个人使用；一个账号对应一个租户。

### 1.6 与替代方案的边界

| 替代方案 | 长处 | 不解决的问题 | 循文的取舍 |
|---|---|---|---|
| 文件搜索 | 快速找关键词 | 不能直接回答，仍需逐页阅读 | 先定位原文，再组织回答 |
| 通用聊天机器人 | 表达自然 | 页码和证据不稳定，隐私边界模糊 | 本地检索先行，模型仅组织文本 |
| 企业知识库 | 权限、连接器和治理完整 | 部署重，个人使用成本高 | 单机、单进程、把溯源链路做透 |

---

## 2. 范围与发布边界

### 2.1 P0 功能要求

| 编号 | 能力 | 可观察结果 | 验收 |
|---|---|---|---|
| FR-01 | 注册、登录、租户隔离 | 一个账号一个租户，跨租户数据不可见 | AC-01、AC-02 |
| FR-02 | 工作区 | 可建、列、删；删除后无孤儿数据 | AC-03、AC-19 |
| FR-03 | 文档上传与解析 | 支持 PDF、DOCX、XLSX、CSV、PPTX、TXT、MD；保留页码、标题层级和表格 | AC-04、AC-06、AC-20 |
| FR-04 | 切片与检索 | 按标题、句子和表格切片；BM25 返回可追溯片段 | AC-04、AC-05 |
| FR-05 | 流式问答 | 先发状态与引用，再通过 SSE 发正文 | AC-07、AC-08、AC-09 |
| FR-06 | 引用溯源 | 引用芯片跳转到页码、章节和原文片段 | AC-05 |
| FR-07 | 三套模板 | 学习科研、求职、创作使用同一内核和不同回答规则 | AC-10 |
| FR-08 | 风格记忆 | 工作区级偏好可学习、查看和清除 | AC-11 |
| FR-09 | 文档摘要 | 单文档摘要可生成、查看和人工编辑回写 | AC-12 |
| FR-10 | 固定技能 | 联网搜索、网页正文、表格上下文、计算器 | AC-13 |
| FR-11 | 分享与嵌入 | 带有效期的公开只读问答页和 iframe 嵌件 | AC-14 |
| FR-12 | OpenAI 兼容端点 | API Token 绑定工作区，返回标准非流式结构 | AC-15 |
| FR-13 | 全中文界面 | 前端用户文案来自 `zh.json`；服务端错误 message 为中文固定文案 | AC-16 |
| FR-14 | 开源许可页 | 公开页面展示项目许可、第三方组件、版本、许可和来源 | AC-21 |

### 2.2 P0 非功能要求

| 编号 | 要求 | 验收 |
|---|---|---|
| NFR-01 | 仅使用第 4.4 节登记的依赖 | AC-18 |
| NFR-02 | 单 uvicorn 进程；解析子进程并发上限为 1 | AC-20 |
| NFR-03 | 所有时间使用 UTC ISO 8601；所有文本使用 UTF-8 | AC-04 |
| NFR-04 | 未配置模型、联网或分享能力时明确降级，不阻塞本地检索 | AC-08、AC-14 |
| NFR-05 | 分享链接和外部接口默认关闭，必须由用户显式创建 | AC-14、AC-15 |
| NFR-06 | 运行时依赖必须允许商业使用；复用不得改变循文核心契约和品牌身份 | AC-18、AC-21 |
| NFR-07 | 检索阈值必须由固定评测集校准，发布版提供可复现评测报告 | AC-22 |

### 2.3 P1 与明确不做

以下能力在 P0 不实现，也不得顺手加入：

- 向量检索、Rerank、RAPTOR、层级摘要。
- OCR、视觉识图、知识图谱。
- 钉钉、腾讯文档、GitHub、Notion 等连接器。
- 手机 App、PWA、桌面客户端、多语言切换。
- Agent 流程编排、技能市场、MCP、TTS、ASR。
- 支付、套餐、订阅状态机、发票、退款、购买水印。
- 暗色主题、第三方登录、拖拽上传之外的复杂交互。

`work`（工作场景）属于 P1，P0 的 `scenario` 只接受 `study`、`job`、`create`。

### 2.4 开源与发布边界

- 自研代码采用 Apache-2.0。
- P0 依赖以 ADR-001、ADR-007 和第 10.4 节为准。
- 发布时必须附带第三方许可清单和 PDFium 依赖许可文本。
- 应用提供公开的 `/licenses` 页面，说明本项目与第三方组件的许可。
- 复用第三方代码不得复制其产品命名、品牌或核心交互；循文名称、标识和产品设计保持独立。
- 结课阶段可以公开源码；没有补齐 LICENSE、README、依赖说明和安全说明时，不得宣称“已正式开源发布”。

---

## 3. 用户流程与回答状态

### 3.1 主流程

1. 用户注册或登录。
2. 新建工作区；系统根据名称和初始文件推断场景，用户可覆盖。
3. 用户上传一个或多个文档。
4. 系统解析文本、页码、标题和表格，再切片并建立 FTS5 索引。
5. 用户提问；系统先显示证据状态和引用，再流式生成回答。
6. 用户点击 `[n]`，右侧面板定位并高亮对应片段。
7. 用户继续追问、生成摘要、修正风格或创建分享链接。

### 3.2 三态含义

`state` 表示本轮答案的**证据来源**，不表示模型是否可用。

| 状态 | 条件 | 用户看到的结果 |
|---|---|---|
| `kb` | 逐 chunk 覆盖率与最低命中数同时达标，详见第 8.9 节 | 知识库引用 `[n]`、页码、章节和原文 |
| `web` | 知识库未命中，联网被允许且可用 | 网络来源列表和链接，不与知识库编号混用 |
| `none` | 知识库未命中，且没有可用联网通道 | 明确提示未找到，并区分推测内容 |

模型不可用不会改变证据状态。若状态为 `kb` 或 `web` 但没有生成通道，系统仍发送引用或网络来源，再输出规定的降级文案。

### 3.3 典型演示场景

用户上传三份课程 PDF，询问“只出现在第七页的考勤规则是什么”。系统先返回文档名、第 7 页和相关片段，再显示回答；点击 `[1]` 后，右侧原文高亮。随后用户提出知识库外问题，系统进入 `none` 并明确说明未找到。

---

## 4. 架构与运行约束

### 4.1 架构决策

| 编号 | 决策 | 原因 | 不允许的做法 |
|---|---|---|---|
| ADR-001 | PDF 解析使用 pdfplumber，保留其 pypdfium2 依赖，解析放入独立子进程 | pdfplumber 为 MIT 许可，直接复用成熟文本和表格提取；子进程隔离崩溃并处理超时 | 自写通用表格检测器、引入 PyMuPDF |
| ADR-002 | SQLite WAL + FTS5 + jieba，P0 只用 BM25 | 单机可靠、链路可解释、无外部服务 | Redis、Elasticsearch、向量库 |
| ADR-003 | 原生 HTML/CSS/JS，无前端构建链 | 单页应用足够，演示环境简单 | Node、npm、打包器、前端框架 |
| ADR-004 | 单 uvicorn 进程，解析任务串行 | 降低部署和并发故障面 | 多进程 API、任务队列服务 |
| ADR-005 | 生成层通过 OpenAI 兼容 HTTP 接口调用 | 供应商可替换 | 在业务代码中硬编码供应商 SDK |
| ADR-006 | 本地优先，外发能力显式开启 | 私人资料默认不出本机 | 默认上传到云端或隐式联网 |
| ADR-007 | 自研代码 Apache-2.0，禁止强 copyleft 运行时依赖 | 保持开源、演示和后续闭源空间 | AGPL/GPL 依赖混入 |
| ADR-008 | 通用能力优先复用，差异化核心自行实现 | 降低解析、HTTP、测试和安全基础设施的重复开发 | 为展示“自研”而重写成熟协议、解析器或测试框架 |
| ADR-009 | 循文拥有核心领域边界和品牌身份 | 复用基础设施不等于复制产品，避免成为第三方项目的换皮 | 用第三方项目名、品牌或核心流程替代循文 |
| ADR-010 | 许可清单由锁定环境生成，许可页只读取生成结果 | 避免手写清单与实际安装版本漂移 | 在 HTML 中手工维护组件和版本 |
| ADR-011 | 知识库命中由逐 chunk 的绝对内容词覆盖率和最低命中数共同决定，BM25 相对分只用于排序 | 批内相对分会让弱匹配天然接近 1；跨 chunk 并集会把散落词误当成同一证据 | 用相对 `norm` 或跨 chunk 并集决定 `kb/none` |
| ADR-012 | 摘要使用独立线程池，最多一个摘要任务并发 | 保持 202 异步语义，不阻塞请求和解析子进程 | 在 HTTP 请求内同步调用模型 |
| ADR-013 | 数据库迁移使用 `PRAGMA user_version` 和顺序 SQL 文件 | 空库和已有库共用可追踪升级路径 | 只修改建表 SQL 而无迁移 |
| ADR-014 | 匿名分享和 API Token 使用进程内限流 | 防止公开链接和外部接口无限消耗模型额度 | 依赖付费配额占位函数提供安全边界 |
| ADR-015 | 查找归一化先做 Unicode NFKC、大小写折叠，再仅删除拉丁字母与数字之间的连接符 | 让 `GPT-4`、`gpt4`、`ＧＰＴ４` 得到同一 token，同时保留日期、小数和百分号的可区分语义 | 删除所有单字 token，或改写 `2025-2026`、`3.14`、`50%` 的数字分隔符 |
| ADR-016 | chunk 以页码为硬边界；短结构块不跨节、不跨页合并，并记录 `short_chunk` 警告 | 引用页码正确性优先于 chunk 长度整齐，避免多页内容被压缩到起始页 | 为凑足 `CHUNK_MIN_CHARS` 而跨节或跨页合并 |
| ADR-017 | 查找归一化将中文年月日确定性地转换为 ISO 日期 | 同一日期在 Word 与 CSV 中可被相同查询命中 | 为不同来源保存互不相干的日期 token |
| ADR-018 | 知识库状态门禁使用工作区级 IDF 加权覆盖率；`section` 权重可由配置启用，P0 默认由 ADR-019 设为 `1.0` | 原始覆盖率受问题长度和答案数字词缺失影响，无法形成可校准分离 | 使用全库 df、跨工作区 df、未定义的标题加分或只看相对 BM25 分 |
| ADR-019 | P0 节标题权重暂设为 `1.0`；最终排序按 IDF 覆盖率、hits、BM25、文档名、页码确定性决胜 | 标题字段尚未真实落地，1.5 代理权重无净收益且会改变负样本上限；并列不能依赖文件系统顺序 | 依赖 `Path.iterdir()` 顺序、浮点并列随机取首项或在无 section 数据时强行加权 |
| ADR-020 | M1 使用应用工厂、单 worker 线程和单解析子进程；健康检查与 worker 输入使用固定 JSON 契约 | 保证测试可注入临时配置，并让串行队列和子进程边界可独立验证 | 在 import 时绑定生产数据库、全局启动匿名线程或拼接命令字符串传参 |
| ADR-021 | JWT 中间件只作用于 `/api/*`；`tenant_id` claim 仅作一致性断言，真实租户从数据库用户记录读取 | 防止静态页面被误拦截，也防止伪造 claim 直接成为授权来源 | 用 JWT claim 直接过滤租户数据，或让首页/health/static/vendor 依赖 Bearer |
| ADR-022 | M2 `/evidence` 是长期保留的非流式证据接口；M3 `/chat` 复用同一个 `EvidenceService` 与 citation DTO，完整原文按 `chunk_id` 单独获取 | 无模型证据闭环可独立测试，M3 不需要复制检索、三态或持久化逻辑；citation 事件保持小载荷 | 把 `/evidence` 当作临时死接口，在 `/chat` 中重写检索/状态逻辑，或把完整 chunk 正文嵌入 citation 事件 |
| ADR-023 | DOCX 可选启用同页相邻短节合并；两段均小于 `CHUNK_MIN_CHARS` 且合并后不超过 `CHUNK_MAX_CHARS` 时才合并 | 改善标题密集 DOCX 的逐 chunk 覆盖率，同时保持页码硬边界和其他格式行为不变 | 跨页合并、合并重叠 chunk、对 PDF 静默启用或绕过 45 题门禁 |

CHG-12（2026-12-05）明确 M2 起的 AC-22 只计算实际交付的 first citation；产品负责人接受 28/30 的已知偏差并允许 M3 开发，但不豁免 G3/发布门禁。
CHG-13（2026-12-05）明确零内容 token 的 chunk 草稿在索引阶段跳过；有效草稿仍按原顺序连续编号，全部草稿均为零 token 时才以 `empty_text` 失败。
CHG-14（2026-12-05）明确报告用 `Gate applies` 表示是否应用门禁，命令行先输出交付引用指标，内部候选指标命名为 `first_candidate_accuracy`。

### 4.2 运行模型

- Python：3.13，解释器 `D:\IDEA\Python\python.exe`。
- 虚拟环境：`app\.venv`。
- Web/API：单 uvicorn 进程，同端口 `8000`。
- 数据库：SQLite WAL，路径 `app\data\opc.db`。
- 每个连接使用 `check_same_thread=False`、`PRAGMA foreign_keys=ON` 和 `SQLITE_BUSY_TIMEOUT_MS`。
- 解析：API 进程启动一个子进程执行当前 job；全局同时只允许一个解析子进程。
- 子进程超时使用 `PARSE_TIMEOUT_SECONDS`；超时后终止并把任务标记为 `failed`。
- 应用重启时，任何 `pending`、`parsing`、`chunking` 任务标记为 `failed`，错误码 `job_interrupted`。
- worker 输入固定为一个 JSON 命令行参数：`doc_id`、`workspace_id`、`source_path`、`extension`、`output_dir`。子进程仅在所有输出文件 flush 并关闭后以 0 退出。
- 摘要由独立单线程池执行，并发为 `SUMMARY_CONCURRENCY`；“排队”对应 `pending`，“执行”对应 `generating`。
- 解析只能用标准库 `subprocess` 管理；路径参数使用 JSON 传递，不拼接命令字符串。

### 4.3 文件布局

```text
app/
├─ .venv/
├─ backend/
│  ├─ main.py
│  ├─ config.py
│  ├─ db.py
│  ├─ auth.py
│  ├─ errors.py
│  ├─ logging_config.py
│  ├─ models.py
│  ├─ static_routes.py
│  ├─ resources/
│  │  ├─ zh_stopwords.txt
│  │  └─ token_rules.json
│  ├─ migrations/
│  │  ├─ 001_init.sql
│  │  └─ 002_token_df.sql
│  ├─ routers/
│  │  ├─ auth.py
│  │  ├─ workspaces.py
│  │  ├─ documents.py
│  │  ├─ jobs.py
│  │  ├─ chat.py
│  │  ├─ summaries.py
│  │  ├─ shares.py
│  │  ├─ public.py
│  │  ├─ api_tokens.py
│  │  ├─ openai_compat.py
│  │  ├─ usage.py
│  │  └─ licenses.py
│  ├─ services/
│  │  ├─ parse_pdf.py
│  │  ├─ parse_office.py
│  │  ├─ chunker.py
│  │  ├─ retriever.py
│  │  ├─ retrieval_score.py
│  │  ├─ llm.py
│  │  ├─ prompts.py
│  │  ├─ websearch.py
│  │  ├─ flags.py
│  │  └─ style.py
│  └─ workers/
│     └─ parse_worker.py
├─ web/
│  ├─ index.html
│  ├─ app.js
│  ├─ style.css
│  ├─ licenses.html
│  ├─ licenses.js
│  ├─ licenses.json
│  ├─ vendor/
│  │  ├─ manifest.json
│  │  └─ pico/
│  │     ├─ pico.min.css
│  │     └─ LICENSE
│  └─ i18n/
│     ├─ zh.json
│     └─ en.json
└─ data/
   ├─ files/{workspace_id}/{doc_id}.{ext}
   ├─ parsed/{doc_id}.md
   ├─ parsed/{doc_id}.meta.json
   ├─ logs/app.log
   └─ opc.db
```

项目根目录还应有 `tests/`、`evaluation/corpus/{study,job,create}/`、`evaluation/corpus.sha256`、`evaluation/cases.json`、`evaluation/cases.sha256`、`evaluation/freeze.md`、`evaluation/precheck.json`、`evaluation/precheck.md`、`evaluation/report.md`、`tools/run_eval.py`、`tools/build_licenses.py`、`requirements.txt`、`requirements.lock.txt`、`README.md`、`LICENSE`、`NOTICE`、`TRADEMARKS.md`、`THIRD_PARTY_NOTICES.md`、`.gitignore` 和 `.env.example`。

### 4.4 依赖白名单

| 依赖 | 许可 | 用途 |
|---|---|---|
| `fastapi` | MIT | HTTP 与路由 |
| `uvicorn` | BSD-3-Clause | 单进程服务器 |
| `python-multipart` | Apache-2.0 | multipart 文件上传 |
| `pdfplumber` | MIT | PDF 文本、字符坐标和表格提取 |
| `pypdfium2` | Apache-2.0 或 BSD-3-Clause | pdfplumber 的 PDFium 支持 |
| `beautifulsoup4` | MIT | 网页正文提取 |
| `python-docx` | MIT | DOCX 解析 |
| `openpyxl` | MIT | XLSX 解析 |
| `python-pptx` | MIT | PPTX 解析 |
| `jieba` | MIT | 中文分词 |
| `httpx` | BSD-3-Clause | 模型与网页 HTTP 客户端 |
| `pyjwt` | MIT | JWT 签发与校验 |
| `python-dotenv` | BSD-3-Clause | `.env` 读取 |
| `email-validator` | Unlicense | 邮箱格式校验 |
| Pico CSS 2.1.1 | MIT | 本地 vendored 的 HTML 可访问基础样式 |
| `pip-licenses` | MIT | 仅开发期生成第三方许可清单 |
| `pip-audit` | Apache-2.0 | 仅开发期依赖漏洞审计 |

CSV、TXT、MD 解析使用 Python 标准库。测试使用标准库 `unittest` 和 `httpx`。PDF 的表格提取不得自行实现通用识别器；使用 pdfplumber 的表格提取，失败时按第 8.2 节降级。新增依赖前必须更新本节、完成许可审查并增加 ADR。

### 4.5 配置

所有可调参数集中在 `config.py`，环境变量可覆盖；使用 `python-dotenv` 读取 `.env`。

最小配置：

```text
OPC_PORT=8000
OPC_DB_PATH=
OPC_DATA_DIR=
OPC_PROJECT_SOURCE_URL=
OPC_JWT_SECRET=
OPC_JWT_TTL_HOURS=24
OPC_LLM_BASE_URL=
OPC_LLM_API_KEY=
OPC_LLM_MODEL=
OPC_WEB_PROVIDER=
OPC_WEB_API_KEY=
OPC_WATERMARK=false
```

未设置 `OPC_JWT_SECRET` 时，首次启动生成 32 字节随机密钥并保存到当前 `Settings.data_dir/.jwt_secret`。默认 data_dir 为 `app/data`，测试可注入临时目录。不得把密钥写入日志或数据库。

---

## 5. 数据模型

### 5.1 表结构

以下类型使用 SQLite 亲和类型。主键由程序生成，统一为不带前后缀的随机文本 ID。

```sql
tenants(
  id TEXT PRIMARY KEY,
  name TEXT,
  plan TEXT NOT NULL DEFAULT 'free',
  status TEXT NOT NULL DEFAULT 'active',
  created_at TEXT NOT NULL
);

users(
  id TEXT PRIMARY KEY,
  tenant_id TEXT NOT NULL,
  email TEXT NOT NULL UNIQUE,
  password_hash TEXT NOT NULL,
  role TEXT NOT NULL DEFAULT 'owner',
  created_at TEXT NOT NULL
);

workspaces(
  id TEXT PRIMARY KEY,
  tenant_id TEXT NOT NULL,
  name TEXT NOT NULL,
  scenario TEXT NOT NULL,
  style_json TEXT NOT NULL DEFAULT '{}',
  params_json TEXT NOT NULL DEFAULT '{}',
  created_at TEXT NOT NULL
);

documents(
  id TEXT PRIMARY KEY,
  workspace_id TEXT NOT NULL,
  filename TEXT NOT NULL,
  mime TEXT NOT NULL,
  size INTEGER NOT NULL,
  path TEXT NOT NULL,
  status TEXT NOT NULL,
  page_count INTEGER NOT NULL DEFAULT 0,
  err TEXT,
  created_at TEXT NOT NULL
);

jobs(
  id TEXT PRIMARY KEY,
  workspace_id TEXT NOT NULL,
  document_id TEXT NOT NULL,
  status TEXT NOT NULL,
  progress INTEGER NOT NULL DEFAULT 0,
  err TEXT,
  created_at TEXT NOT NULL,
  started_at TEXT,
  finished_at TEXT
);

chunks(
  id TEXT PRIMARY KEY,
  document_id TEXT NOT NULL,
  workspace_id TEXT NOT NULL,
  seq INTEGER NOT NULL,
  text TEXT NOT NULL,
  page_no INTEGER NOT NULL,
  section TEXT,
  char_start INTEGER NOT NULL,
  char_end INTEGER NOT NULL,
  tokens INTEGER NOT NULL
);

chunks_fts(text_tokens);

token_df(
  workspace_id TEXT NOT NULL,
  token TEXT NOT NULL,
  df INTEGER NOT NULL,
  updated_at TEXT NOT NULL,
  PRIMARY KEY (workspace_id, token)
);

messages(
  id TEXT PRIMARY KEY,
  workspace_id TEXT NOT NULL,
  user_id TEXT NOT NULL,
  role TEXT NOT NULL,
  content TEXT NOT NULL,
  state TEXT,
  created_at TEXT NOT NULL
);

citations(
  id TEXT PRIMARY KEY,
  message_id TEXT NOT NULL,
  chunk_id TEXT NOT NULL,
  score REAL NOT NULL,
  page_no INTEGER NOT NULL,
  section TEXT,
  quote TEXT NOT NULL
);

web_sources(
  id TEXT PRIMARY KEY,
  message_id TEXT NOT NULL,
  ordinal INTEGER NOT NULL,
  title TEXT NOT NULL,
  url TEXT NOT NULL,
  quote TEXT
);

summaries(
  id TEXT PRIMARY KEY,
  workspace_id TEXT NOT NULL,
  document_id TEXT NOT NULL,
  text TEXT,
  status TEXT NOT NULL,
  edited INTEGER NOT NULL DEFAULT 0,
  err TEXT,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
);

usage_events(
  id TEXT PRIMARY KEY,
  ts TEXT NOT NULL,
  tenant_id TEXT NOT NULL,
  user_id TEXT,
  workspace_id TEXT,
  action TEXT NOT NULL,
  units REAL NOT NULL,
  model_source TEXT,
  cost_est REAL
);

feature_flags(
  key TEXT PRIMARY KEY,
  plan_free INTEGER NOT NULL DEFAULT 1,
  plan_pro INTEGER NOT NULL DEFAULT 1,
  plan_ent INTEGER NOT NULL DEFAULT 1,
  enabled INTEGER NOT NULL DEFAULT 1
);

quotas(
  tenant_id TEXT PRIMARY KEY,
  storage_bytes INTEGER NOT NULL,
  credits_daily INTEGER NOT NULL,
  seats INTEGER NOT NULL
);

provider_keys(
  id TEXT PRIMARY KEY,
  tenant_id TEXT NOT NULL,
  kind TEXT NOT NULL,
  base_url TEXT NOT NULL,
  key_enc TEXT NOT NULL,
  model TEXT NOT NULL,
  is_default INTEGER NOT NULL DEFAULT 0
);

shares(
  id TEXT PRIMARY KEY,
  workspace_id TEXT NOT NULL,
  slug TEXT NOT NULL UNIQUE,
  expires_at TEXT NOT NULL,
  enabled INTEGER NOT NULL DEFAULT 1,
  created_at TEXT NOT NULL
);

api_tokens(
  id TEXT PRIMARY KEY,
  tenant_id TEXT NOT NULL,
  workspace_id TEXT NOT NULL,
  name TEXT NOT NULL,
  hash TEXT NOT NULL UNIQUE,
  last_used TEXT,
  created_at TEXT NOT NULL
);

redemption_codes(
  code TEXT PRIMARY KEY,
  plan TEXT NOT NULL,
  credits INTEGER NOT NULL,
  days INTEGER NOT NULL,
  used_by TEXT
);
```

### 5.2 索引

至少创建以下索引：

```sql
CREATE INDEX idx_workspaces_tenant ON workspaces(tenant_id);
CREATE INDEX idx_documents_workspace ON documents(workspace_id);
CREATE INDEX idx_jobs_document ON jobs(document_id);
CREATE UNIQUE INDEX idx_chunks_document_seq ON chunks(document_id, seq);
CREATE INDEX idx_token_df_workspace_df ON token_df(workspace_id, df);
CREATE INDEX idx_messages_workspace_created ON messages(workspace_id, created_at);
CREATE INDEX idx_citations_message ON citations(message_id);
CREATE INDEX idx_web_sources_message ON web_sources(message_id);
CREATE INDEX idx_summaries_document ON summaries(document_id);
CREATE INDEX idx_shares_workspace ON shares(workspace_id);
CREATE INDEX idx_api_tokens_workspace ON api_tokens(workspace_id);
```

### 5.3 不变量

1. 开启 `PRAGMA foreign_keys=ON`；删除使用显式事务和顺序化清理。
2. `workspaces.scenario ∈ {study, job, create}`。
3. `documents.status ∈ {pending, parsing, chunking, ready, failed}`。
4. `jobs.status` 与 `documents.status` 使用同一状态机。
5. `chunks.page_no >= 1`；无页码格式填 1，`section` 可为空字符串。
6. `chunks.char_end > chunks.char_start`，`trim(text)` 非空。
7. 同一文档内 `chunks.seq` 从 1 连续递增且唯一；不同文档可重复。
8. `messages.role ∈ {user, assistant}`；`user` 的 `state` 为 `NULL`，`assistant` 的 `state ∈ {kb, web, none}`；assistant 消息的 `user_id` 继承本轮提问者。
9. `citations.chunk_id` 必须存在，且对应 chunk 与 message 属于同一 workspace。
10. `web_sources.ordinal` 在同一 message 内唯一，`url` 只能为 HTTP(S)。
11. `summaries.status ∈ {pending, generating, ready, failed}`。
12. 所有时间字段保存 `YYYY-MM-DDTHH:MM:SSZ`。
13. `chunks_fts.rowid = chunks.rowid`。
14. `api_tokens.hash` 只保存 Token 的 SHA-256，不保存明文。
15. `provider_keys.key_enc` 不得保存明文。P0 不提供 provider key 管理接口，该表为预留结构。
16. `documents.path` 保存相对于 `app/data/files` 的路径；解析后的绝对路径必须仍位于数据目录内。
17. 文档状态置为 `ready` 前必须已有至少 1 条可索引 chunk；写入前对每个草稿执行 `normalize_tokens(chunk.text)`，零 token 草稿不得写入 chunks/FTS，也不得占用 `seq`。其余 chunk 按原顺序从 1 连续编号；全部草稿均为零 token 时置为 `failed`，错误码 `empty_text`。发生跳过时在解析 meta 的 `warnings` 中记录 `empty_text_chunk_skipped`，不得把该警告写入 `documents.err`。
18. 数据库版本由 `PRAGMA user_version` 记录；迁移文件按文件名顺序执行，每个版本只执行一次。
19. `token_df` 必须以 `workspace_id` 隔离；`df` 等于该工作区内包含 token 的 ready chunks 数，`N` 等于该工作区 ready chunks 总数。
20. chunk 新增、删除、重切或文档状态变化时，`token_df` 必须在同一事务中同步更新；不得使用其他工作区或未就绪文档计算 IDF。
21. `SECTION_TITLE_IDF_WEIGHT` 只对查询 token 同时命中 chunk 的 `section` 时生效，默认值为 `1.5`。
22. 删除或重切索引前，若 chunk 与 `chunks_fts` 行数不一致、待删除 token 的 `df<1` 或减量会使 `df<0`，必须抛出 `IndexInconsistencyError` 并回滚事务，不得先删除 chunks 或依赖 SQLite `CHECK` 兜底。

### 5.4 删除语义

删除工作区时，依次删除：

1. citations、web_sources、messages。
2. summaries、jobs、chunks、`chunks_fts` 和 `token_df` 对应项。
3. documents、shares、api_tokens。
4. 工作区文件和解析产物。
5. workspaces。

数据库删除在同一事务内完成并先提交；文件清理在提交后执行，失败最多重试 `FILE_DELETE_RETRIES` 次并写日志。数据库提交成功而文件清理失败时，工作区不得复活或回滚，返回 `internal_error` 供调用方知悉残留文件；后续重试返回 `not_found`。

### 5.5 数据库迁移

- 迁移文件位于 `app/backend/migrations/`，命名格式 `NNN_description.sql`。
- 初始版本为 `001_init.sql`，目标版本号写入 `PRAGMA user_version`。
- 启动时由 `db.py` 读取当前 `user_version`，按数字顺序执行大于当前版本的迁移。
- 每个迁移在独立事务中执行；成功后才更新 `user_version`，失败则回滚并阻止应用进入可服务状态。
- 迁移只能向前执行，不提供自动降级。全新空库和已有开发库都必须能升级到同一版本。

---

## 6. API 契约

### 6.1 通用规则

- Web API 前缀：`/api`。
- 除 `/api/auth/register`、`/api/auth/login`、`/api/public/*` 和 OpenAI 兼容端点外，全部要求 `Authorization: Bearer <jwt>`。
- JWT 中间件只作用于 `/api/*`；`/health`、`/`、`/static/*`、`/vendor/*` 一律公开。OpenAI 兼容端点使用 API Token，不进入 JWT 中间件。
- OpenAI 兼容端点只接受 API Token，不接受 Web JWT。
- 请求和响应均为 UTF-8 JSON，上传除外。
- 错误格式固定：

```json
{"error":{"code":"error_code","message":"中文提示"}}
```

- 404 同时用于“资源不存在”和“跨租户不可见”，避免泄露资源是否存在。
- SSE 是唯一例外响应格式，错误发生在流开始前时仍返回 JSON；流开始后使用 `error` 事件。
- `GET /health` 是公开端点，不写数据库、不启动解析任务，返回 `{"status":"ok","version":"0.1.0"}`。

### 6.2 认证

```text
POST /api/auth/register
body: {"email": "...", "password": "..."}
200: {"token": "...", "tenant_id": "...", "user_id": "..."}

POST /api/auth/login
body: {"email": "...", "password": "..."}
200: {"token": "...", "tenant_id": "...", "user_id": "..."}

GET /api/auth/me
200: {"user_id": "...", "tenant_id": "...", "email": "...", "role": "owner"}
```

密码至少 8 个字符。密码使用标准库 `hashlib.scrypt(n=16384, r=8, p=1, dklen=32)` 和每用户随机盐；存储格式为 `scrypt$<salt_b64>$<hash_b64>`。邮箱冲突返回 409 `email_exists`。

JWT 使用 HS256，claims 固定为 `sub=user_id`、`tenant_id`、`exp`（UTC 过期时间）。`Authorization` 必须使用 `Bearer <jwt>`；缺失、签名错误或过期统一返回 401 `unauthorized`。鉴权必须使用 `sub` 查询 `users`，取得用户当前状态和真实 `tenant_id`；只有用户存在、状态为 active 且 `tenant_id` claim 与数据库值一致时才通过。所有租户过滤使用数据库中的 `tenant_id`，不得直接把 claim 作为授权来源。

注册在单个事务中创建一个 tenant 和一个 owner user。`tenant.name` 固定为“个人空间”，邮箱只保存在 `users.email`，不回显为租户名称。

### 6.3 工作区

```text
GET    /api/workspaces
200: [{"id":"...","name":"...","scenario":"study","doc_count":3}]

POST   /api/workspaces
body: {"name":"课程资料","scenario":"study?"}
201: {"id":"...","name":"课程资料","scenario":"study"}

DELETE /api/workspaces/{wid}
200: {"ok":true}
```

`scenario` 缺省时由第 8.7 节推断。没有合法文档时 `doc_count=0`。

### 6.4 文档与任务

```text
POST /api/workspaces/{wid}/documents
Content-Type: multipart/form-data
field: file
202: {"doc_id":"...","job_id":"..."}

GET /api/jobs/{job_id}
200: {"status":"parsing","progress":35,"err":null}

GET /api/workspaces/{wid}/documents
200: [{"id":"...","filename":"制度.pdf","status":"ready","page_count":12,"size":12345,"created_at":"..."}]

GET /api/documents/{did}/chunks?offset=0&limit=20
200: [{"seq":1,"text":"...","page_no":3,"section":"第二章 考勤"}]

DELETE /api/documents/{did}
200: {"ok":true}
```

上传限制：单文件不超过 `MAX_UPLOAD_BYTES`；扩展名白名单 `pdf, docx, xlsx, csv, pptx, txt, md`。原始文件名只用于展示，磁盘名使用 `{doc_id}.{ext}`。截断响应中的 `text` 时不得改变数据库原文。

### 6.5 对话与 SSE

```text
POST /api/workspaces/{wid}/chat
Content-Type: application/json
body: {"question":"...","web":false,"top_k":8}
Content-Type: text/event-stream
```

`top_k` 范围为 1–`MAX_TOP_K`。工作区仍有文档处于 `pending`、`parsing` 或 `chunking` 时允许提问，但只能检索已就绪文档；响应中不放未完成文档。

M2 无模型证据入口：

```text
POST /api/workspaces/{wid}/evidence
Content-Type: application/json
body: {"question":"...","top_k":8}
200:
{
  "message_id": "...",
  "state": "kb|none",
  "citations": [
    {
      "n": 1,
      "chunk_id": "...",
      "doc": "制度.pdf",
      "page": 3,
      "section": "第二章 考勤",
      "quote": "...",
      "score": 0.62
    }
  ]
}
```

`/evidence` 在 M3 后继续保留，用于无模型演示、自动验收和 API 调用；M3 的 `/chat` 必须复用同一
`EvidenceService` 和 citation DTO，不得复制检索或三态判定。`top_k` 范围和 ready-only 规则与
`/chat` 相同；M2 最多返回 `min(PROMPT_TOP_N, top_k)` 个 citation，`state=none` 时 citations 为空。

完整 chunk 详情：

```text
GET /api/chunks/{chunk_id}
200:
{
  "chunk_id": "...",
  "document_id": "...",
  "doc": "制度.pdf",
  "page": 3,
  "section": "第二章 考勤",
  "char_start": 120,
  "char_end": 480,
  "text": "完整 chunk 原文"
}
```

该端点只允许当前租户访问，且只返回 ready 文档中的 chunk。

事件类型：

| event | data |
|---|---|
| `state` | `{"state":"kb"}` |
| `citation` | `{"n":1,"chunk_id":"...","doc":"制度.pdf","page":3,"section":"第二章 考勤","quote":"...","score":0.62}` |
| `web_source` | `{"n":1,"title":"...","url":"https://...","quote":"..."}` |
| `delta` | `{"text":"..."}` |
| `error` | `{"code":"...","message":"..."}` |
| `done` | `{"message_id":"...","state":"kb"}` |

固定顺序：

1. 第一个事件必须是 `state`。
2. `kb` 的所有 `citation` 在第一个 `delta` 前发送。
3. `web` 的所有 `web_source` 在第一个 `delta` 前发送。
4. `done.state` 必须与首事件一致。
5. 同一条回答只允许一种证据来源，禁止混用 `[n]` 和网络编号。
6. 服务端只保留已发 `citation` 范围内的 `[n]`；越界标记直接剥离。
7. 引用 `quote` 最长 `CITATION_QUOTE_MAX_CHARS` 个字符。

`quote` 是 `chunk.text` 的确定性展示窗口，最多 `CITATION_QUOTE_MAX_CHARS` 个字符；优先从查询
token 在原文中最早出现的位置向前保留上下文，找不到原文位置时从 `chunk.text` 开头截取。
`quote` 不参与 AC-22 关键词门禁；门禁只读取 `chunks.text` 全文。完整正文由
`GET /api/chunks/{chunk_id}` 获取，不嵌入 citation 事件。

服务端最多发送 `min(PROMPT_TOP_N, top_k)` 条 `citation`；`web` 状态最多发送同样数量的 `web_source`。其余候选项不进入事件流，也不进入提示词。

降级规则：

- 有检索结果但无生成通道：发送原有 `citation`，再发送固定文案 `未配置生成通道，以下为检索到的原文片段`，最后 `done`。
- `web` 可用但无生成通道：发送 `web_source`，再发送固定文案 `未配置生成通道，以下为检索到的网络来源`。
- 生成通道在首个 `delta` 前失败：按无生成通道规则降级。
- 生成通道在首个 `delta` 后失败：发送 `error`，再发送 `done`，不得重试隐藏故障。

### 6.6 摘要

```text
POST /api/workspaces/{wid}/summaries
body: {"document_id":"..."}
202: {"summary_id":"...","status":"pending"}

GET /api/summaries/{sid}
200: {"text":"...","status":"ready","edited":true}

PUT /api/summaries/{sid}
body: {"text":"人工修改后的摘要"}
200: {"ok":true}
```

只允许对 `ready` 文档生成摘要。没有生成通道时，摘要状态为 `failed`，错误码 `provider_unavailable`。人工编辑把 `edited` 置 1。

POST 请求只入队并立即返回 202。后台线程按 `pending → generating → ready|failed` 更新状态；应用重启时，把未完成的摘要置为 `failed`，错误码 `job_interrupted`。前端使用 GET 轮询，不保持生成请求。

### 6.7 风格

```text
GET /api/workspaces/{wid}/style
200: {"scenario":"study","prefs":[{"key":"tone","value":"更正式"}]}

PUT /api/workspaces/{wid}/style
body: {"prefs":[{"key":"tone","value":"更正式"}]}
200: {"ok":true}
```

传入空数组表示清除全部偏好。

### 6.8 分享与公开问答

```text
POST   /api/workspaces/{wid}/shares
body: {"days":7}
201: {"id":"...","slug":"...","url":"http://localhost:8000/embed/..."}

GET    /api/workspaces/{wid}/shares
200: [{"id":"...","slug":"...","expires_at":"...","enabled":true}]

DELETE /api/workspaces/{wid}/shares/{share_id}
200: {"ok":true}

GET    /api/public/{slug}
200: {"workspace_name":"...","expires_at":"...","enabled":true}

POST   /api/public/{slug}/chat
body: {"question":"...","web":false,"top_k":8}
SSE: 与 6.5 节事件相同

GET    /embed/{slug}
200: text/html
```

`days` 范围为 1–`SHARE_MAX_DAYS`。公开页只提供只读问答和证据片段，不提供文档列表、原文件下载、摘要编辑或风格编辑。过期、禁用或不存在统一返回 404 `share_not_found`。

公开问答强制 `web=false`。即使请求传入 `web=true`，服务端也必须忽略该值并强制不联网，不得调用联网搜索或网页抓取。

### 6.9 API Token 与 OpenAI 兼容端点

```text
POST   /api/workspaces/{wid}/tokens
body: {"name":"自动化脚本"}
201: {"id":"...","name":"自动化脚本","token":"只显示一次的明文Token"}

GET    /api/workspaces/{wid}/tokens
200: [{"id":"...","name":"自动化脚本","last_used":null,"created_at":"..."}]

DELETE /api/workspaces/{wid}/tokens/{token_id}
200: {"ok":true}

POST   /api/v1/chat/completions
Authorization: Bearer <api-token>
body: OpenAI Chat Completions 非流式请求
200: OpenAI Chat Completions 响应结构
```

API Token 必须绑定一个工作区。端点忽略请求中的其他工作区信息，只检索 Token 所属工作区。响应可以增加自定义 `citations` 字段，但不得移除 OpenAI 标准字段。

### 6.10 用量

```text
GET /api/usage/me
200: {"storage_bytes":123,"calls_today":4,"events":[...]}
```

用量面板只读，不返回文档正文、提示词全文、密钥或模型原始响应。

### 6.11 开源许可页

```text
GET /licenses
200: text/html

GET /LICENSE
200: text/plain

GET /THIRD_PARTY_NOTICES.md
200: text/markdown

GET /TRADEMARKS.md
200: text/markdown

GET /licenses.json
200:
{
  "project": {
    "name": "循文",
    "version": "0.1.0",
    "license": "Apache-2.0",
    "source_url": "项目公开仓库地址",
    "notice_url": "/LICENSE"
  },
  "packages": [
    {
      "name": "pdfplumber",
      "version": "0.11.11",
      "license": "MIT",
      "source_url": "https://github.com/jsvine/pdfplumber",
      "license_url": "第三方许可原文地址",
      "copyright": "版权声明",
      "modified": false,
      "notice": ""
    }
  ],
  "generated_at": "YYYY-MM-DDTHH:MM:SSZ"
}
```

两个端点均不要求登录。页面必须可从首页页脚进入，展示完整包列表、许可标识、来源、修改状态和必要通知。`licenses.json` 由锁定环境生成，部署时不得手工改成与实际安装不一致的版本。

### 6.12 错误码

| code | HTTP | 场景 |
|---|---|---|
| `invalid_credentials` | 401 | 登录失败 |
| `unauthorized` | 401 | JWT、API Token 缺失或失效 |
| `forbidden` | 403 | 跨租户或跨工作区访问 |
| `feature_disabled` | 403 | flag 关闭 |
| `not_found` | 404 | 资源不存在 |
| `method_not_allowed` | 405 | 请求方法不受支持 |
| `share_not_found` | 404 | 分享过期、禁用或不存在 |
| `email_exists` | 409 | 邮箱已注册 |
| `invalid_file_type` | 422 | 类型不在白名单 |
| `file_too_large` | 422 | 超过 50 MB |
| `empty_text` | — | 仅写入 document/job 状态，不作为 HTTP 错误响应 |
| `ocr_required` | — | 扫描件需要 OCR，仅写入 document/job 状态 |
| `parse_timeout` | — | 解析超时，仅写入 document/job 状态 |
| `parse_failed` | — | 其他解析失败，仅写入 document/job 状态 |
| `validation_error` | 422 | 字段不合法 |
| `provider_unavailable` | 503 | 生成或联网能力不可用 |
| `job_interrupted` | 500 | 进程重启导致任务中断 |
| `rate_limited` | 429 | 公开分享、API Token 或来源 IP 超过限流 |
| `internal_error` | 500 | 未预期错误 |

---

## 7. 配置常量

以下值只在 `config.py` 定义；算法和测试通过配置键引用，不复制魔法数字。

| 键 | 默认值 | 含义 |
|---|---:|---|
| `MAX_UPLOAD_BYTES` | `52428800` | 单文件 50 MB |
| `PARSE_TIMEOUT_SECONDS` | `120` | 解析子进程超时 |
| `PARSE_CONCURRENCY` | `1` | 解析并发上限 |
| `FILE_DELETE_RETRIES` | `3` | 文件删除重试次数 |
| `SQLITE_BUSY_TIMEOUT_MS` | `5000` | SQLite 锁等待上限 |
| `CHUNK_MIN_CHARS` | `400` | 切片目标下限 |
| `CHUNK_MAX_CHARS` | `600` | 切片目标上限 |
| `CHUNK_OVERLAP_CHARS` | `80` | 切片重叠 |
| `TABLE_CHUNK_MAX_CHARS` | `2000` | 表格切片上限 |
| `DEFAULT_TOP_K` | `8` | 默认召回数 |
| `MAX_TOP_K` | `20` | 单次请求最大召回数 |
| `PROMPT_TOP_N` | `4` | 进入生成提示词的片段数 |
| `RAG_COVERAGE_IDF_MIN` | `0.40` | 单 chunk 最低 IDF 加权覆盖率，必须由 AC-22 校准并回填 |
| `RAG_MIN_HITS` | `2` | 单 chunk 最低命中词数；查询内容词不足时取内容词数 |
| `SECTION_TITLE_IDF_WEIGHT` | `1.0` | P0 暂不启用；待真实 chunker/section 落地后再校准 |
| `STOPWORDS_FILE` | `app/backend/resources/zh_stopwords.txt` | 固定中文停用词表 |
| `TOKEN_RULES_FILE` | `app/backend/resources/token_rules.json` | 固定分词、大小写和数字归一化规则 |
| `RAG_CONTEXT_MAX_CHARS` | `6000` | 提示词证据上限 |
| `CITATION_QUOTE_MAX_CHARS` | `240` | 引用摘要上限 |
| `PDF_MIN_TEXT_CHARS_PER_DOC` | `50` | 扫描件判定阈值 |
| `PDF_HEADING_SCALE` | `1.15` | 标题字号相对正文的倍数 |
| `WEB_TIMEOUT_SECONDS` | `10` | 网页和搜索超时 |
| `WEB_MAX_REDIRECTS` | `3` | 网页最大重定向 |
| `SHARE_DEFAULT_DAYS` | `7` | 默认分享天数 |
| `SHARE_MAX_DAYS` | `30` | 分享最长有效天数 |
| `JWT_TTL_HOURS` | `24` | JWT 有效期 |
| `LLM_TIMEOUT_SECONDS` | `60` | 单次模型请求超时 |
| `HISTORY_ROUNDS` | `3` | 生成提示词携带的历史轮数 |
| `SUMMARY_CONCURRENCY` | `1` | 摘要线程池并发上限 |
| `RATE_WINDOW_SECONDS` | `60` | 限流窗口 |
| `RATE_SHARE_PER_WINDOW` | `20` | 每个分享 slug 每窗口请求数 |
| `RATE_API_TOKEN_PER_WINDOW` | `60` | 每个 API Token 每窗口请求数 |
| `RATE_IP_PER_WINDOW` | `30` | 每个来源 IP 每窗口请求数 |

阈值调整必须附带 AC-22 的固定评测集结果；不得只改数值让演示通过。

---

## 8. 解析、切片与检索

### 8.1 解析输出

每个文档成功解析后生成：

- `parsed/{doc_id}.md`：规范化文本，保留标题和 Markdown 表格。
- `parsed/{doc_id}.meta.json`：`page_count`、`blocks`、`sections`、`warnings`。

`blocks` 至少包含：

```json
{"kind":"text|heading|table","page_no":1,"section":"","char_start":0,"char_end":120,"text":""}
```

`char_start` 与 `char_end` 是 `parsed/{doc_id}.md` 经 UTF-8 解码后的 Python 字符串全局偏移，从 0 开始，前闭后开。每页文本不得单独重置偏移；前端必须渲染同一份 md 内容并用该偏移定位。

写入文件后先 `flush`、关闭，再由切片步骤读取。

### 8.2 PDF

使用 pdfplumber：

1. 用 `pdfplumber.open(path)` 逐页读取，页码为页面索引加 1。
2. 使用 pdfplumber 的文本行和字符数据形成文本块，保留页码与字符区间。
3. 计算正文中位字号；字号达到正文的 `PDF_HEADING_SCALE` 倍，或字体名称包含 `Bold`、`Black`、`Heavy` 时，识别为标题。
4. 维护章节栈，标题变化时更新 `section`。
5. 使用 `page.find_tables()` 提取表格并规范化为 Markdown；不得另写通用表格识别器覆盖其职责。
6. 有效表格必须至少有 2 行 2 列、表头至少 2 个非空单元格、所有行列宽度一致且没有合并或 `None` 单元格；有效表格覆盖的文本行不得再作为普通文本块输出。没有有效表格、行列不一致或单元格无法组行时，降级为普通文本块，并在 meta 写入 `table_fallback`。
7. pdfplumber 已声明的 pypdfium2 依赖保留在锁定清单中，不直接在业务代码中重复实现 PDF 渲染或解析。
8. `documents.page_count` 等于 PDF 总页数；页数大于 0。

扫描件检测：文档总文本字符数小于 `PDF_MIN_TEXT_CHARS_PER_DOC` 时，无论页数多少都解析失败，`documents.err` 与 `jobs.err` 只写机器码 `ocr_required`；中文提示 `可能是扫描件，需 OCR（本期不支持）` 由错误码表提供。解析超时写 `parse_timeout`，其他解析失败写 `parse_failed`，均不得把中文消息拼入 `err`。解析成功但切片后仍为 0 条时，文档置为 `failed`，错误码 `empty_text`。

### 8.3 DOCX

- 段落和表格按文档顺序读取。
- `style.name` 包含 `Heading` 的段落视为标题。
- 表格转为 Markdown 表格。
- 页码统一为 1，`section` 由标题层级维护。
- `documents.page_count=1`。

### 8.4 XLSX 与 CSV

- 每个工作表单独处理，首个非空行为表头。
- 每行转为 Markdown 行，空单元格保留。
- `page_no=1`，`section` 为工作表名；CSV 的 `section` 为空。
- 超过 `TABLE_CHUNK_MAX_CHARS` 时按完整行组切分。
- XLSX 和 CSV 的 `documents.page_count=1`；XLSX 不按工作表数计算页数。

### 8.5 PPTX、TXT、MD

- PPTX：一页幻灯片对应一个 `page_no`，按形状读取文本框；`documents.page_count` 等于幻灯片数。
- TXT：页码 1，`documents.page_count=1`；保持原始换行。
- MD：按 ATX 标题维护 `section`；表格保持原结构；页码 1，`documents.page_count=1`。

### 8.6 切片

1. 先按标题形成结构块。
2. 块内按 `。！？\n` 聚合句子，目标长度在 `CHUNK_MIN_CHARS` 与 `CHUNK_MAX_CHARS` 之间。
3. 相邻块重叠 `CHUNK_OVERLAP_CHARS`，重叠点必须位于句子边界。
4. 表格整块保留；不超过 `CHUNK_MAX_CHARS` 的表格可与同页同节的相邻文本聚合，使一条 chunk 同时包含正文和完整表格；超过 `CHUNK_MAX_CHARS` 的表格独立成块，超过 `TABLE_CHUNK_MAX_CHARS` 时按完整行组切分。
5. 每块写入 `page_no`、`section`、`char_start`、`char_end` 和 `tokens`。
6. `tokens` 为 `jieba.lcut_for_search(text)` 的词数。
7. 页码是 chunk 的硬边界，任何 chunk 不得跨页。同一页面内可将同节句子聚合到目标长度，但不得为了达到 `CHUNK_MIN_CHARS` 跨节合并。
8. 同一页同一节的最后一个结构块不足 `CHUNK_MIN_CHARS` 时独立成块，并在解析 meta 的 `warnings` 中记录 `short_chunk`；不得与下一页或下一节合并。
9. DOCX 可按 ADR-023 启用受限合并：同页、相邻且当前两段均小于 `CHUNK_MIN_CHARS`，合并后不超过 `CHUNK_MAX_CHARS`；合并 section 以 `；` 连接。PDF、XLSX、CSV、PPTX、TXT、MD 不得自动启用该规则。

写入顺序：

1. 在事务内删除该文档的旧 chunks 和对应 FTS 行。
2. 对每个草稿执行 `normalize_tokens(chunk.text)`；零 token 草稿跳过并计数，不得因单个纯标点块把可索引文档判为损坏。
3. 过滤后为 0 条时，将 document/job 置为 `failed`、错误码 `empty_text`，并返回内部结果 `{indexed_count: 0, skipped_count: n}`。
4. 对过滤后的草稿按原顺序从 `seq=1` 连续编号并插入 chunks。
5. 用 `" ".join(normalize_tokens(chunk.text))` 生成 `text_tokens`，再用 chunks 的 `rowid` 插入 `chunks_fts(text_tokens)`。
6. 过滤后至少 1 条时更新文档状态为 `ready`，并返回内部结果 `{indexed_count: n, skipped_count: m}`。

解析队列只在日志中记录文档 ID 和跳过数量，记录 `empty_text_chunk_skipped` 警告时不得写入正文；该规则不新增数据库迁移，也不改变检索排序、冻结语料或 AC-22 阈值。

### 8.7 场景识别

规则命中即加分，分数最高者胜：

- 文件名或工作区名含 `简历`、`JD`、`岗位`：`job`。
- 含 `论文`、`文献`、`综述`、`参考文献`：`study`。
- 含 `文案`、`品牌`、`脚本`、`选题`：`create`。
- 无命中：`study`。

平局按 `job > study > create` 顺序选择，保证结果确定。

### 8.8 BM25 检索

接口：

```python
def search(workspace_id: str, query: str, top_k: int) -> list[Chunk]: ...
```

步骤：

1. 当前问题与上一轮用户问题拼接为检索文本；工作区没有历史时只用当前问题。
2. 使用同一个 `normalize_tokens(text)` 处理索引和查询：`jieba.lcut_for_search`、读取 `STOPWORDS_FILE`、统一小写、按 `TOKEN_RULES_FILE` 归一化数字与连字符。`zh_stopwords.txt` 保存多字停用词；`token_rules.json` 的 `single_char_stopwords` 保存明确的单字虚词，禁止无差别删除所有单字 token。`GPT-4`、`gpt4` 和 `ＧＰＴ４` 必须得到同一 token。保留有检索意义的数字、页码、量词和实体词。归一化顺序固定为：Unicode NFKC、`casefold()`、压缩空白、把 `YYYY 年 M 月 D 日` 转换为零填充的 `YYYY-MM-DD`、删除拉丁字母与数字之间的 `-`；纯数字之间原有的 `-` 不删除。
3. 生成 FTS5 `OR` 查询，所有 token 都做引号转义。
4. 只连接同工作区、状态为 `ready` 的文档 chunks。
5. SQL：

```sql
SELECT chunks.*, chunks_fts.text_tokens AS token_text, bm25(chunks_fts) AS s
FROM chunks_fts
JOIN chunks ON chunks.rowid = chunks_fts.rowid
JOIN documents ON documents.id = chunks.document_id
WHERE chunks_fts MATCH ?
  AND chunks.workspace_id = ?
  AND documents.status = 'ready'
ORDER BY s
LIMIT ?;
```

6. 对 SQL 返回的每个 chunk 独立读取其 `token_text` 和 `section`，不得重新对原文分词，也不得把多个 chunk 的命中词合并。使用工作区级 `token_df` 计算：

```text
N = 当前工作区 ready chunks 数
idf(t) = ln((N + 1) / (df(t) + 1)) + 1
query_weight = Σ idf(t) for t in content_tokens(query)
matched_weight(chunk) =
  Σ idf(t) * SECTION_TITLE_IDF_WEIGHT  if t ∈ section_tokens(chunk)
  Σ idf(t)                              if t ∈ tokens(chunk) and t ∉ section_tokens(chunk)
hits(chunk) = |content_tokens(query) ∩ (tokens(chunk) ∪ section_tokens(chunk))|
coverage_idf(chunk) = matched_weight(chunk) / query_weight
```

7. 计算排序用归一化分：

```text
score_norm = 1                                  if max_s == min_s
score_norm = 1 - (s - min_s) / (max_s - min_s) otherwise
```

8. 只有一个结果或所有 `s` 相同都由上式的分差为 0 分支得到 `score_norm=1.0`；没有结果时 `coverage_idf=0`、`score_norm=0`。
9. 最终候选排序必须确定：先按 `coverage_idf` 降序，再按 `hits` 降序，再按 BM25 分升序，再按文档名 `casefold()` 后的 Unicode 升序，最后按页码升序。SQLite `bm25()` 返回负值且越小越相关；若替换为正值 BM25 实现，必须先取负再进入该排序键。禁止依赖数据库返回顺序或文件遍历顺序。

`STOPWORDS_FILE` 和 `TOKEN_RULES_FILE` 必须随源码提交，启动时校验存在且可解析；禁止运行时下载或依赖系统 locale。

候选引用默认按 BM25 排序。`best_coverage_chunk` 取 `coverage_idf` 最高的 chunk；同覆盖率时取 BM25 更靠前者。若 BM25 第一名满足门禁，则保持首位；否则把 `best_coverage_chunk` 提升为第一位。若 `best_coverage_chunk` 不在前 `PROMPT_TOP_N`，替换最后一个位置，确保通过门禁的证据进入 citation 和生成提示词。片段总字符不超过 `RAG_CONTEXT_MAX_CHARS`。

`retriever.vector()` 保留空实现并抛出 `NotImplementedError`，P0 不接入。

### 8.9 证据状态判定

```text
content_tokens(q) = normalize_tokens(q)
n = |content_tokens(q)|
required_hits = min(RAG_MIN_HITS, n)
best = argmax(coverage_idf(chunk)) over the actual top_k candidates
best_cov_idf = coverage_idf(best)
best_hits = hits(best)

if n == 0:
    state = none
elif best_cov_idf >= RAG_COVERAGE_IDF_MIN and best_hits >= required_hits:
    state = kb
elif web == true and websearch.available:
    state = web
else:
    state = none
```

IDF 覆盖率必须逐 chunk 独立计算，`df` 和 `N` 只取当前工作区的 ready chunks，不得跨 chunk 合并命中词。P0 默认 `SECTION_TITLE_IDF_WEIGHT=1.0` 时 `coverage_idf ∈ [0,1]`；若后续启用大于 1 的标题权重，值域上限相应为 `SECTION_TITLE_IDF_WEIGHT`。报告保留三位小数，门禁只与常量比较，不向用户展示为百分制。`hits` 有意包含仅命中 `section` 的词，但同一 token 只计一次；因此两个仅出现在标题中的词即可满足 `RAG_MIN_HITS=2`，这是 P0 已知行为。`score_norm` 只用于结果排序和 `citation.score` 展示，不参与 `kb/none` 判定。工作区没有任何 `ready` 文档或查询内容词为 0 时直接进入 `none`。是否配置生成模型不参与状态判定。

### 8.10 生成上下文

- 同一工作区保留线性消息历史。
- 生成提示词包含最近 `HISTORY_ROUNDS` 轮 user/assistant 消息，但不把历史引用当作本轮引用。
- 当前检索证据和本轮引用优先于历史内容。
- 生成提示词不得包含其他租户、其他工作区或未就绪文档的内容。
- 所有模型请求设置 `LLM_TIMEOUT_SECONDS` 总超时；不得无限重试。

---

## 9. 提示、技能与界面

### 9.1 模板

| scenario | persona | format_rules |
|---|---|---|
| `study` | 严谨、术语准确、先结论后依据 | 允许公式与表格；事实后标 `[n]` |
| `job` | 务实、可直接采用、动词开头 | 输出“原文 → 改写 → 改动理由” |
| `create` | 口语、有观点、不堆术语 | 先给 3 个切入角度，再成稿 |

三套模板共用同一骨架。风格记忆以 `用户偏好：{key: value, ...}` 追加到系统提示词末尾。

### 9.2 三态提示规则

- `kb`：使用前 `PROMPT_TOP_N` 个片段编号 `[1..n]`；每个事实句后标注引用；无依据不得断言。
- `web`：只引用网络来源；回答必须有“来源：网络”；不得生成知识库编号。
- `none`：第一句固定为 `未在知识库中找到相关内容。`；若继续输出内容，必须加前缀 `以下为推测，非文档依据：`。

### 9.3 风格记忆

用户消息命中 `太啰嗦`、`别用列表`、`更正式`、`口语一点`、`简短` 等意图时，生成 `{key,value}`：

| 用户表达 | key | value |
|---|---|---|
| 更正式 | `tone` | `formal` |
| 口语一点 | `tone` | `casual` |
| 简短/太啰嗦 | `length` | `brief` |
| 别用列表 | `format` | `no_list` |

同 key 覆盖旧值。偏好只影响后续轮次，不修改历史消息。

### 9.4 固定技能

| 技能 | 触发 | P0 行为 |
|---|---|---|
| 联网搜索 | `state=web` 或用户显式要求 | 使用 Serper/Tavily 兼容接口；无 key 视为不可用 |
| 网页正文 | 问题含 HTTP(S) 链接 | 抓取公开网页，去 script/style 后按段落提取 |
| 表格上下文 | 命中 XLSX/CSV 文档或用户明确点名表格文件 | 注入对应 Markdown 表格片段 |
| 计算器 | 含可解析算式 | AST 白名单求值，不使用 `eval` |

网络访问必须拒绝 `localhost`、回环地址、私有网段和非 HTTP(S) URL；每次重定向后重新校验。网页抓取超时 `WEB_TIMEOUT_SECONDS`，重定向不超过 `WEB_MAX_REDIRECTS`。

### 9.5 界面

单页三栏布局：

| 区域 | 内容 |
|---|---|
| 左侧 | 工作区、文档列表、上传状态、新建工作区 |
| 中央 | 对话历史、状态标识、流式正文、引用芯片、输入框 |
| 右侧 | 文件名、页码、章节、原文片段、摘要与分享入口 |

交互规则：

- `kb` 为绿色，`web` 为蓝色，`none` 为灰色。
- 引用芯片点击后滚动到对应片段并高亮 `char_start`。
- 上传使用轮询更新状态，不引入 WebSocket。
- 未配置生成通道时仍完整展示检索结果。
- 所有用户可见中文取自 `web/i18n/zh.json`；`en.json` 保持合法空壳。
- 用户内容一律使用 `textContent` 或安全转义写入，禁止拼接到 `innerHTML`。
- 支持键盘提交、可见焦点和基础语义标签；不实现暗色主题。
- 首页页脚提供“开源许可”入口；许可页使用语义化表格，移动窄屏允许横向滚动，所有链接有可读文本。

---

## 10. 安全、隐私、可观测性与许可

### 10.1 数据与认证

- JWT 使用 HS256，必须校验签名、过期时间和用户状态。
- API Token 由 32 字节随机值生成，明文只返回一次，数据库只存 SHA-256。
- API Token 只能访问绑定工作区。
- 所有 SQL 使用参数绑定。
- 密码哈希和 API Token 哈希使用 `hmac.compare_digest` 比较。
- 上传文件不使用客户端文件名拼接磁盘路径。
- 日志不得记录密码、JWT、API Token、模型 key、完整文档正文或完整提示词。
- 私网 URL、`file://`、`data:` 和其他非 HTTP(S) 协议不得被抓取。

### 10.2 分享

- 分享默认关闭，由用户显式创建。
- slug 至少 128 bit 随机熵，不可枚举。
- 过期或禁用后，公开信息接口和问答接口立即失效。
- 公开页不展示原文件下载和文件系统路径。
- iframe 响应设置 CSP `frame-ancestors *`、`default-src 'self'`，且不使用会阻止嵌入的 `X-Frame-Options`。

### 10.2.1 公开与外部接口限流

- 使用单进程内存滑动窗口计数，由锁保护；不新增 Redis 或其他服务。
- 每个分享 slug 每 `RATE_WINDOW_SECONDS` 最多 `RATE_SHARE_PER_WINDOW` 次。
- 每个 API Token 每窗口最多 `RATE_API_TOKEN_PER_WINDOW` 次。
- 每个非回环来源 IP 每窗口最多 `RATE_IP_PER_WINDOW` 次；`127.0.0.1` 和 `::1` 豁免 per-IP 计数。
- 来源 IP 只取 `request.client.host`，不信任 `X-Forwarded-For`。
- 超限返回 429 `rate_limited`，不得继续调用模型或联网服务。
- 该限流与付费 quota 插口独立；不得用固定返回 True 的 quota 中间件替代安全限流。

### 10.3 日志与用量

- 路径：`app/data/logs/app.log`。
- 行格式：`ts LEVEL module msg`。
- 任务日志包含 `job_id`、`doc_id`、阶段、耗时和错误码。
- `record_usage` 在解析、生成、联网和计算后各写一条事件；P0 不拦截。
- 用量事件只记录动作、单位、来源和估算成本，不记录内容正文。

### 10.4 许可控制门

采用“复用优先、核心自持”的依赖策略。通用能力尽量使用成熟开源项目；循文自己维护产品模型、证据契约和用户流程。

自动允许：

- MIT、BSD-2-Clause、BSD-3-Clause、Apache-2.0、ISC、Unlicense、CC0、PSF。

需要书面评审后允许：

- MPL-2.0、EPL-2.0、LGPL，以及带附加条款或双重许可的组件。

禁止：

- AGPL、GPL、SSPL、BUSL、Commons Clause、非商业许可、未知许可或无法追溯来源的代码。

每次新增依赖必须记录：

1. 为什么现有项目无法满足需求。
2. 包名、锁定版本、SPDX 许可和来源 URL。
3. 维护活跃度、漏洞记录和传递依赖。
4. 是否修改源码及其通知义务。
5. 替换成本和退出路径。

自研核心边界：

- 循文自行维护 tenant/workspace 隔离、三态证据判定、citation 事件契约、引用编号规则、BM25 编排、模板和风格映射、分享边界以及三栏界面。
- 第三方组件只承担基础设施或成熟通用能力，不以其产品流程替代循文核心流程。
- 不得复制第三方项目的品牌、页面文案、示例角色或独特交互来充当循文产品设计。
- AAS 技能仅作为开发方法参考，不进入运行时依赖，也不覆盖本基准。

许可清单与页面：

- `requirements.lock.txt` 是实际安装版本的唯一来源。
- 发布流程使用 `pip-licenses` 生成原始许可数据，使用 `pip-audit` 检查已知漏洞。
- `web/vendor/manifest.json` 记录 vendored 前端资产的名称、版本、许可、来源和文件摘要。
- `tools/build_licenses.py` 合并锁定环境与 vendored manifest，生成 `web/licenses.json` 和 `THIRD_PARTY_NOTICES.md`；三者必须一致。
- `OPC_PROJECT_SOURCE_URL` 必须是可访问的 HTTP(S) 地址；为空时构建脚本拒绝生成发布版许可页。
- `/licenses` 页面展示项目 Apache-2.0 许可、源码地址、组件名、版本、SPDX 许可、来源、修改状态和必要通知。
- 许可页不得用“第三方组件作者为循文背书”之类措辞。
- `TRADEMARKS.md` 说明 Apache-2.0 不授予循文名称、标识、视觉身份或官方关联认证。
- 发布包必须包含项目 `LICENSE`、`NOTICE`、`THIRD_PARTY_NOTICES.md`、`TRADEMARKS.md`，以及各组件要求的许可原文。
- 依赖锁定后按 ADR-001、ADR-007、ADR-008、ADR-009 和 ADR-010 扫描许可、名称和版本。

### 10.5 付费接口预留

只保留接口点，不实现收费：

- 表：`feature_flags`、`quotas`、`usage_events`、`redemption_codes`、`tenants.plan`。
- 默认 flag `enabled=1`，quota 表示无限。
- `flags.require_flag(key, user)` 默认返回 True；关闭时抛 403 `feature_disabled`。
- `flags.record_usage(...)` 只记录，不拦截。
- 日额度中间件固定返回 True。
- `/api/billing/*` 不创建；只在 `routers/__init__.py` 留 `# BILLING-HOOK`。
- UI 不渲染升级按钮。
- `watermark=false`；分支写好但默认关闭。

受控 key：`web_search`、`hierarchy_summary`、`vision`、`connectors_foreign`、`embed_slot`、`export`。

---

## 11. 验收

验收必须能在固定测试数据和干净虚拟环境中重复执行。测试不得依赖公网模型；需要模型的用例使用本地假服务器。

### 11.1 认证、租户与删除

**AC-01 注册登录**

- 两个账号使用同一邮箱注册，第二次返回 409 `email_exists`。
- 正确密码登录返回 JWT；错误密码返回 401 `invalid_credentials`。
- 使用 JWT 调用 `/api/auth/me` 返回正确 tenant/user。

**AC-02 租户隔离**

- A 的 JWT 访问 B 的 workspace、document、job、summary、share 和 token，全部返回 404 或 403。
- 响应不得包含 B 的任何文件名、正文或额外元数据。

**AC-03 工作区**

- 创建、列出、删除工作区均成功。
- 缺省 scenario 符合第 8.7 节。
- 传入 `work` 或未知 scenario 返回 422。

**AC-19 无孤儿数据**

- 删除含文档、切片、消息、引用、摘要、分享和 API Token 的工作区。
- 直接查询相关表，均不存在该 workspace 的数据。

### 11.2 解析、切片与检索

**AC-04 多格式解析**

- 上传 PDF、DOCX、XLSX、CSV、PPTX、TXT、MD 各一份。
- 所有任务在 `PARSE_TIMEOUT_SECONDS + 10` 秒内进入 `ready` 或 `failed`，不得永久停留。
- ready 文档满足 `page_count>0`、chunks 不变量和 UTF-8 输出。
- 含纯标点或纯表情页/结构块的 PPTX 与有效内容共存时仍进入 `ready`；零 token 草稿被跳过且 `seq` 连续，解析 meta 记录 `empty_text_chunk_skipped`。
- 全为纯标点的可解析 TXT 进入 `failed`，错误码为 `empty_text`，且不产生 chunks、FTS 或 `token_df` 行。

**AC-05 页码与引用**

- 使用一份内容只在第 7 页出现的固定 PDF。
- 提出对应问题，首个 citation 的 `page` 为 7。
- citation 的 `chunk_id` 可查询完整原文，返回的 `char_start`、`char_end` 与 quote 可定位到同一 chunk。
- 关键词门禁读取完整 `chunks.text`，不读取截断后的 quote。

**AC-06 扫描件边界**

- 上传无文本层且多页的 PDF，以及一份无文本层的单页 PDF。
- 文档状态为 `failed`，`err` 为 `ocr_required`，前端由错误码表展示“需 OCR”，不生成 chunks。
- 上传一份可解析但切片后为 0 条的 fixture，文档状态为 `failed`，错误码为 `empty_text`。

**AC-20 解析进程与中断恢复**

- 同时上传两个文档，任何时刻最多一个解析子进程。
- 超过 `PARSE_TIMEOUT_SECONDS` 的 fixture 被终止并标记 `failed`。
- 模拟应用重启后，非终态 job 变为 `failed`，错误码 `job_interrupted`。

### 11.3 对话与降级

**AC-07 无答案**

- 提出知识库完全没有的问题，`web=false`。
- 首事件为 `state=none`。
- 正文第一句包含 `未在知识库中找到相关内容。`

**AC-08 无模型但仍可溯源**

- 使用存在第 7 页证据的问题，禁用生成通道。
- 首事件为 `state=kb`。
- citation 正常发送，正文包含 `未配置生成通道，以下为检索到的原文片段`。

**AC-09 SSE 契约**

- `state` 是首事件。
- 所有 citation 先于第一个 delta。
- done 的 state 与 state 事件一致。
- 输入包含不存在的 `[99]`，输出中该标记被剥离。
- 网络事件与知识库事件不在同一回答混用。

### 11.4 场景能力

**AC-10 模板差异**

- 同一问题分别在 study、job、create 工作区执行。
- 使用假模型服务器记录提示词，三者的 persona 或 format_rules 必须不同。

**AC-11 风格记忆**

- 用户说“更正式一点”，下一轮提示词包含对应偏好。
- GET style 可查看；清空后下一轮不再包含该偏好。

**AC-12 摘要**

- ready 文档可生成摘要并查询。
- PUT 修改后 `edited=1`，GET 返回人工文本。
- 无生成通道时摘要为 failed，错误码为 `provider_unavailable`。

**AC-13 四个技能**

- 关闭 web flag 时显式联网请求返回 403。
- 网页抓取拒绝 localhost 和私网地址。
- XLSX/CSV 问题可注入 Markdown 表格片段。
- 计算器返回正确结果，并拒绝属性访问、导入、函数注入和非白名单节点。

### 11.5 分享与外部接口

**AC-14 分享**

- 创建 1 天、7 天有效分享，URL 可匿名访问。
- 公开页可提问，只返回回答与证据，不返回文件列表或下载。
- 过期或禁用后返回 404 `share_not_found`。
- `/embed/{slug}` 可被 iframe 加载且不带身份凭据。
- 公开问答传入 `web=true` 时服务端仍强制不联网。
- 同一 slug 在窗口内超过 `RATE_SHARE_PER_WINDOW` 次后返回 429 `rate_limited`。
- 从回环地址向不同 slug 发起 40 次请求且每个 slug 未超自身额度时，不触发 per-IP 429；同一 slug 第 21 次请求触发 429。

**AC-15 OpenAI 兼容端点**

- 无 API Token 返回 401。
- 有效 Token 只检索其绑定工作区。
- 删除 Token 后立即失效。
- 响应包含标准 `id`、`object`、`created`、`model`、`choices`、`usage` 字段。
- 同一 Token 在窗口内超过 `RATE_API_TOKEN_PER_WINDOW` 次后返回 429 `rate_limited`。

**AC-16 中文国际化**

- 扫描前端 JavaScript 和 HTML，除 i18n 加载逻辑外不存在中文用户文案硬编码。
- 切换 `zh.json` 中一个测试 key 的文案，页面显示随之变化。

### 11.6 发布与质量

**AC-17 能力开关**

- 将 `web_search.enabled` 设为 0。
- 前端联网入口消失。
- 带 `web=true` 的聊天请求返回 403 `feature_disabled`。

**AC-18 依赖与许可**

- 干净环境安装 `requirements.txt` 成功。
- 依赖清单和安装产物不含 PyMuPDF、mupdf 或其他 AGPL/GPL 运行时库。
- `pip-audit` 无未处理的高危或严重漏洞；例外必须记录原因和期限。
- `THIRD_PARTY_NOTICES.md` 包含 pdfplumber、pypdfium2、PDFium 及实际依赖许可，并与 `licenses.json` 一致。
- 项目 LICENSE 为 Apache-2.0。

**AC-21 开源许可页**

- 未登录访问 `/licenses` 和 `/licenses.json` 成功。
- 页面可从首页页脚进入，键盘可操作，无 WCAG 严重问题。
- 页面显示的项目源码地址是有效 HTTP(S) URL。
- 页面显示的 Python 组件与 `requirements.lock.txt` 一致，vendored 前端资产与 `web/vendor/manifest.json` 一致。
- 页面包含项目 Apache-2.0、源码地址、每个组件的许可和来源，以及必要的修改或 NOTICE 说明。
- 页面明确说明 Apache-2.0 不授予循文名称、标识或官方关联认证。

### 11.7 检索评测

**AC-22 阈值校准与检索质量**

- `evaluation/corpus/` 在 M0 冻结：study、job、create 各 3–5 份实际演示文档，`evaluation/corpus.sha256` 记录每个文件摘要，`evaluation/freeze.md` 记录场景目录和文件清单。study 的 PDF 至少 10 页，job 和 create 的 PDF 各至少 8 页；每页至少 400 个非空白字符。每份 DOCX 至少 1200 个非空白字符；XLSX 和 CSV 各至少 15 个非空数据行。
- `evaluation/cases.json` 固定包含 45 题：study、job、create 各 15 题，每个场景含 5 道知识库无答案题。
- 每个场景的无答案题中至少 3 道为强负样本：问题至少包含 2 个已出现在该场景语料中的内容 token，同时至少一个决定答案的年份、对象、条件、资格、渠道或章节事实缺失。无答案题使用 `negative_strength` 记录 `strong` 或 `weak`。
- M0 用页面文本作为 chunk 前的 IDF 覆盖代理；页面级 `best_cov_idf >= 0.20` 的负样本记为 `strong`，`< 0.20` 记为 `weak`，并覆盖手工标签。M1/M2 仍需报告实际 chunk 覆盖率，不能把页面代理替代最终门禁。
- 每个场景至少 1 道同文档跨页题，不得全部由跨文档题代替；每道可回答题的每个 `expected_target` 页面至少出现 1 个 `acceptable_keywords`。同一关键词出现在单份多页 PDF 的 4 页及以上时，必须替换或在 `freeze.md` 说明理由。
- 45 题必须在开始 M1 实现前完成人工审核和冻结；`evaluation/cases.sha256` 记录文件摘要，`evaluation/freeze.md` 记录审核人、日期、语料版本和冻结结论。
- 每题记录 `id`、`scenario`、`question`、`answerable`、`expected_targets`、`acceptable_keywords`；无答案题额外记录 `negative_strength`。`expected_targets` 是 `[{doc, page}]` 数组，`doc` 必须等于该场景冻结语料中的 `documents.filename`。
- `precheck.json` 从 `cases.json` 选取 12 题，保留完整字段。三个场景各 4 题，每场景至少 1 道直接事实题和 1 道来自 XLSX 或 CSV 的表格题。
- 对可回答题，至少一个 `(citation.doc, citation.page)` 命中 `expected_targets` 中的 `(doc, page)`，且位于前 `PROMPT_TOP_N` 个 citation 中，才记为检索命中。
- 对无答案题，`state` 必须为 `none`。
- citation 的文档名和页码必须同时属于该题的 `expected_targets`。
- `acceptable_keywords` 的门禁基于 citation 对应 chunk 的完整 `text`，至少包含一个关键词即通过；不得用截断后的 `quote` 代替 chunk 全文判定。
- 自动生成 `evaluation/report.md`，包含每题 `content_tokens`、`best_hits`、`best_cov_idf`、state、`expected_targets`、实际 citation、`quote_has_keyword`、`chunk_has_keyword`、目标文档页是否命中、内部 first candidate 与实际交付的 first citation 是否分别命中 `expected_targets`、三场景混淆矩阵、命中率、引用正确率和失败原因。
- `quote_has_keyword` 只作观测，不参与 AC-22 门禁；`chunk_has_keyword` 才参与门禁。
- 报告记录 `STOPWORDS_FILE`、`TOKEN_RULES_FILE` 和 `jieba` 版本的 SHA-256 或锁定版本，确保不同机器结果可比。
- 报告列出所有无答案题的最佳覆盖率分布，并计算 `p95`（线性插值）。
- 初始 `RAG_COVERAGE_IDF_MIN=0.40`；评测至少对比 `0.35`、`0.40`、`0.45`，并同时满足检索命中率、无答案 `none` 准确率和引用页码门限后回填。
- `RAG_MIN_HITS` 初始值为 2；评测至少对比 1、2、3 三个候选值，结合短查询规则和 45 题结果选定并回填报告。
- 报告单列同义改写导致的 false negative，作为 P0 已知代价；P1 才允许用向量检索或查询扩展弥补。
- 发布门要求：检索命中率不低于 90%，无答案 `none` 准确率 100%，引用页码正确率不低于 95%，整体 state 准确率不低于 93%。
- “引用页码正确率”自 M2 起使用 `first_delivered_hit`：仅当 `state == "kb"` 且实际首条 citation 命中任一 `expected_targets` 才计数，分母固定为全部 30 道可答题。`first_target_hit` 保留内部候选观测，KB-only 比例也不得替代门禁；M1 历史报告不回溯重算。M1 预评测只报告该观测，不作门禁。
- 精确 12 题预检应用 M1 三项门禁；无过滤的 45 题运行应用 M2 五项门禁，两者都在报告中写 `Gate applies:true` 和实际 `Gate passed`。其他子集写 `Gate applies:false` 并明确只作观测。命令行按 `first_delivered_accuracy`、`first_candidate_accuracy`、`kb_first_citation_accuracy` 的顺序输出，其中 candidate 值仅为内部观测。进程退出码固定为：通过或子集观测 `0`、门禁失败 `1`、输入错误 `2`；门禁失败也必须先写完整报告。
- M2 实测交付引用正确率为 `28/30 = 93.3%`，未达到 95%。产品负责人批准将其登记为已知偏差并继续 M3，但 M2 不得标为门禁通过，G3 和 P0 发布仍必须满足 AC-22。
- 冻结记录必须同时登记页面代理与 chunk 级近似结果；页面代理值不得替代 M2 的真实 chunk 重校准。单文档工作区结果作为风险观测保留。
- 无答案 100% 是硬门。若按上面的阈值公式无法达到 90% 命中率，评测必须失败并触发 `CHG`；不得由脚本自动降低门限或删除题目。
- 经产品负责人明确批准的 `CHG` 才可把命中率临时降为 85%。被判定为 `low_discrimination` 的题目仍保留在 `evaluation/cases.json`，在报告中单列，不得静默消失。
- 修改 `RAG_COVERAGE_IDF_MIN`、`SECTION_TITLE_IDF_WEIGHT`、`token_df` 维护、分词停用词或检索 SQL 后必须重跑 AC-22，并提交新的报告。
- 冻结后修改语料、题目、`expected_targets` 或关键词必须使用 `CHG`；全量报告必须明确记录变更前后的摘要。
- `tools/run_eval.py` 支持无参全量运行、`--ids <id,...>` 和 `--scenario <study|job|create>`；子集运行必须在报告中标记，不可作为 G3 或发布依据。

---

## 12. 风险与应对

| 编号 | 风险 | 影响 | 应对 |
|---|---|---|---|
| RISK-01 | pdfplumber 对复杂合并表格仍可能漏识别 | 表格结构丢失 | 表格无效时降级文本并记录 `table_fallback`；固定 fixture 回归 |
| RISK-02 | BM25 对同义表达召回有限 | 应有答案时未命中 | 用固定评测集校准阈值；向量检索留二期 |
| RISK-03 | 单进程资源有限 | 大文件拖慢交互 | 解析子进程串行、超时、明确状态 |
| RISK-04 | 模型编造引用 | 破坏可信度 | 先发引用、限定编号、服务端剥离越界标记 |
| RISK-05 | PDFium 非线程安全 | 并发解析崩溃或数据损坏 | 独立子进程，进程内串行 |
| RISK-06 | 分享或密钥泄露 | 私人资料外泄 | 随机 slug、有效期、只读边界、密钥不入日志 |
| RISK-07 | 依赖许可污染 | 无法按 Apache-2.0 发布 | 依赖准入和 AC-18 发布门 |
| RISK-08 | Windows 文件锁 | 删除或读取失败 | flush/close、有限重试、明确错误 |
| RISK-09 | 复用组件导致产品同质化或许可义务遗漏 | 失去主体性或无法发布 | 核心边界自持；许可清单自动生成并通过 AC-18、AC-21 |
| RISK-10 | 弱 BM25 匹配被误判为知识库命中 | 错误断言和引用 | 绝对覆盖率门禁、停用词、AC-22 固定评测集 |
| RISK-11 | 覆盖只认原词，同义改写被判 none；语料外 token 获得最大 IDF，在单文档工作区可能吞掉大量查询权重 | 牺牲部分召回并放大换词影响 | P0 接受并把 false negative 写入 AC-22 报告；M2 分层报告单文档风险，P1 用向量检索或查询扩展改进 |
| RISK-12 | 到后期才发现覆盖率分布重叠，无法达到 AC-22 | 最后阶段被迫改规格 | M1 用 M0 冻结的 12 题预评测；重叠时提前改切片和归一化 |
| RISK-13 | 评测语料被替换或题目指向不存在的文档 | 评测结果不可复现或错文档引用假通过 | M0 冻结 `corpus.sha256`、题集摘要和预评测清单；校验 `expected_targets` |
| RISK-14 | 用截断 `quote` 判断关键词导致 AC-22 假失败 | 误调阈值和切片 | 门禁只检查 chunk 全文；`quote_has_keyword` 仅观测 |
| RISK-15 | IDF 阈值对工作区文档构成敏感，单文档工作区的覆盖窗口可能显著收窄 | 同一阈值下召回率随工作区规模变化 | P0 阈值只在冻结的三文档评测工作区校准；M2 增加单文档/多文档分层报告，用户文档说明不承诺同一召回率 |

---

## 13. 完成定义

P0 只有在以下条件全部成立时才算完成：

1. AC-01 至 AC-22 全部通过。
2. 依赖、许可、第三方声明和公开许可页通过 AC-18、AC-21。
3. `evaluation/report.md` 达到 AC-22 门限，并随项目提交。
4. 两份 Word 中原有产品承诺已在新基准中有对应要求，且不存在冲突。
5. `README.md` 能让新环境按步骤启动并跑通演示场景。
6. 日志中无密钥、密码、Token、完整文档正文。
7. 在 Windows 10 或 11 上完成一次从空数据目录到分享演示的端到端演练。

---

## 附录 A：创意材料吸收对照

本表只说明两份独立 Word 文档中的有效内容被吸收到哪里，不形成第二份规格。

| 创意材料中的内容 | 新基准位置 |
|---|---|
| “循文”名称、产品类别、首发市场 | 1.1、1.5 |
| 目标用户和典型任务 | 1.3 |
| “回程式回答”和证据链概念 | 1.2、1.4 |
| 文件搜索、通用聊天、企业知识库的差异 | 1.6 |
| 三态反馈和先引用后正文 | 3.2、6.5、9.2 |
| 三栏界面和一次点击核验 | 9.5 |
| 三套场景模板与工作区风格记忆 | FR-07、FR-08、9.1、9.3 |
| 首版范围和明确不做 | 2.1–2.3 |
| Apache-2.0、README、LICENSE、示例配置和许可说明 | 2.4、10.4 |
| 开源状态必须可核实，不能只做口号 | FR-14、10.4、AC-21 |
| 第 7 页、无答案、无模型、租户隔离等演示结果 | 11 |
| 扫描件、BM25、单进程、密钥等风险 | 12 |

## 附录 B：术语

| 术语 | 含义 |
|---|---|
| 工作区 | 独立知识库，以及一套场景、参数和风格偏好 |
| 片段（chunk） | 可检索、可引用、可定位到页码和章节的最小文本单元 |
| 引用（citation） | 从回答编号回到文档名、页码、章节和原文片段的证据入口 |
| 证据状态 | `kb`、`web`、`none`，描述本轮回答依靠什么证据来源 |
| 生成通道 | 通过 OpenAI 兼容接口组织答案的可选模型服务 |
| API Token | 绑定单个工作区、供 OpenAI 兼容端点使用的独立凭据 |
| 分享口令（slug） | 访问公开只读问答页的不可枚举随机标识 |
