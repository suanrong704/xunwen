# M1 Precheck Gate

**Generated at:** 2026-12-05T05:59:56Z
**Subset:** true
**Gate applies:** true
**Gate passed:** true
**Gate mode:** M1 precheck gate
**Threshold:** `RAG_COVERAGE_IDF_MIN=0.4`
**Minimum hits:** `RAG_MIN_HITS=2`

## Inputs

- `cases.json`: `add71aa8f2bd1af8c2026788de95592f1be684505a00ede356b87fd177d944c7`
- `precheck.json`: `1841132db9b07fb161f54a15a849ae652d8b72446c048231b159012dab185c2a`
- `STOPWORDS_FILE`: `99c79ab549d93f93531215f09182da78fc463014ad49000c52efa95f3dfbdd7d`
- `TOKEN_RULES_FILE`: `6219883d7cfc644c40b0df933e9aa9333ac677226dcb7491a16ab05114ac715a`
- `jieba`: `0.42.1`

## Summary

| Metric | Value |
|---|---:|
| Questions | 12 |
| Answerable / negative | 8 / 4 |
| Answer hit rate | 1.000 |
| Negative `none` rate | 1.000 |
| Overall state accuracy | 1.000 |
| First delivered citation target | 0.875 |
| First citation target (internal candidate observation) | 0.875 |
| Delivered citations / all answerable | 7/8 |
| Internal candidate citations (observation) | 7/8 (0.875) |
| Knowledge-base-only citations (observation) | 7/8 (0.875) |
| Answer minimum / negative maximum | 0.524 / 0.286 |
| Negative p95 coverage | 0.285 |

The internal candidate observation can include a `none` result whose best candidate happens to match an expected target. Delivered citations require `state == kb` and retain all answerable questions in the denominator. The KB-only row is observational and never substitutes for the AC-22 gate.

## Threshold And Hit Grid

| Threshold | Min hits | Answer hit rate | Negative none rate | State accuracy |
|---:|---:|---:|---:|---:|
| 0.35 | 1 | 1.000 | 1.000 | 1.000 |
| 0.35 | 2 | 1.000 | 1.000 | 1.000 |
| 0.35 | 3 | 1.000 | 1.000 | 1.000 |
| 0.40 | 1 | 1.000 | 1.000 | 1.000 |
| 0.40 | 2 | 1.000 | 1.000 | 1.000 |
| 0.40 | 3 | 1.000 | 1.000 | 1.000 |
| 0.45 | 1 | 1.000 | 1.000 | 1.000 |
| 0.45 | 2 | 1.000 | 1.000 | 1.000 |
| 0.45 | 3 | 1.000 | 1.000 | 1.000 |

## Confusion Matrix

| Expected scenario | study | job | create | none |
|---|---:|---:|---:|---:|
| study | 2 | 0 | 0 | 0 |
| job | 0 | 3 | 0 | 0 |
| create | 0 | 0 | 3 | 0 |

## Results

| ID | Scenario | Question | State | Best cov IDF | Hits | First citation | Quote | Expected targets | Internal candidate target | First delivered target | Top-N target | Quote keyword | Chunk keyword | Content tokens | Result | Reason |
|---|---|---|---|---:|---:|---|---|---|---|---|---|---|---|---|---|
| study-01 | study | 实验报告占课程总成绩的多少比例？ | kb | 0.589 | 7 | 课程大纲.pdf p3 | ## 考核结构与评分规则  课程总成绩由五个部分组成，所有项目均使用百分制后再按权重汇总。课堂参与关注持续贡献，实验报  告关注方法与证据，小组项目关注协作和研究完整度，期末反思关注个人学习过程，同伴评审关注反馈  是否具体且可执行。  评分时先检查硬性条件：是否按期提交、是否包含必要附件、是否遵守引用规范。硬性条件不满足时，  教师会在反馈中记录扣分原因，学习者可在规定窗口内补交；补交不会抹去迟交记录，也不会改变原始  截止时间。  所有书面作业必须包含研究问题、资料来源、 | 课程大纲.pdf p3 | yes | yes | yes | no | yes | 实验 报告 实验报告 占 课程 总成 成绩 总成绩 多少 比例 | PASS | ok |
| study-06 | study | 同伴评审的权重与提交时间分别是什么？ | kb | 0.702 | 5 | 课程大纲.pdf p3 | ## 考核结构与评分规则  课程总成绩由五个部分组成，所有项目均使用百分制后再按权重汇总。课堂参与关注持续贡献，实验报  告关注方法与证据，小组项目关注协作和研究完整度，期末反思关注个人学习过程，同伴评审关注反馈  是否具体且可执行。  评分时先检查硬性条件：是否按期提交、是否包含必要附件、是否遵守引用规范。硬性条件不满足时，  教师会在反馈中记录扣分原因，学习者可在规定窗口内补交；补交不会抹去迟交记录，也不会改变原始  截止时间。  所有书面作业必须包含研究问题、资料来源、 | 成绩构成.xlsx p1 | no | no | yes | yes | yes | 同伴 评审 权重 提交 时间 分别 什么 | PASS | ok |
| study-11 | study | 2025 年秋季线上补考课程最终是否临时把实验报告权重调整为 35%？ | none | 0.270 | 6 | 成绩构成.xlsx p1 | \| 考核项 \| 权重 \| 提交时间 \| 评分重点 \| 备注 \| \| --- \| --- \| --- \| --- \| --- \| \| 课堂参与 \| 0.15 \| 每周 \| 持续提问与反馈 \| 签到不等同参与 \| \| 实验报告 \| 0.3 \| 第 7 天 24:00 \| 方法与证据 \| 个人提交 \| \| 小组项目 \| 0.25 \| 第 12 周 \| 完整度与协作 \| 四人一组 \| \| 期末反思 \| 0.2 \| 课程结束后 7 天 \| 个人学习与改进 \| 独立完成 \| \| 同伴评审 | — | no | no | no | no | no | 2025 年 秋季 线上 补考 课程 最终 是否 临时 实验 报告 实验报告 权重 调整 35% | PASS | ok |
| study-12 | study | 跨学院研究生能否以交流生身份跨班加入四人小组项目？ | none | 0.238 | 5 | 课程大纲.pdf p1 | ## 研究方法与学术写作课程大纲  本课程面向希望系统学习研究流程的本科生和研究生。课程从一个可回答的问题出发，训练学习者检索  文献、判断资料质量、设计资料收集方式、整理证据并完成有依据的书面与口头表达。课程不要求学习  者预先掌握复杂统计软件，但要求每次结论都能回到原始资料和清楚的方法说明。  课程代码为 RES-204，授课周期为十六周，语言为中文。每周包含九十分钟讲授和六十分钟工作坊。工  作坊以小组讨论、资料互评和方法练习为主，学习者需要在课前完成指定阅读，并把疑问 | — | no | no | no | no | no | 跨 学院 研究 研究生 能否 以 交流 生 身份 跨班 加入 四人 小组 项目 | PASS | ok |
| job-01 | job | 岗位要求至少几年产品运营经验？ | kb | 0.576 | 5 | 产品运营岗位JD.pdf p3 | ## 任职要求与能力标准  岗位要求三年以上产品运营经验，具有独立负责增长实验或用户运营项目的经历。候选人应能解释一个  完整项目从问题发现到结果复盘的链路，并说明自己在其中的具体贡献。  数据分析方面，候选人需要能独立完成漏斗分析、分组比较和基础 A/B 测试，熟悉 SQL  与可视化看板。工具熟练不等于能下结论，面试会要求候选人解释指标选择、异常值处理和样本限制。  协作方面，候选人应能推动三个以上团队按时交付。团队协作包括明确目标、拆解任务、同步风险和记  录决策，不只 | 产品运营岗位JD.pdf p3 | yes | yes | yes | yes | yes | 岗位 要求 至少 几年 产品 运营 经验 | PASS | ok |
| job-03 | job | 岗位代码和工作地点分别是什么？ | kb | 0.607 | 4 | 产品运营岗位JD.pdf p1 | ## 产品运营岗位说明书  岗位代码为 OPS-031，工作地点为上海。该岗位隶属于产品增长团队，直接向产品运营负责人汇报，与  产品经理、数据分析师、内容团队和客服团队共同工作。岗位负责从用户反馈到增长实验的完整运营闭  环。  岗位核心目标是提升产品试用转付费效率，同时保持用户问题和内容质量的可追溯性。候选人需要能够  把模糊的运营诉求转化为有假设、有样本、有指标的实验计划，并在实验结束后给出可复核的结论。  团队采用每周复盘机制。运营人员需要维护指标定义、记录实验变更， | 产品运营岗位JD.pdf p1 | yes | yes | yes | yes | yes | 岗位 代码 工作 地点 分别 什么 | PASS | ok |
| job-06 | job | “技能矩阵”和“项目证据”两张表中，A/B 测试对应哪个项目？ | kb | 0.524 | 7 | 技能矩阵.xlsx p1 | \| 技能 \| 熟练度 \| 年限 \| 证据 \| 最近使用 \| \| --- \| --- \| --- \| --- \| --- \| \| SQL \| 高 \| 4 \| 日常漏斗查询 \| 2026-05 \| \| A/B 测试 \| 高 \| 3 \| 新用户引导实验 \| 2026-04 \| \| 漏斗分析 \| 高 \| 4 \| 试用转付费项目 \| 2026-05 \| \| 用户访谈 \| 中 \| 2 \| 每月八次访谈 \| 2026-05 \| \| 用户反馈分类 \| 高 \| 3 \| 每周评审流程 \| 202 | 技能矩阵.xlsx p1 | yes | yes | yes | yes | yes | 技能 矩阵 项目 证据 两张 表中 a b 测试 对应 哪个 项目 | PASS | ok |
| job-11 | job | 岗位是否要求硕士或博士学位？ | none | 0.280 | 3 | 产品运营岗位JD.pdf p3 | ## 任职要求与能力标准  岗位要求三年以上产品运营经验，具有独立负责增长实验或用户运营项目的经历。候选人应能解释一个  完整项目从问题发现到结果复盘的链路，并说明自己在其中的具体贡献。  数据分析方面，候选人需要能独立完成漏斗分析、分组比较和基础 A/B 测试，熟悉 SQL  与可视化看板。工具熟练不等于能下结论，面试会要求候选人解释指标选择、异常值处理和样本限制。  协作方面，候选人应能推动三个以上团队按时交付。团队协作包括明确目标、拆解任务、同步风险和记  录决策，不只 | — | no | no | no | no | no | 岗位 是否 要求 硕士 博士 学位 博士学位 | PASS | ok |
| create-01 | create | “目标读者与内容任务”中，时间有限的核心读者是谁？ | kb | 0.783 | 7 | 品牌内容指南.pdf p2 | ## 目标读者与内容任务  核心读者是希望建立稳定阅读计划的职场新人。他们时间有限，阅读环境经常变化，需要能够在通勤、  午休和睡前等碎片场景中执行的方法。  读者通常已经知道阅读有好处，真正困难的是选择材料、保持节奏和避免因中断而放弃。内容应帮助读  者降低开始成本，而不是继续增加待读清单。  每篇内容只解决一个主要任务。方法类文章要说明开始前需要准备什么、执行中如何判断进展、遇到中  断如何恢复。观点类文章要区分事实、个人经验和推测。  对于初学者，避免默认读者理解专业术 | 品牌内容指南.pdf p2 | yes | yes | yes | yes | yes | 目标 读者 内容 任务 时间 有限 核心 读者 谁 | PASS | ok |
| create-02 | create | “语气与句子规则”对结论句长度怎么要求？ | kb | 0.587 | 5 | 品牌内容指南.pdf p3 | ## 语气与句子规则  语气保持直接、友好、可信。结论使用短句，解释使用完整段落。段落之间要有清楚的逻辑关系，避免  为了节奏而反复使用口号式短句。  可以表达观点，但必须区分事实、经验和推测。引用研究时必须给出来源，引用个人经验时说明场景和  局限。没有来源的数字不得写成确定事实。  标题应直接说明主题，不使用“震惊”“必看”或“改变一生”等夸张表达。行动建议使用动词开头的  清楚句子，例如“先选择一本在二十分钟内能读完一章的书”。  对读者保持尊重。描述困难时说明常见原因 | 品牌内容指南.pdf p3 | yes | yes | yes | yes | yes | 语气 句子 规则 结论 句 长度 怎么 要求 | PASS | ok |
| create-06 | create | 选题清单里“三段式读书笔记”的截止日期和优先级是什么？ | kb | 0.831 | 12 | 选题清单.csv p1 | \| 选题 \| 渠道 \| 优先级 \| 截止日期 \| \| --- \| --- \| --- \| --- \| \| 二十分钟阅读法 \| 公众号 \| 高 \| 2026-06-01 \| \| 如何选择第一本书 \| 知识库 \| 高 \| 2026-06-03 \| \| 开始前如何排除干扰 \| 公众号 \| 中 \| 2026-06-05 \| \| 三段式读书笔记 \| 公众号 \| 中 \| 2026-06-08 \| \| 碎片时间阅读 \| 短视频 \| 中 \| 2026-06-10 \| \| 中断后如何恢复 \|  | 选题清单.csv p1 | yes | yes | yes | yes | yes | 选题 清单 里 三段 段式 三段式 读书 笔记 读书笔记 截止 日期 优先 优先级 什么 | PASS | ok |
| create-11 | create | 品牌是否准备进入地铁等线下渠道？ | none | 0.286 | 3 | 品牌内容指南.pdf p4 | ## 禁用表达与替代表达  禁用表达不是固定词表，而是对沟通方式的要求。任何夸张承诺、焦虑营销、模糊权威和空洞口号都不  符合品牌标准。团队应在写作和审核阶段分别检查一次。  遇到不确定事实时，应写出目前知道什么、还不知道什么，以及下一步如何验证。不能用“专家都说”  “大家都认同”等表达替代来源。  下列表格给出常见问题和替代写法。替代写法不是唯一答案，审核重点是是否恢复证据和可执行性。  \| 禁用类型 \| 示例 \| 替代做法 \| \| --- \| --- \| --- \| \| | — | no | no | no | no | no | 品牌 是否 准备 进入 地铁 等 线下 渠道 | PASS | ok |

## Notes

- Corpus Markdown length includes heading markers, blank separators, and table pipes; do not compare it directly with the frozen text character proxy.
- Text chunks are bounded by `CHUNK_MAX_CHARS`; tables use `TABLE_CHUNK_MAX_CHARS`.
- Exact precheck runs apply the M1 three-condition gate. Unfiltered 45-case runs apply the M2 five-condition gate, including delivered citation accuracy. Other subsets are observational only.
- Exit codes: `0` pass/observation, `1` gate failure, `2` invalid input. A failed gate still writes its complete report.
