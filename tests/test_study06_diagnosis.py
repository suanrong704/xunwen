import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))

from backend.auth import utc_now
from backend.config import DEFAULT_TOP_K, PROMPT_TOP_N
from backend.db import connect, migrate
from backend.services.retriever import search
from tools.run_eval import _ingest_corpus


class Study06DiagnosisTest(unittest.TestCase):
    def test_first_citation_tie_is_resolved_by_bm25(self):
        question = "同伴评审的权重与提交时间分别是什么？"
        with tempfile.TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "diagnosis.db"
            migrate(db_path)
            conn = connect(db_path)
            try:
                _ingest_corpus(conn, {"study"}, utc_now())
                candidates = search(
                    conn,
                    "eval-study",
                    question,
                    DEFAULT_TOP_K,
                )
            finally:
                conn.close()
        top_n = candidates[:PROMPT_TOP_N]
        pdf = next(
            item
            for item in top_n
            if item.document_name == "课程大纲.pdf" and item.page_no == 3
        )
        xlsx = next(
            item
            for item in top_n
            if item.document_name == "成绩构成.xlsx" and item.page_no == 1
        )

        self.assertAlmostEqual(pdf.coverage_idf, xlsx.coverage_idf)
        self.assertEqual(pdf.hits, xlsx.hits)
        self.assertLess(pdf.bm25_score, xlsx.bm25_score)
        self.assertEqual(candidates[0].document_name, "课程大纲.pdf")
        self.assertEqual(candidates[0].page_no, 3)


if __name__ == "__main__":
    unittest.main()
