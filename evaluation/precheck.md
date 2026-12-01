# M1 Precheck Gate

**Generated at:** 2026-12-01T10:50:28Z
**Subset:** true
**Gate:** true
**Gate passed:** true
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
| Questions | 12 |
| Answerable / negative | 8 / 4 |
| Answer hit rate | 1.000 |
| Negative `none` rate | 1.000 |
| Overall state accuracy | 1.000 |
| First citation target accuracy | 0.875 |
| Answer minimum / negative maximum | 0.535 / 0.296 |
| Negative p95 coverage | 0.296 |

First citation target accuracy is observational in M1 and is not a precheck gate.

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

| ID | Scenario | Question | State | Best cov IDF | Hits | First citation | Expected targets | First citation target | Top-N target | Quote keyword | Chunk keyword | Content tokens | Result | Reason |
|---|---|---|---|---:|---:|---|---|---|---|---|---|---|---|---|
| study-01 | study | 实验报告占课程总成绩的多少比例？ | kb | 0.596 | 7 | 课程大纲.pdf p3 | 课程大纲.pdf p3 | yes | yes | no | yes | 实验 报告 实验报告 占 课程 总成 成绩 总成绩 多少 比例 | PASS | ok |
| study-06 | study | 同伴评审的权重与提交时间分别是什么？ | kb | 0.702 | 5 | 课程大纲.pdf p3 | 成绩构成.xlsx p1 | no | yes | yes | yes | 同伴 评审 权重 提交 时间 分别 什么 | PASS | ok |
| study-11 | study | 2025 年秋季线上补考课程最终是否临时把实验报告权重调整为 35%？ | none | 0.277 | 6 | 成绩构成.xlsx p1 | — | no | no | no | no | 2025 年 秋季 线上 补考 课程 最终 是否 临时 实验 报告 实验报告 权重 调整 35% | PASS | ok |
| study-12 | study | 跨学院研究生能否以交流生身份跨班加入四人小组项目？ | none | 0.244 | 5 | 课程大纲.pdf p1 | — | no | no | no | no | 跨 学院 研究 研究生 能否 以 交流 生 身份 跨班 加入 四人 小组 项目 | PASS | ok |
| job-01 | job | 岗位要求至少几年产品运营经验？ | kb | 0.584 | 5 | 产品运营岗位JD.pdf p3 | 产品运营岗位JD.pdf p3 | yes | yes | yes | yes | 岗位 要求 至少 几年 产品 运营 经验 | PASS | ok |
| job-03 | job | 岗位代码和工作地点分别是什么？ | kb | 0.611 | 4 | 产品运营岗位JD.pdf p1 | 产品运营岗位JD.pdf p1 | yes | yes | yes | yes | 岗位 代码 工作 地点 分别 什么 | PASS | ok |
| job-06 | job | “技能矩阵”和“项目证据”两张表中，A/B 测试对应哪个项目？ | kb | 0.535 | 7 | 技能矩阵.xlsx p1 | 技能矩阵.xlsx p1 | yes | yes | yes | yes | 技能 矩阵 项目 证据 两张 表中 a b 测试 对应 哪个 项目 | PASS | ok |
| job-11 | job | 岗位是否要求硕士或博士学位？ | none | 0.296 | 3 | 产品运营岗位JD.pdf p3 | — | no | no | no | no | 岗位 是否 要求 硕士 博士 学位 博士学位 | PASS | ok |
| create-01 | create | “目标读者与内容任务”中，时间有限的核心读者是谁？ | kb | 0.786 | 7 | 品牌内容指南.pdf p2 | 品牌内容指南.pdf p2 | yes | yes | yes | yes | 目标 读者 内容 任务 时间 有限 核心 读者 谁 | PASS | ok |
| create-02 | create | “语气与句子规则”对结论句长度怎么要求？ | kb | 0.592 | 5 | 品牌内容指南.pdf p3 | 品牌内容指南.pdf p3 | yes | yes | yes | yes | 语气 句子 规则 结论 句 长度 怎么 要求 | PASS | ok |
| create-06 | create | 选题清单里“三段式读书笔记”的截止日期和优先级是什么？ | kb | 0.833 | 12 | 选题清单.csv p1 | 选题清单.csv p1 | yes | yes | yes | yes | 选题 清单 里 三段 段式 三段式 读书 笔记 读书笔记 截止 日期 优先 优先级 什么 | PASS | ok |
| create-11 | create | 品牌是否准备进入地铁等线下渠道？ | none | 0.296 | 3 | 品牌内容指南.pdf p4 | — | no | no | no | no | 品牌 是否 准备 进入 地铁 等 线下 渠道 | PASS | ok |

## Notes

- Corpus Markdown length includes heading markers, blank separators, and table pipes; do not compare it directly with the frozen text character proxy.
- Text chunks are bounded by `CHUNK_MAX_CHARS`; tables use `TABLE_CHUNK_MAX_CHARS`.
- Full 45-case output is observational and must not be used as the M1 precheck gate.
