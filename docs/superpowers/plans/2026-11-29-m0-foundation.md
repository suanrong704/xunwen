# 循文 M0 Foundation Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 建立可复现的循文 P0 工程基线与冻结评测输入，使仓库、Python 3.13 环境、依赖锁、数据库迁移、分词资源、评估语料、45 题题集、12 题预评测清单和许可数据全部达到 M0 出口门禁。

**Architecture:** M0 只建立后续 M1–M6 依赖的工程和评测基线，不实现上传、检索、问答或界面业务。现有公开仓库保存代码和冻结输入；本地工作区接管远程 `main` 历史。运行时严格遵循 FastAPI、SQLite WAL/FTS5、原生前端和单进程约束。

**Tech Stack:** Python 3.13.6, FastAPI 0.165.0, Uvicorn 0.55.0, SQLite 3.50.4 with FTS5, jieba 0.42.1, pdfplumber 0.11.11, 原生 HTML/CSS/JS, Pico CSS 2.1.1.

**Spec:** `OPC实现基准文档.md`

## Global Constraints

- 产品唯一事实源是 `OPC实现基准文档.md`；流程唯一事实源是 `OPC开发流程.md`。
- 不改变 `FR / NFR / ADR / AC` 中已经冻结的产品行为。
- Python 解释器是 `D:\IDEA\Python\python.exe`，虚拟环境是 `app\.venv`。
- 单 uvicorn 进程；解析子进程并发上限为 1；M0 不启动业务服务。
- SQLite 使用 WAL、`PRAGMA foreign_keys=ON`、`SQLITE_BUSY_TIMEOUT_MS=5000`。
- 只允许使用基准文档第 4.4 节白名单中的依赖。
- 所有文本使用 UTF-8；所有时间保存为 UTC ISO 8601。
- 自研代码许可为 Apache-2.0；禁止 AGPL/GPL 运行时依赖。
- P0 不实现向量检索、OCR、连接器、支付、暗色主题或其他 P1 能力。
- 仓库地址固定为 `https://github.com/suanrong704/xunwen`。
- 不提交 `.venv`、`app/data/`、真实密钥、私密文档或运行日志。
- M0 不得开始 M1 的 API、上传、解析 worker、检索或页面实现。

---

## File Structure

### 仓库与文档

- `README.md`：安装、启动、测试和项目状态入口。
- `.gitignore`：保留远程初始模板，并追加循文数据目录规则。
- `LICENSE`：远程已有 Apache-2.0 原文。
- `NOTICE`、`TRADEMARKS.md`：项目版权、品牌和 Apache-2.0 边界。
- `docs/spec/OPC实现基准文档.md`：产品与技术唯一事实源。
- `docs/spec/OPC开发流程.md`：开发流程唯一事实源。
- `docs/evaluation/45题命题模板与核对清单.md`：M0 出题操作手册。
- `docs/superpowers/plans/`：实施计划。

### 运行与测试

- `requirements.txt`：直接依赖及精确版本。
- `requirements.lock.txt`：从干净 `.venv` 生成的完整传递依赖锁。
- `.env.example`：基准文档第 4.5 节配置键，不含真实密钥。
- `app/backend/config.py`：全部配置常量与路径解析。
- `app/backend/db.py`：SQLite 连接参数和 `PRAGMA user_version` 迁移入口。
- `app/backend/migrations/001_init.sql`：首个完整数据库结构。
- `app/backend/services/tokenizer.py`：M0 的分词和查找归一化纯函数。
- `app/backend/resources/zh_stopwords.txt`：固定中文停用词。
- `app/backend/resources/token_rules.json`：单字停用词和归一化规则。
- `tests/test_config.py`、`tests/test_db.py`、`tests/test_tokenizer.py`：M0 基线测试。

### 评测

- `evaluation/corpus/{study,job,create}/`：三个场景共 9 份演示文档。
- `evaluation/corpus.sha256`：语料摘要。
- `evaluation/cases.json`：45 道冻结题。
- `evaluation/cases.sha256`：题集摘要。
- `evaluation/precheck.json`：12 道预评测题。
- `evaluation/freeze.md`：审核人、日期、清单、摘要和已知差异。
- `tools/validate_evaluation.py`：题集结构、数量、目标和文件名校验器。

### 前端基础设施与许可

- `web/vendor/pico/pico.min.css`：Pico CSS 2.1.1。
- `web/vendor/pico/LICENSE`：Pico CSS MIT 许可原文。
- `web/vendor/manifest.json`：名称、版本、许可、来源和文件摘要。
- `web/licenses.json`：M0 第一版许可数据。
- `THIRD_PARTY_NOTICES.md`：M0 第一版第三方声明。

---

## Task 1: 接管公开仓库并整理规格

**Files:**
- Move: `OPC实现基准文档.md` → `docs/spec/OPC实现基准文档.md`
- Move: `OPC开发流程.md` → `docs/spec/OPC开发流程.md`
- Create: `docs/evaluation/45题命题模板与核对清单.md`
- Modify: `.gitignore`
- Create: `NOTICE`
- Create: `TRADEMARKS.md`
- Create: `README.md`

**Interfaces:**
- Consumes: 已存在的远程初始提交，包含 `README.md`、`LICENSE`、`.gitignore`。
- Produces: 以 `origin/main` 为共同祖先的本地分支；所有规格文件位于稳定路径 `docs/spec/`。

- [ ] **Step 1: 建立本地仓库并合并远程初始历史**

```powershell
git init -b main
git remote add origin https://github.com/suanrong704/xunwen.git
git fetch origin main
git config user.name "suanrong704"
git config user.email "suanrong704@users.noreply.github.com"
```

Expected: `.git` 存在；`git remote get-url origin` 输出仓库 URL。

- [ ] **Step 2: 整理规格文件**

```powershell
New-Item -ItemType Directory -Force 'docs\spec','docs\evaluation'
Move-Item -LiteralPath 'OPC实现基准文档.md' 'docs\spec\OPC实现基准文档.md'
Move-Item -LiteralPath 'OPC开发流程.md' 'docs\spec\OPC开发流程.md'
Copy-Item -LiteralPath 'C:\Users\Administrator\Desktop\OPC\45题命题模板与核对清单.md' 'docs\evaluation\45题命题模板与核对清单.md'
```

Expected: 两份规格只存在于 `docs/spec/`；出题手册进入仓库。

- [ ] **Step 3: 提交本地规格并合并远程历史**

```powershell
git add docs
git commit -m "docs: import P0 specifications"
git merge origin/main --allow-unrelated-histories --no-edit
```

Expected: merge 不产生冲突；远程 `README.md`、`LICENSE`、`.gitignore` 进入工作树。

- [ ] **Step 4: 写 README、NOTICE 与商标说明**

`README.md` 必须写明：项目名称、一句话定位、`http://localhost:8000`、M0 状态、源码地址、安装命令、测试命令和“答案有据，未找到就说未找到”的承诺。

`NOTICE` 使用：

```text
循文 (Xunwen)
Copyright 2026 suanrong704

This product includes software developed by third parties.
See THIRD_PARTY_NOTICES.md for details.
```

`TRADEMARKS.md` 必须说明 Apache-2.0 不授予“循文”名称、标识、视觉身份或官方关联认证。

- [ ] **Step 5: 扩展 `.gitignore`**

在远程 `.gitignore` 末尾追加：

```gitignore
# Xunwen runtime data
app/data/
*.db-wal
*.db-shm
```

- [ ] **Step 6: 提交文档基线**

```powershell
git add README.md .gitignore NOTICE TRADEMARKS.md docs
git commit -m "docs: establish P0 specification baseline"
```

Expected: 工作树干净；提交只包含文档和 `.gitignore` 修改。

- [ ] **Step 7: 验证仓库**

```powershell
git status --short --branch
git remote -v
git log --oneline --graph -5
Test-Path LICENSE,NOTICE,TRADEMARKS.md,'docs\spec\OPC实现基准文档.md'
```

Expected: 当前分支为 `main`，工作树干净，四项均为 `True`。

- [ ] **Step 8: 建立实施分支**

```powershell
git switch -c feat/m0-foundation
```

---

## Task 2: 建立可复现的 Python 环境

**Files:**
- Create: `requirements.txt`
- Create: `requirements.lock.txt`
- Create: `.env.example`
- Create: `tests/test_environment.py`

**Interfaces:**
- Consumes: Python 3.13.6 和可用的 FTS5 SQLite。
- Produces: `app/.venv`；所有后续任务通过 `app\.venv\Scripts\python.exe` 运行。

- [ ] **Step 1: 写环境验收测试**

```python
import sqlite3
import unittest


class EnvironmentTest(unittest.TestCase):
    def test_runtime_imports(self):
        import bs4
        import docx
        import fastapi
        import httpx
        import jieba
        import jwt
        import openpyxl
        import pdfplumber
        import pptx
        import uvicorn

        self.assertTrue(fastapi.__version__)
        self.assertTrue(uvicorn.__version__)

    def test_sqlite_fts5(self):
        conn = sqlite3.connect(":memory:")
        enabled = conn.execute(
            "SELECT sqlite_compileoption_used('ENABLE_FTS5')"
        ).fetchone()[0]
        self.assertEqual(enabled, 1)


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: 运行测试并确认失败**

```powershell
D:\IDEA\Python\python.exe -m unittest tests\test_environment.py -v
```

Expected: FAIL，原因是业务依赖尚未安装或解释器路径未形成基线。

- [ ] **Step 3: 写精确依赖**

`requirements.txt`：

```text
fastapi==0.165.0
uvicorn==0.55.0
python-multipart==0.0.34
pdfplumber==0.11.11
pypdfium2==5.15.2
beautifulsoup4==4.15.0
python-docx==1.2.0
openpyxl==3.1.5
python-pptx==1.0.2
jieba==0.42.1
httpx==0.29.0
PyJWT==2.15.1
python-dotenv==1.2.4
email-validator==2.4.0
pip-licenses==5.5.5
pip-audit==2.10.1
```

- [ ] **Step 4: 创建虚拟环境并安装**

```powershell
D:\IDEA\Python\python.exe -m venv app\.venv
app\.venv\Scripts\python.exe -m pip install --upgrade pip
app\.venv\Scripts\python.exe -m pip install -r requirements.txt
app\.venv\Scripts\python.exe -m pip freeze | Set-Content -Encoding utf8 requirements.lock.txt
```

Expected: 安装退出码为 0；锁文件包含 FastAPI、pdfplumber、pypdfium2、Pillow、pdfminer.six 和全部传递依赖。

- [ ] **Step 5: 写 `.env.example`**

```text
OPC_PORT=8000
OPC_DB_PATH=
OPC_DATA_DIR=
OPC_PROJECT_SOURCE_URL=https://github.com/suanrong704/xunwen
OPC_JWT_SECRET=
OPC_JWT_TTL_HOURS=24
OPC_LLM_BASE_URL=
OPC_LLM_API_KEY=
OPC_LLM_MODEL=
OPC_WEB_PROVIDER=
OPC_WEB_API_KEY=
OPC_WATERMARK=false
```

- [ ] **Step 6: 运行环境测试**

```powershell
app\.venv\Scripts\python.exe -m unittest tests\test_environment.py -v
app\.venv\Scripts\python.exe -c "import sqlite3; print(sqlite3.sqlite_version)"
app\.venv\Scripts\python.exe -c "import pdfplumber; print(pdfplumber.__version__)"
```

Expected: 2 tests PASS；SQLite 版本为 3.50.4 或同 FTS5 能力版本；pdfplumber 为 0.11.11。

- [ ] **Step 7: 提交**

```powershell
git add requirements.txt requirements.lock.txt .env.example tests\test_environment.py
git commit -m "chore: establish Python 3.13 dependency baseline"
```

---

## Task 3: 建立配置和 SQLite 迁移基线

**Files:**
- Create: `app/backend/config.py`
- Create: `app/backend/db.py`
- Create: `app/backend/migrations/001_init.sql`
- Create: `app/backend/migrations/002_token_df.sql`
- Create: `tests/test_config.py`
- Create: `tests/test_db.py`

**Interfaces:**
- Consumes: 标准库 `sqlite3`、`pathlib`、`dataclasses`、`python-dotenv`。
- Produces: `Settings.load() -> Settings`；`connect(db_path: Path) -> sqlite3.Connection`；`migrate(db_path: Path) -> int`。

- [ ] **Step 1: 写配置和迁移失败测试**

`tests/test_config.py`：

```python
import os
import tempfile
import unittest
from pathlib import Path

from backend.config import Settings


class ConfigTest(unittest.TestCase):
    def test_environment_overrides_defaults(self):
        with tempfile.TemporaryDirectory() as tmp:
            os.environ["OPC_PORT"] = "8123"
            os.environ["OPC_DATA_DIR"] = tmp
            settings = Settings.load(Path(tmp) / ".env")
            self.assertEqual(settings.port, 8123)
            self.assertEqual(settings.data_dir, Path(tmp).resolve())
        os.environ.pop("OPC_PORT", None)
        os.environ.pop("OPC_DATA_DIR", None)


if __name__ == "__main__":
    unittest.main()
```

`tests/test_db.py`：

```python
import sqlite3
import tempfile
import unittest
from pathlib import Path

from backend.db import connect, migrate


class DatabaseTest(unittest.TestCase):
    def test_migration_is_idempotent(self):
        with tempfile.TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "test.db"
            self.assertEqual(migrate(db_path), 2)
            self.assertEqual(migrate(db_path), 2)
            with connect(db_path) as conn:
                self.assertEqual(conn.execute("PRAGMA user_version").fetchone()[0], 2)
                tables = {
                    row[0]
                    for row in conn.execute(
                        "SELECT name FROM sqlite_master WHERE type IN ('table','view')"
                    )
                }
                self.assertIn("chunks", tables)
                self.assertIn("chunks_fts", tables)
                self.assertIn("token_df", tables)


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: 运行测试并确认失败**

```powershell
app\.venv\Scripts\python.exe -m unittest tests\test_config.py tests\test_db.py -v
```

Expected: FAIL with `ModuleNotFoundError: No module named 'backend'`。

- [ ] **Step 3: 实现 `config.py`**

实现 `Settings` 冻结 dataclass，提供：

```python
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

APP_DIR = Path(__file__).resolve().parents[1]
PROJECT_ROOT = APP_DIR.parent
DEFAULT_DATA_DIR = APP_DIR / "data"

MAX_UPLOAD_BYTES = 52_428_800
PARSE_TIMEOUT_SECONDS = 120
PARSE_CONCURRENCY = 1
FILE_DELETE_RETRIES = 3
SQLITE_BUSY_TIMEOUT_MS = 5_000
CHUNK_MIN_CHARS = 400
CHUNK_MAX_CHARS = 600
CHUNK_OVERLAP_CHARS = 80
TABLE_CHUNK_MAX_CHARS = 2_000
DEFAULT_TOP_K = 8
MAX_TOP_K = 20
PROMPT_TOP_N = 4
RAG_COVERAGE_IDF_MIN = 0.40
RAG_MIN_HITS = 2
SECTION_TITLE_IDF_WEIGHT = 1.0
STOPWORDS_FILE = PROJECT_ROOT / "app/backend/resources/zh_stopwords.txt"
TOKEN_RULES_FILE = PROJECT_ROOT / "app/backend/resources/token_rules.json"
RAG_CONTEXT_MAX_CHARS = 6_000
CITATION_QUOTE_MAX_CHARS = 240
PDF_MIN_TEXT_CHARS_PER_DOC = 50
PDF_HEADING_SCALE = 1.15
WEB_TIMEOUT_SECONDS = 10
WEB_MAX_REDIRECTS = 3
SHARE_DEFAULT_DAYS = 7
SHARE_MAX_DAYS = 30
JWT_TTL_HOURS = 24
LLM_TIMEOUT_SECONDS = 60
HISTORY_ROUNDS = 3
SUMMARY_CONCURRENCY = 1
RATE_WINDOW_SECONDS = 60
RATE_SHARE_PER_WINDOW = 20
RATE_API_TOKEN_PER_WINDOW = 60
RATE_IP_PER_WINDOW = 30


@dataclass(frozen=True)
class Settings:
    port: int
    data_dir: Path
    db_path: Path
    project_source_url: str
    jwt_secret: str
    jwt_ttl_hours: int
    llm_base_url: str
    llm_api_key: str
    llm_model: str
    web_provider: str
    web_api_key: str
    watermark: bool

    @classmethod
    def load(cls, env_file: Path | None = None) -> "Settings":
        load_dotenv(dotenv_path=env_file, override=False)
        data_dir = Path(os.getenv("OPC_DATA_DIR") or DEFAULT_DATA_DIR).resolve()
        db_default = data_dir / "opc.db"
        db_path = Path(os.getenv("OPC_DB_PATH") or db_default).resolve()
        watermark = os.getenv("OPC_WATERMARK", "false").lower() in {
            "1",
            "true",
            "yes",
            "on",
        }
        return cls(
            port=int(os.getenv("OPC_PORT", "8000")),
            data_dir=data_dir,
            db_path=db_path,
            project_source_url=os.getenv(
                "OPC_PROJECT_SOURCE_URL",
                "https://github.com/suanrong704/xunwen",
            ),
            jwt_secret=os.getenv("OPC_JWT_SECRET", ""),
            jwt_ttl_hours=int(
                os.getenv("OPC_JWT_TTL_HOURS", str(JWT_TTL_HOURS))
            ),
            llm_base_url=os.getenv("OPC_LLM_BASE_URL", ""),
            llm_api_key=os.getenv("OPC_LLM_API_KEY", ""),
            llm_model=os.getenv("OPC_LLM_MODEL", ""),
            web_provider=os.getenv("OPC_WEB_PROVIDER", ""),
            web_api_key=os.getenv("OPC_WEB_API_KEY", ""),
            watermark=watermark,
        )
```

以上代码已经包含基准文档第 7 节的 32 个常量，值必须逐项一致。`data_dir` 默认解析为 `app/data`，`db_path` 默认解析为 `app/data/opc.db`。

- [ ] **Step 4: 实现 `db.py`**

```python
import sqlite3
from pathlib import Path

from backend.config import SQLITE_BUSY_TIMEOUT_MS


def connect(db_path: Path) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    conn.execute(f"PRAGMA busy_timeout={int(SQLITE_BUSY_TIMEOUT_MS)}")
    return conn


def migrate(db_path: Path) -> int:
    migrations_dir = Path(__file__).with_name("migrations")
    with connect(db_path) as conn:
        current = conn.execute("PRAGMA user_version").fetchone()[0]
        for path in sorted(migrations_dir.glob("[0-9][0-9][0-9]_*.sql")):
            version = int(path.name[:3])
            if version <= current:
                continue
            sql = path.read_text(encoding="utf-8")
            conn.executescript(sql)
            conn.execute(f"PRAGMA user_version={version}")
            conn.commit()
            current = version
        return current
```

- [ ] **Step 5: 写 `001_init.sql`**

逐字采用基准文档第 5.1 节的 17 张表和第 5.2 节的索引。补充唯一有效但文档仅写表名的 FTS5 定义：

```sql
CREATE VIRTUAL TABLE chunks_fts USING fts5(
  text_tokens,
  tokenize='unicode61'
);
```

迁移文件必须显式包含：

```sql
PRAGMA foreign_keys=ON;
```

不得创建定时触发器、业务种子数据或 M1 所需的服务逻辑。

`002_token_df.sql` 新增 workspace 级 token 文档频率表：

```sql
CREATE TABLE token_df (
  workspace_id TEXT NOT NULL,
  token TEXT NOT NULL,
  df INTEGER NOT NULL,
  updated_at TEXT NOT NULL,
  PRIMARY KEY (workspace_id, token)
);
```

- [ ] **Step 6: 运行测试**

```powershell
app\.venv\Scripts\python.exe -m unittest tests\test_config.py tests\test_db.py -v
app\.venv\Scripts\python.exe -m compileall app\backend
```

Expected: 2 tests PASS；compileall 退出码为 0。

- [ ] **Step 7: 提交**

```powershell
git add app\backend\config.py app\backend\db.py app\backend\migrations\001_init.sql app\backend\migrations\002_token_df.sql tests\test_config.py tests\test_db.py
git commit -m "feat(M0): add configuration and migration baseline"
```

---

## Task 4: 建立中文停用词与 lookup 归一化

**Files:**
- Create: `app/backend/resources/zh_stopwords.txt`
- Create: `app/backend/resources/token_rules.json`
- Create: `app/backend/services/__init__.py`
- Create: `app/backend/services/tokenizer.py`
- Create: `tests/test_tokenizer.py`
- Modify: `OPC实现基准文档.md` 中 ADR 表和 8.8 节

**Interfaces:**
- Consumes: `jieba`、`unicodedata`、JSON 规则文件。
- Produces: `normalize_lookup_text(text: str) -> str`；`normalize_tokens(text: str) -> list[str]`。

- [ ] **Step 1: 补齐 token 规则的唯一事实**

在 `OPC实现基准文档.md` 增加 `ADR-015`：

> 查找归一化先做 Unicode NFKC 和大小写折叠；仅删除拉丁字母与数字之间的连接符，不改写日期、小数、百分号和纯数字间的分隔符；多字停用词来自 `zh_stopwords.txt`，单字停用词来自 `token_rules.json`。

在 8.8 节写明 `GPT-4`、`gpt4`、`ＧＰＴ４` 的 token 均为 `gpt4`，`2025-2026`、`3.14` 和 `50%` 保持可区分。

- [ ] **Step 2: 写失败测试**

```python
import unittest

from backend.services.tokenizer import normalize_lookup_text, normalize_tokens


class TokenizerTest(unittest.TestCase):
    def test_gpt_forms_share_token(self):
        for text in ("GPT-4", "gpt4", "ＧＰＴ４"):
            self.assertIn("gpt4", normalize_tokens(text))

    def test_dates_and_decimals_remain_distinct(self):
        self.assertEqual(normalize_lookup_text("2025-2026"), "2025-2026")
        self.assertEqual(normalize_lookup_text("3.14"), "3.14")
        self.assertEqual(normalize_lookup_text("50%"), "50%")

    def test_single_char_policy_is_explicit(self):
        self.assertNotIn("的", normalize_tokens("课程的考勤规则"))
        self.assertIn("课", normalize_tokens("课程"))


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 3: 运行测试并确认失败**

```powershell
app\.venv\Scripts\python.exe -m unittest tests\test_tokenizer.py -v
```

Expected: FAIL with `ModuleNotFoundError: No module named 'backend.services.tokenizer'`。

- [ ] **Step 4: 写固定资源**

`token_rules.json`：

```json
{
  "version": 1,
  "unicode_form": "NFKC",
  "casefold": true,
  "remove_hyphen_pattern": "(?<=[A-Za-z0-9])-(?=[A-Za-z0-9])",
  "preserve_numeric_hyphen": true,
  "single_char_stopwords": ["的", "了", "和", "与", "及", "或", "在", "是", "将", "把", "对", "从", "为", "中", "上", "下"]
}
```

`zh_stopwords.txt` 至少包含以下多字停用词：

```text
关于
以及
并且
但是
如果
那么
这个
那个
这些
那些
我们
你们
他们
可以
能够
已经
进行
其中
对于
由于
因此
所以
然后
还是
就是
不是
没有
一个
一种
一些
相关
有关
根据
按照
通过
如下
上述
以下
目前
当前
主要
需要
应该
具有
包含
包括
成为
提供
实现
使用
进行
所述
本文
本方案
本协议
```

重复项在加载时去重并保持文件顺序。

- [ ] **Step 5: 实现 tokenizer**

`normalize_lookup_text` 的固定顺序：

1. `unicodedata.normalize("NFKC", text)`。
2. `casefold()`。
3. 反复替换全角空格为普通空格，并将连续空白压缩为一个空格。
4. 当 `-` 两侧都是拉丁字母或数字，且至少一侧是拉丁字母时删除 `-`。
5. 不改变两侧都为数字的 `-`。

`normalize_tokens` 必须：

1. 先调用 `normalize_lookup_text`。
2. 使用 `jieba.lcut_for_search`。
3. 去掉空白、纯标点和两类停用词。
4. 保留有检索意义的数字、量词、实体词和重复 token。

- [ ] **Step 6: 运行测试**

```powershell
app\.venv\Scripts\python.exe -m unittest tests\test_tokenizer.py -v
```

Expected: 3 tests PASS。

- [ ] **Step 7: 提交**

```powershell
git add app\backend\resources app\backend\services tests\test_tokenizer.py docs\spec\OPC实现基准文档.md
git commit -m "feat(ADR-015): define deterministic lookup tokenization"
```

---

## Task 5: 建立固定解析 fixtures

**Files:**
- Create: `tests/fixtures/page7.pdf`
- Create: `tests/fixtures/scanned.pdf`
- Create: `tests/fixtures/scanned-single.pdf`
- Create: `tests/fixtures/table.pdf`
- Create: `tests/fixtures/policy.docx`
- Create: `tests/fixtures/jobs.xlsx`
- Create: `tests/fixtures/notes.csv`
- Create: `tests/fixtures/deck.pptx`
- Create: `tests/fixtures/plain.txt`
- Create: `tests/fixtures/notes.md`
- Create: `tests/fixtures/manifest.json`
- Create: `tools/validate_fixtures.py`

**Interfaces:**
- Consumes: `pdfplumber`、`python-docx`、`openpyxl`、`python-pptx` 和 UTF-8 标准库。
- Produces: 与 `evaluation/corpus/` 分离、可公开提交、内容固定的解析边界 fixture。

- [ ] **Step 1: 写 fixture 校验器并确认失败**

`tools/validate_fixtures.py` 使用 `unittest`，至少包含以下断言：

```python
class FixtureTest(unittest.TestCase):
    def test_manifest_matches_files(self):
        self.assertEqual(set(load_manifest()), set(list_fixture_files()))

    def test_page7_content_only_on_page_seven(self):
        with pdfplumber.open("tests/fixtures/page7.pdf") as pdf:
            self.assertGreaterEqual(len(pdf.pages), 7)
            self.assertNotIn("第 7 页规则", pdf.pages[6].extract_text() or "")
            self.assertIn("第 7 页规则", pdf.pages[7].extract_text() or "")

    def test_scanned_pdfs_have_no_text_layer(self):
        for name in ("scanned.pdf", "scanned-single.pdf"):
            with pdfplumber.open(f"tests/fixtures/{name}") as pdf:
                text = "".join(page.extract_text() or "" for page in pdf.pages)
                self.assertLess(len(text.strip()), 50)

    def test_office_and_text_files_open(self):
        docx.Document("tests/fixtures/policy.docx")
        openpyxl.load_workbook("tests/fixtures/jobs.xlsx")
        pptx.Presentation("tests/fixtures/deck.pptx")
        Path("tests/fixtures/plain.txt").read_text(encoding="utf-8")
        Path("tests/fixtures/notes.md").read_text(encoding="utf-8")
```

```powershell
app\.venv\Scripts\python.exe -m unittest tools\validate_fixtures.py -v
```

Expected: FAIL，因为 fixture 尚未创建。

- [ ] **Step 2: 创建 PDF fixtures**

- `page7.pdf`：至少 8 页，仅物理第 7 页出现“第 7 页规则”及其唯一定义。
- `scanned.pdf`：2 页图片，无文本层。
- `scanned-single.pdf`：1 页图片，无文本层。
- `table.pdf`：至少 2 页；一页有稳定行列和表头，另一页含复杂合并单元格，用于文本降级观察。

所有 PDF 必须使用虚构内容，不得引用真实个人或私密材料。

- [ ] **Step 3: 创建 Office、CSV、TXT 和 MD fixtures**

- `policy.docx`：包含 `Heading 1`、`Heading 2`、正文和一张表。
- `jobs.xlsx`：至少两个工作表，首个非空行为表头，含空单元格。
- `notes.csv`：UTF-8，含中文表头和一行空单元格。
- `deck.pptx`：3 张幻灯片，每页有可提取文本。
- `plain.txt`：UTF-8，保留多个换行。
- `notes.md`：包含 ATX 标题和 Markdown 表格。

- [ ] **Step 4: 写 `tests/fixtures/manifest.json`**

逐项记录文件名、类型、预期页数或幻灯片数、是否有文本层和用途。例如：

```json
{
  "files": [
    {
      "name": "page7.pdf",
      "kind": "pdf",
      "page_count": 8,
      "text_layer": true,
      "purpose": "AC-05 page targeting"
    }
  ]
}
```

manifest 必须列出全部 10 个 fixture 文件，不得遗漏。

- [ ] **Step 5: 运行 fixture 校验**

```powershell
app\.venv\Scripts\python.exe -m unittest tools\validate_fixtures.py -v
```

Expected: 全部 PASS。

- [ ] **Step 6: 提交**

```powershell
git add tests\fixtures tools\validate_fixtures.py
git commit -m "test(AC-04): add fixed parsing fixtures"
```

---

## Task 6: 生成并验证九份演示语料

**Files:**
- Create: `evaluation/corpus/study/课程大纲.pdf`（10 页）
- Create: `evaluation/corpus/study/研究方法讲义.docx`
- Create: `evaluation/corpus/study/成绩构成.xlsx`
- Create: `evaluation/corpus/job/产品运营岗位JD.pdf`（8 页）
- Create: `evaluation/corpus/job/候选人简历.docx`
- Create: `evaluation/corpus/job/技能矩阵.xlsx`
- Create: `evaluation/corpus/create/品牌内容指南.pdf`（8 页）
- Create: `evaluation/corpus/create/内容策划案.docx`
- Create: `evaluation/corpus/create/选题清单.csv`
- Create: `tools/validate_corpus.py`

**Interfaces:**
- Consumes: PDF、DOCX、XLSX、CSV 读取库；固定虚构内容。
- Produces: 9 个可公开提交的文件；每个场景 3 份文档，每场景至少 1 份含表格。

- [ ] **Step 1: 写语料约束测试**

`tools/validate_corpus.py` 使用 `unittest`，验证：

- study、job、create 各有 3 个文件。
- 每场景文件名唯一。
- 总文件数等于 9。
- 至少 1 份 PDF 页数不少于 10。
- 每场景至少 1 个 `.xlsx`、`.docx` 或含表格 PDF。
- 单文件不超过 20 MB。
- PDF 可用 pdfplumber 提取到非空文本。

- [ ] **Step 2: 运行并确认失败**

```powershell
app\.venv\Scripts\python.exe -m unittest tools\validate_corpus.py -v
```

Expected: FAIL，因为语料目录尚未创建。

- [ ] **Step 3: 创建固定虚构语料**

内容必须是公开安全的虚构示例，不含真实个人、公司或私密数据：

- `study`：10 页课程大纲；第 7 页只出现一次“实验报告须在第 7 天 24:00 前提交”；研究方法讲义至少 1200 字并含标题层级和表格；成绩构成至少 15 个数据行。
- `job`：8 页产品运营岗位 JD，含职责、年限和技能表；候选人简历至少 1200 字并含项目经历；技能矩阵至少 15 个数据行。
- `create`：8 页品牌内容指南，含语气和禁用表达；内容策划案至少 1200 字并含周计划表；选题清单 CSV 至少 15 个数据行。
- 三份 PDF 每页至少 400 个非空白字符。

PDF 文档必须保留真实文本层；不得使用扫描图片。DOCX/XLSX/CSV 使用 UTF-8。

- [ ] **Step 4: 视觉与结构检查**

逐个文档检查：

- 无乱码、空白页、截断表格或溢出文本。
- PDF 阅读器显示的物理页与内容位置一致。
- 第 7 页规则确实只在第 7 页出现。
- Office 文件的标题层级和表格能被对应库读取。

- [ ] **Step 5: 运行语料测试**

```powershell
app\.venv\Scripts\python.exe -m unittest tools\validate_corpus.py -v
```

Expected: 全部 PASS。

- [ ] **Step 6: 提交**

```powershell
git add evaluation\corpus tools\validate_corpus.py
git commit -m "test(AC-22): add fixed public demonstration corpus"
```

---

## Task 7: 建立 45 题、12 题预评测与冻结证据

**Files:**
- Create: `evaluation/cases.json`
- Create: `evaluation/precheck.json`
- Create: `evaluation/corpus.sha256`
- Create: `evaluation/cases.sha256`
- Create: `evaluation/freeze.md`
- Create: `tools/validate_evaluation.py`

**Interfaces:**
- Consumes: Task 6 的 9 份语料；题集字段模板。
- Produces: 45 条合法题目；12 条 `precheck` 子集；冻结摘要。

- [ ] **Step 1: 写题集校验器失败测试**

`tools/validate_evaluation.py` 必须断言：

- `cases.json` 正好 45 题。
- study、job、create 各 15 题。
- 每场景正好 5 道 `answerable=false`。
- `id` 全局唯一且格式为 `<scenario>-<两位序号>`。
- 可回答题每个 target 的 `doc` 属于对应场景语料。
- 可回答题至少有 1 个 target 和 2 个关键词。
- 无答案题两个数组均为空。
- 无答案题记录 `negative_strength`，每场景至少 3 道 `strong`。
- 每个场景至少有 1 道同文档跨页题。
- M0 页面级 IDF 代理达到答案命中率 ≥90%、无答案 none 100%、first top-1 页码 ≥95%。
- `precheck.json` 正好 12 题，每场景 4 题。
- precheck 的无答案分布为 study 2、job 1、create 1。
- precheck 每个场景至少有 1 道 XLSX 或 CSV 表格题。
- precheck 的 `id` 均存在于 cases。

- [ ] **Step 2: 运行并确认失败**

```powershell
app\.venv\Scripts\python.exe -m unittest tools\validate_evaluation.py -v
```

Expected: FAIL，因为 `cases.json` 和 `precheck.json` 尚不存在。

- [ ] **Step 3: 写每场景 15 题**

严格采用 `docs/evaluation/45题命题模板与核对清单.md`：

```text
直接事实题       4
表格数据题       2
跨页/跨文档题    2
边界题           2
高相似无答案题   5
每场景合计      15
```

题集编号分别使用 `study-01` 至 `study-15`、`job-01` 至 `job-15`、
`create-01` 至 `create-15`。

每题必须包含：

```json
{
  "id": "study-01",
  "scenario": "study",
  "question": "问题文本",
  "answerable": true,
  "expected_targets": [{"doc": "课程大纲.pdf", "page": 7}],
  "acceptable_keywords": ["第 7 天", "24:00"]
}
```

无答案题：

```json
{
  "id": "study-15",
  "scenario": "study",
  "question": "同主题但知识库没有答案的问题",
  "answerable": false,
  "expected_targets": [],
  "acceptable_keywords": []
}
```

- [ ] **Step 4: 人工逐题审核门禁**

在继续前必须由产品负责人确认：

- 45 题的问题、答案性和目标 `(doc, page)` 正确。
- 每场景 5 道无答案题确实没有答案。
- 关键词与答案在同一段、同一页及约 400 字窗口内。
- 跨文档题允许多个 target，按“命中任意一个”判定。
- 预评测分布符合 study 2、job 1、create 1 的无答案分布。

如果产品负责人要求修改，先改题集并重跑结构校验；在确认前不得生成冻结摘要。

- [ ] **Step 5: 建立 12 题预评测**

每个场景选 4 题，至少包含 1 道直接事实题和 1 道 XLSX/CSV 表格题；优先选文档中部题，避开边界题和跨文档题。无答案题按 study 2、job 1、create 1 抽取。

- [ ] **Step 6: 运行题集校验**

```powershell
app\.venv\Scripts\python.exe -m unittest tools\validate_evaluation.py -v
app\.venv\Scripts\python.exe -m json.tool evaluation\cases.json > $null
app\.venv\Scripts\python.exe -m json.tool evaluation\precheck.json > $null
```

Expected: 测试全部 PASS；两个 JSON 解析退出码为 0。

- [ ] **Step 7: 生成摘要与冻结记录**

```powershell
Get-ChildItem evaluation\corpus -Recurse -File |
  Sort-Object FullName |
  ForEach-Object {
    $hash = (Get-FileHash -Algorithm SHA256 -LiteralPath $_.FullName).Hash.ToLower()
    $relative = $_.FullName.Substring((Resolve-Path evaluation\corpus).Path.Length + 1).Replace('\','/')
    "$hash  $relative"
  } | Set-Content -Encoding utf8 evaluation\corpus.sha256

$hash = (Get-FileHash -Algorithm SHA256 -LiteralPath evaluation\cases.json).Hash.ToLower()
"$hash  cases.json" | Set-Content -Encoding utf8 evaluation\cases.sha256
```

`freeze.md` 写明审核人、审核日期、语料文件清单、45 题数量、12 题摘要、无答案分布、关键词 M1 复核事项和已知瑕疵。
同时记录每道无答案题的页面级 `best_cov_idf` 与实际回填的 `negative_strength`。

- [ ] **Step 8: 提交**

```powershell
git add evaluation tools\validate_evaluation.py
git commit -m "test(AC-22): freeze 45-case evaluation set"
```

---

## Task 8: 固定前端资产与第一版许可数据

**Files:**
- Create: `web/vendor/pico/pico.min.css`
- Create: `web/vendor/pico/LICENSE`
- Create: `web/vendor/manifest.json`
- Create: `web/licenses.json`
- Create: `THIRD_PARTY_NOTICES.md`

**Interfaces:**
- Consumes: Pico CSS 2.1.1；`requirements.lock.txt`；`pip-licenses`；`pip-audit`。
- Produces: 可校验的 vendored 资产清单和第一版许可数据，供 M6 页面生成使用。

- [ ] **Step 1: 下载并固定 Pico CSS 2.1.1**

从 npm 包 `@picocss/pico@2.1.1` 获取 `css/pico.min.css` 和包内 `LICENSE`。文件必须以 UTF-8 保存。

- [ ] **Step 2: 写 vendor manifest**

```powershell
$cssHash = (Get-FileHash -Algorithm SHA256 -LiteralPath 'web\vendor\pico\pico.min.css').Hash.ToLower()
$licenseHash = (Get-FileHash -Algorithm SHA256 -LiteralPath 'web\vendor\pico\LICENSE').Hash.ToLower()
$manifest = [ordered]@{
  packages = @(
    [ordered]@{
      name = '@picocss/pico'
      version = '2.1.1'
      license = 'MIT'
      source_url = 'https://github.com/picocss/pico'
      files = @(
        [ordered]@{ path = 'web/vendor/pico/pico.min.css'; sha256 = $cssHash }
        [ordered]@{ path = 'web/vendor/pico/LICENSE'; sha256 = $licenseHash }
      )
    }
  )
}
$manifest | ConvertTo-Json -Depth 6 |
  Set-Content -Encoding utf8 web\vendor\manifest.json
```

校验器必须确认两个摘要与实际文件一致；不得接受硬编码错误摘要。

- [ ] **Step 3: 导出 Python 许可**

```powershell
app\.venv\Scripts\pip-licenses.exe --format=json --with-urls --with-license-file --output-file license_dump.json
```

将项目元数据与 `license_dump.json` 合并为 `web/licenses.json`，至少包含：

- `project.name=xunwen`
- `project.license=Apache-2.0`
- `project.source_url=https://github.com/suanrong704/xunwen`
- 每个包的名称、精确版本、SPDX 许可和来源 URL。

- [ ] **Step 4: 写第三方声明**

`THIRD_PARTY_NOTICES.md` 必须包含 pdfplumber、pypdfium2、PDFium、pdfminer.six、Pillow、Pico CSS 及实际传递依赖的许可信息。不得声称第三方为循文背书。

- [ ] **Step 5: 运行许可与漏洞检查**

```powershell
app\.venv\Scripts\pip-audit.exe -r requirements.lock.txt
rg -n "PyMuPDF|mupdf|AGPL|GPL" requirements.lock.txt THIRD_PARTY_NOTICES.md
```

Expected: 无未处理的高危或严重漏洞；不出现 PyMuPDF、mupdf、AGPL 或 GPL 运行时依赖。`rg` 若只命中“非 GPL”说明文本，人工确认后记录。

- [ ] **Step 6: 提交**

```powershell
git add web\vendor web\licenses.json THIRD_PARTY_NOTICES.md
git commit -m "chore(AC-18): pin frontend asset and license data"
```

---

## Task 9: 执行 M0 出口门禁并交付里程碑报告

**Files:**
- Create: `docs/reports/m0-gate.md`
- Modify: `README.md`

**Interfaces:**
- Consumes: Task 1–8 的全部产物。
- Produces: 可复现的 M0 验证证据和一个明确的可演示基线。

- [ ] **Step 1: 运行完整基线测试**

```powershell
app\.venv\Scripts\python.exe -m unittest discover -s tests -v
app\.venv\Scripts\python.exe -m unittest tools\validate_corpus.py tools\validate_evaluation.py -v
```

Expected: 所有测试 PASS，无跳过。

- [ ] **Step 2: 验证仓库与敏感文件**

```powershell
git status --short --branch
git ls-files | rg "(^|/)(\.venv|data/|\.env$|license_dump\.json)"
git fsck --full
```

Expected: 第一条工作树干净；第二条无输出；`git fsck` 无错误。

- [ ] **Step 3: 验证冻结摘要**

重新计算 `evaluation/corpus.sha256` 和 `evaluation/cases.sha256`，与冻结文件逐字比较。任何差异都使 M0 失败，并要求先走 `CHG`。

- [ ] **Step 4: 验证 M0 出口项**

`docs/reports/m0-gate.md` 逐项记录：

- 公开仓库 URL 和可访问状态。
- Python、SQLite、FTS5、pdfplumber 和 pypdfium2 版本。
- `requirements.lock.txt` 摘要。
- `PRAGMA user_version=2` 与 `token_df` 存在性证据。
- `GPT-4/gpt4/ＧＰＴ４` 测试结果。
- 9 份语料清单和每份摘要。
- 45 题与 12 题预评测数量、分布和摘要。
- Pico CSS 版本与摘要。
- `pip-audit` 结果。
- 已知风险和未覆盖项。

- [ ] **Step 5: 更新 README 状态**

README 写明“M0 已完成，M1 未开始”，并列出验证命令。不得写成完整产品已可用或已正式发布。

- [ ] **Step 6: 提交并建立里程碑标记**

```powershell
git add README.md docs\reports\m0-gate.md
git commit -m "docs(M0): record baseline gate evidence"
git tag -a m0 -m "Xunwen M0 baseline"
```

- [ ] **Step 7: 推送前人工确认**

向产品负责人报告 commit、测试结果、冻结摘要和未覆盖风险。获得明确授权后再执行：

```powershell
git push -u origin main
git push origin feat/m0-foundation
git push origin m0
```

不得在授权前推送或创建 PR。

---

## Plan Self-Review

- **Spec coverage:** M0 的 Git、公开仓库 URL、虚拟环境和锁文件、Python/SQLite/pdfplumber 验证、项目文档、解析 fixtures、Pico 资产、停用词与 token 规则、迁移入口、9 份页密度足够的语料、45 题、12 题预评测、许可与漏洞检查均有独立任务。
- **Scope check:** 本计划只覆盖 M0。M1–M6 必须各自建立独立计划，避免在一个计划中混合 API、检索、SSE、分享和发布。
- **Placeholder scan:** 文件命名、依赖版本、测试命令、题量、分布、冻结文件和门禁步骤均已确定；唯一由实际下载或计算产生的摘要明确要求写入真实值，不预填伪造值。
- **Type consistency:** `Settings.load()`、`connect()`、`migrate()`、`normalize_lookup_text()` 和 `normalize_tokens()` 的名称与返回类型在任务间一致。
- **Execution gate:** Task 7 Step 4 是人工审核门禁。产品负责人未确认 45 题前，不得冻结题集或进入 M1。

