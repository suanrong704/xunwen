# 循文

循文是一款面向非技术用户的 Windows 本地 Web 知识库问答软件。把文件放进工作区后，用户可以直接提问，并沿引用回到答案所依据的页码、章节和原文。

核心承诺：**答案有据，未找到就说未找到。**

## 当前状态

M0 工程与评测基线已完成，M1 尚未开始。当前版本没有可用的认证、上传、检索或问答 API，
不能作为完整产品使用。

## 规格来源

- 产品与技术基准：[`docs/spec/OPC实现基准文档.md`](docs/spec/OPC实现基准文档.md)
- 开发流程与质量门禁：[`docs/spec/OPC开发流程.md`](docs/spec/OPC开发流程.md)
- M0 实施计划：[`docs/superpowers/plans/2026-11-29-m0-foundation.md`](docs/superpowers/plans/2026-11-29-m0-foundation.md)
- 当前特性状态：[`docs/features/xunwen-p0/README.md`](docs/features/xunwen-p0/README.md)
- M0 门禁报告：[`docs/reports/m0-gate.md`](docs/reports/m0-gate.md)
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
```

## 源码与许可

- 源码：<https://github.com/suanrong704/xunwen>
- 项目许可：Apache-2.0
- 品牌说明：[`TRADEMARKS.md`](TRADEMARKS.md)
