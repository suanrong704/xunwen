# M1 Retrieval Evaluation

**Generated at:** 2026-12-01T10:51:58Z
**Subset:** false
**Gate:** false
**Threshold:** `RAG_COVERAGE_IDF_MIN=0.4`
**Minimum hits:** `RAG_MIN_HITS=2`

## Inputs

- `cases.json`: `add71aa8f2bd1af8c2026788de95592f1be684505a00ede356b87fd177d944c7`
- `precheck.json`: `f60eb6f72100358bdf3834f1511f06bccf0b8b19d53eaea90422bc1326219b84`
- `STOPWORDS_FILE`: `99c79ab549d93f93531215f09182da78fc463014ad49000c52efa95f3dfbdd7d`
- `TOKEN_RULES_FILE`: `6219883d7cfc644c40b0df933e9aa9333ac677226dcb7491a16ab05114ac715a`
- `jieba`: `0.42.1`

## Summary

| Metric | Value |
|---|---:|
| Questions | 45 |
| Answerable / negative | 30 / 15 |
| Answer hit rate | 0.933 |
| Negative `none` rate | 1.000 |
| Overall state accuracy | 0.956 |
| First citation target accuracy | 0.933 |
| Answer minimum / negative maximum | 0.263 / 0.391 |
| Negative p95 coverage | 0.356 |

First citation target accuracy is observational in M1 and is not a precheck gate.

## Threshold And Hit Grid

| Threshold | Min hits | Answer hit rate | Negative none rate | State accuracy |
|---:|---:|---:|---:|---:|
| 0.35 | 1 | 0.933 | 0.933 | 0.933 |
| 0.35 | 2 | 0.933 | 0.933 | 0.933 |
| 0.35 | 3 | 0.933 | 0.933 | 0.933 |
| 0.40 | 1 | 0.933 | 1.000 | 0.956 |
| 0.40 | 2 | 0.933 | 1.000 | 0.956 |
| 0.40 | 3 | 0.933 | 1.000 | 0.956 |
| 0.45 | 1 | 0.900 | 1.000 | 0.933 |
| 0.45 | 2 | 0.900 | 1.000 | 0.933 |
| 0.45 | 3 | 0.900 | 1.000 | 0.933 |

## Confusion Matrix

| Expected scenario | study | job | create | none |
|---|---:|---:|---:|---:|
| study | 10 | 0 | 0 | 0 |
| job | 0 | 10 | 0 | 0 |
| create | 0 | 0 | 10 | 0 |

## Results

| ID | Scenario | Question | State | Best cov IDF | Hits | First citation | Expected targets | First citation target | Top-N target | Quote keyword | Chunk keyword | Content tokens | Result | Reason |
|---|---|---|---|---:|---:|---|---|---|---|---|---|---|---|---|
| study-01 | study | 实验报告占课程总成绩的多少比例？ | kb | 0.596 | 7 | 课程大纲.pdf p3 | 课程大纲.pdf p3 | yes | yes | no | yes | 实验 报告 实验报告 占 课程 总成 成绩 总成绩 多少 比例 | PASS | ok |
| study-02 | study | 课程要求正文使用哪种作者年份引文格式？ | kb | 0.573 | 6 | 课程大纲.pdf p6 | 课程大纲.pdf p6 | yes | yes | yes | yes | 课程 要求 正文 哪 种 作者 年份 引文 格式 | PASS | ok |
| study-03 | study | 定量分析需要报告哪些内容？ | kb | 0.728 | 5 | 课程大纲.pdf p8 | 课程大纲.pdf p8 | yes | yes | yes | yes | 定量 分析 量分析 定量分析 报告 哪些 内容 | PASS | ok |
| study-04 | study | “小组项目展示”环节中，展示时长和回答问题的时间分别怎么安排？ | kb | 0.490 | 7 | 课程大纲.pdf p9 | 课程大纲.pdf p9 | yes | yes | yes | yes | 小组 项目 展示 环节 展示 时长 回答 问题 时间 分别 怎么 安排 | PASS | ok |
| study-05 | study | 第三周课前需要阅读哪份案例材料？ | kb | 0.751 | 7 | 课程大纲.pdf p4 | 课程大纲.pdf p4 | yes | yes | no | yes | 第三 三周 第三周 课 前 阅读 哪份 案例 材料 | PASS | ok |
| study-06 | study | 同伴评审的权重与提交时间分别是什么？ | kb | 0.702 | 5 | 课程大纲.pdf p3 | 成绩构成.xlsx p1 | no | yes | yes | yes | 同伴 评审 权重 提交 时间 分别 什么 | PASS | ok |
| study-07 | study | 实验报告的评分权重和迟交处理规则分别是什么？ | kb | 0.697 | 7 | 课程大纲.pdf p3 | 课程大纲.pdf p3；课程大纲.pdf p7 | yes | yes | no | yes | 实验 报告 实验报告 评分 权重 迟交 处理 规则 分别 什么 | PASS | ok |
| study-08 | study | 讲义中的深度访谈样本量，与成绩表中的小组人数分别是多少？ | none | 0.263 | 4 | 课程大纲.pdf p3 | 研究方法讲义.docx p1；成绩构成.xlsx p1 | no | yes | no | yes | 讲义 深度 访谈 样本 样本量 成绩 成绩表 小组 人数 分别 多少 | FAIL | answer_state_none |
| study-09 | study | “学术诚信、材料保留与常见问题”中，访谈和问卷材料保留多久？ | kb | 0.840 | 9 | 课程大纲.pdf p10 | 课程大纲.pdf p10 | yes | yes | yes | yes | 学术 诚信 材料 保留 常见 问题 常见问题 访谈 问卷 材料 保留 多久 | PASS | ok |
| study-10 | study | 课程代码与授课周期分别是什么？ | kb | 0.702 | 4 | 课程大纲.pdf p1 | 课程大纲.pdf p1 | yes | yes | yes | yes | 课程 代码 授课 周期 分别 什么 | PASS | ok |
| study-11 | study | 2025 年秋季线上补考课程最终是否临时把实验报告权重调整为 35%？ | none | 0.277 | 6 | 成绩构成.xlsx p1 | — | no | no | no | no | 2025 年 秋季 线上 补考 课程 最终 是否 临时 实验 报告 实验报告 权重 调整 35% | PASS | ok |
| study-12 | study | 跨学院研究生能否以交流生身份跨班加入四人小组项目？ | none | 0.244 | 5 | 课程大纲.pdf p1 | — | no | no | no | no | 跨 学院 研究 研究生 能否 以 交流 生 身份 跨班 加入 四人 小组 项目 | PASS | ok |
| study-13 | study | 课程期末结课答辩若由校外专家主持，是否允许学生用十分钟口头展示替代五千字书面实验报告？ | none | 0.311 | 10 | 课程大纲.pdf p10 | — | no | no | no | no | 课程 期末 结课 答辩 若 由 校外 专家 主持 是否 允许 学生 用 十分 分钟 十分钟 口头 展示 替代 五千 字 书面 实验 报告 实验报告 | PASS | ok |
| study-14 | study | 课程是否提供 SPSS 正版软件授权？ | none | 0.216 | 2 | 课程大纲.pdf p1 | — | no | no | no | no | 课程 是否 spss 正版 软件 正版软件 授权 | PASS | ok |
| study-15 | study | 四人项目是否可以临时增加第五名成员？ | none | 0.149 | 2 | 课程大纲.pdf p9 | — | no | no | no | no | 四人 项目 是否 临时 增加 第五 五名 第五名 成员 | PASS | ok |
| job-01 | job | 岗位要求至少几年产品运营经验？ | kb | 0.584 | 5 | 产品运营岗位JD.pdf p3 | 产品运营岗位JD.pdf p3 | yes | yes | yes | yes | 岗位 要求 至少 几年 产品 运营 经验 | PASS | ok |
| job-02 | job | 面试流程包含哪几轮，第一轮是什么？ | kb | 0.665 | 6 | 产品运营岗位JD.pdf p5 | 产品运营岗位JD.pdf p5 | yes | yes | yes | yes | 面试 流程 哪 几轮 第一 一轮 第一轮 什么 | PASS | ok |
| job-03 | job | 岗位代码和工作地点分别是什么？ | kb | 0.611 | 4 | 产品运营岗位JD.pdf p1 | 产品运营岗位JD.pdf p1 | yes | yes | yes | yes | 岗位 代码 工作 地点 分别 什么 | PASS | ok |
| job-04 | job | “优先条件与申请说明”里列了哪些业务经历？ | kb | 0.560 | 5 | 产品运营岗位JD.pdf p8 | 产品运营岗位JD.pdf p8 | yes | yes | yes | yes | 优先 条件 申请 说明 里列 哪些 业务 经历 | PASS | ok |
| job-05 | job | 任职要求对工具使用提出了哪些标准？ | kb | 1.000 | 6 | 产品运营岗位JD.pdf p3 | 产品运营岗位JD.pdf p3 | yes | yes | yes | yes | 任职 要求 工具 提出 哪些 标准 | PASS | ok |
| job-06 | job | “技能矩阵”和“项目证据”两张表中，A/B 测试对应哪个项目？ | kb | 0.535 | 7 | 技能矩阵.xlsx p1 | 技能矩阵.xlsx p1 | yes | yes | yes | yes | 技能 矩阵 项目 证据 两张 表中 a b 测试 对应 哪个 项目 | PASS | ok |
| job-07 | job | JD 对数据分析和跨团队协作的要求，在面试中分别如何验证？ | kb | 0.612 | 9 | 产品运营岗位JD.pdf p5 | 产品运营岗位JD.pdf p3；产品运营岗位JD.pdf p5 | yes | yes | yes | yes | jd 数据 分析 数据分析 跨 团队 协作 要求 面试 分别 如何 验证 | PASS | ok |
| job-08 | job | 岗位要求多少年经验，候选人具备多少年？ | kb | 0.504 | 6 | 产品运营岗位JD.pdf p3 | 产品运营岗位JD.pdf p3；候选人简历.docx p1 | yes | yes | yes | yes | 岗位 要求 多少 年 经验 候选 选人 候选人 具备 多少 年 | PASS | ok |
| job-09 | job | 岗位代码 OPS-031 的“岗位目标”中，“核心目标”要求提升什么结果？ | kb | 0.766 | 7 | 产品运营岗位JD.pdf p1 | 产品运营岗位JD.pdf p1 | yes | yes | yes | yes | 岗位 代码 ops031 岗位 目标 核心 目标 要求 提升 什么 结果 | PASS | ok |
| job-10 | job | 招聘方最重视候选人的哪类证明？ | kb | 0.431 | 5 | 产品运营岗位JD.pdf p8 | 产品运营岗位JD.pdf p8 | yes | yes | yes | yes | 招聘 方 最 重视 候选 选人 候选人 哪类 证明 | PASS | ok |
| job-11 | job | 岗位是否要求硕士或博士学位？ | none | 0.296 | 3 | 产品运营岗位JD.pdf p3 | — | no | no | no | no | 岗位 是否 要求 硕士 博士 学位 博士学位 | PASS | ok |
| job-12 | job | 岗位工作地点在上海，是否每周允许两天居家远程办公并报销设备？ | none | 0.316 | 6 | 产品运营岗位JD.pdf p1 | — | no | no | no | no | 岗位 工作 地点 上海 是否 每周 允许 两天 居家 远程 办公 并 报销 设备 | PASS | ok |
| job-13 | job | 薪资结构中，试用转付费率每提升一个百分点，是否按季度销售目标发放现金提成、签字费或年终分红？ | none | 0.300 | 9 | 候选人简历.docx p1 | — | no | no | no | no | 薪资 结构 试用 转 付费 率 每 提升 百分 分点 百分点 是否 按 季度 销售 目标 发放 现金 提成 签字 费 年终 分红 | PASS | ok |
| job-14 | job | 候选人是否持有 PMP 证书？ | none | 0.391 | 4 | 产品运营岗位JD.pdf p3 | — | no | no | no | no | 候选 选人 候选人 是否 持有 pmp 证书 | PASS | ok |
| job-15 | job | 面试四轮中是否包含托福英语口语测试？ | none | 0.340 | 3 | 产品运营岗位JD.pdf p8 | — | no | no | no | no | 面试 四轮 是否 托福 英语 口语 英语口语 测试 | PASS | ok |
| create-01 | create | “目标读者与内容任务”中，时间有限的核心读者是谁？ | kb | 0.786 | 7 | 品牌内容指南.pdf p2 | 品牌内容指南.pdf p2 | yes | yes | yes | yes | 目标 读者 内容 任务 时间 有限 核心 读者 谁 | PASS | ok |
| create-02 | create | “语气与句子规则”对结论句长度怎么要求？ | kb | 0.592 | 5 | 品牌内容指南.pdf p3 | 品牌内容指南.pdf p3 | yes | yes | yes | yes | 语气 句子 规则 结论 句 长度 怎么 要求 | PASS | ok |
| create-03 | create | 夏日阅读计划希望读者每周建立几次、每次多长时间的阅读习惯？ | none | 0.328 | 6 | 内容策划案.docx p1 | 内容策划案.docx p1 | yes | yes | yes | yes | 夏日 阅读 计划 希望 读者 每周 建立 几次 每次 多长 时间 长时间 多长时间 阅读 习惯 | FAIL | answer_state_none |
| create-04 | create | 引用原始研究时需要提供哪些来源信息？ | kb | 0.621 | 5 | 品牌内容指南.pdf p6 | 品牌内容指南.pdf p6 | yes | yes | yes | yes | 引用 原始 研究 时 哪些 来源 信息 | PASS | ok |
| create-05 | create | 指南不推荐使用“专家都说”的主要原因是什么？ | kb | 0.584 | 5 | 品牌内容指南.pdf p4 | 品牌内容指南.pdf p4 | yes | yes | yes | yes | 指南 不 推荐 专家 都 说 原因 什么 | PASS | ok |
| create-06 | create | 选题清单里“三段式读书笔记”的截止日期和优先级是什么？ | kb | 0.833 | 12 | 选题清单.csv p1 | 选题清单.csv p1 | yes | yes | yes | yes | 选题 清单 里 三段 段式 三段式 读书 笔记 读书笔记 截止 日期 优先 优先级 什么 | PASS | ok |
| create-07 | create | 指南如何同时处理“专家都说”和原始来源引用？ | kb | 0.762 | 8 | 品牌内容指南.pdf p4 | 品牌内容指南.pdf p4；品牌内容指南.pdf p6 | yes | yes | yes | yes | 指南 如何 同时 处理 专家 都 说 原始 来源 引用 | PASS | ok |
| create-08 | create | 夏日阅读计划的公众号和知识库内容，分别建议多长篇幅？ | kb | 0.572 | 8 | 内容策划案.docx p1 | 内容策划案.docx p1；品牌内容指南.pdf p5 | yes | yes | yes | yes | 夏日 阅读 计划 公众 号 知识 知识库 内容 分别 建议 多长 篇幅 | PASS | ok |
| create-09 | create | 品牌希望读者建立什么习惯，方法应具备什么特征？ | kb | 0.579 | 7 | 品牌内容指南.pdf p1 | 品牌内容指南.pdf p1 | yes | yes | yes | yes | 品牌 希望 读者 建立 什么 习惯 方法 应 具备 什么 特征 | PASS | ok |
| create-10 | create | “发布检查与效果衡量”对标题和链接有什么要求？ | kb | 0.770 | 7 | 品牌内容指南.pdf p8 | 品牌内容指南.pdf p8 | yes | yes | yes | yes | 发布 检查 效果 衡量 标题 链接 有 什么 要求 | PASS | ok |
| create-11 | create | 品牌是否准备进入地铁等线下渠道？ | none | 0.296 | 3 | 品牌内容指南.pdf p4 | — | no | no | no | no | 品牌 是否 准备 进入 地铁 等 线下 渠道 | PASS | ok |
| create-12 | create | 品牌是否有繁体中文写作规范？ | none | 0.273 | 3 | 品牌内容指南.pdf p4 | — | no | no | no | no | 品牌 是否 有 繁体 中文 繁体中文 写作 规范 | PASS | ok |
| create-13 | create | 品牌短视频内容是否必须安排真人主持人出镜、固定机位，并统一使用品牌手势、片头、字幕样式和口播稿？ | none | 0.152 | 5 | 品牌内容指南.pdf p4 | — | no | no | no | no | 品牌 短 视频 内容 是否 必须 安排 真人 主持 主持人 出镜 固定 机位 并 统一 品牌 手势 片头 字幕 样式 口播 稿 | PASS | ok |
| create-14 | create | 2025 年冬季旧版阅读活动是否仍将模板下载目标设为 800 次，并纳入季度付费转化考核？ | none | 0.236 | 6 | 内容策划案.docx p1 | — | no | no | no | no | 2025 年 冬季 旧版 阅读 活动 是否 仍 模板 下载 目标 设 800 次 并 纳入 季度 付费 转化 考核 | PASS | ok |
| create-15 | create | 公众号是否在每周二、周四和周六各推送一次，并新增视频号联动、导语模板、封面尺寸、配色和邮件付费订阅入口？ | none | 0.191 | 7 | 选题清单.csv p1 | — | no | no | no | no | 公众 号 是否 每周 二 周四 周六 各 推送 一次 并 新增 视频 号 联动 导语 模板 封面 尺寸 配色 邮件 付费 订阅 入口 | PASS | ok |

## Notes

- Corpus Markdown length includes heading markers, blank separators, and table pipes; do not compare it directly with the frozen text character proxy.
- Text chunks are bounded by `CHUNK_MAX_CHARS`; tables use `TABLE_CHUNK_MAX_CHARS`.
- Full 45-case output is observational and must not be used as the M1 precheck gate.
