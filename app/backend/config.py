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
        load_dotenv(
            dotenv_path=str(env_file) if env_file is not None else None,
            override=False,
        )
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
