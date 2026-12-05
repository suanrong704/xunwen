# 循文

循文是一款面向非技术用户的 Windows 本地 Web 知识库问答软件。把文件放进工作区后，用户可以直接提问，并沿引用回到答案所依据的页码、章节和原文。

核心承诺：**答案有据，未找到就说未找到。**

## 当前状态

M0 工程基线、M1 核心闭环已完成。M2 无模型证据功能已完成，但 AC-22 发布门禁未通过：
实际交付首位引用为 **28/30 = 93.3%**，低于 95%。经产品负责人批准，该偏差不阻塞 M3
开发，但不豁免 G3/发布验收。当前版本已支持
注册登录、租户隔离、工作区、七种格式上传、串行解析、页内切片、FTS5/IDF 检索、
citation 事件、完整原文详情和三栏证据界面。

当前版本仍不是完整 P0：对话生成、SSE、分享、API Token、摘要和其他
后续能力尚未实现。

## 规格来源

- 产品与技术基准：[`docs/spec/OPC实现基准文档.md`](docs/spec/OPC实现基准文档.md)
- 开发流程与质量门禁：[`docs/spec/OPC开发流程.md`](docs/spec/OPC开发流程.md)
- M0 实施计划：[`docs/superpowers/plans/2026-11-29-m0-foundation.md`](docs/superpowers/plans/2026-11-29-m0-foundation.md)
- 当前特性状态：[`docs/features/xunwen-p0/README.md`](docs/features/xunwen-p0/README.md)
- M0 门禁报告：[`docs/reports/m0-gate.md`](docs/reports/m0-gate.md)
- M1 门禁报告：[`docs/reports/m1-gate.md`](docs/reports/m1-gate.md)
- M1 预检：[`evaluation/precheck.md`](evaluation/precheck.md)
- 45 题 M2 门禁报告（当前预期 exit `1`）：[`evaluation/report.md`](evaluation/report.md)
- M2 门禁报告：[`docs/reports/m2-gate.md`](docs/reports/m2-gate.md)
- 冻结评测记录：[`evaluation/freeze.md`](evaluation/freeze.md)

`docs/showcase/` 中的两份 Word 仅用于结课展示，不约束实现。

## 开发环境

- Windows 10/11
- Python 3.13
- SQLite 3.50 或支持 FTS5 的兼容版本
- 单进程 Uvicorn，本地地址 `http://localhost:8000`

虚拟环境在 `app/.venv` 中创建，实际依赖以 `requirements.lock.txt` 为准。

## 测试

```powershell
app\.venv\Scripts\python.exe -m unittest discover -s tests -v
app\.venv\Scripts\python.exe -m unittest tools\validate_fixtures.py tools\validate_corpus.py tools\validate_evaluation.py -v
app\.venv\Scripts\python.exe tools\run_eval.py
```

最后一条命令在当前 AC-22 偏差下应写出完整失败报告并返回 `1`；`0` 表示门禁通过或子集观测，`2` 表示输入错误。

## 源码与许可

- 源码：<https://github.com/suanrong704/xunwen>
- 项目许可：Apache-2.0
- 品牌说明：[`TRADEMARKS.md`](TRADEMARKS.md)
