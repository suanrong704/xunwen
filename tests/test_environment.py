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
        try:
            enabled = conn.execute(
                "SELECT sqlite_compileoption_used('ENABLE_FTS5')"
            ).fetchone()[0]
        finally:
            conn.close()
        self.assertEqual(enabled, 1)


if __name__ == "__main__":
    unittest.main()
