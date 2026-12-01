import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))

from backend.config import CITATION_QUOTE_MAX_CHARS
from backend.services.citations import citation_event, quote_window
from backend.services.retriever import SearchCandidate


class CitationTest(unittest.TestCase):
    def test_quote_is_bounded_and_contains_query_token(self):
        text = "前置说明" * 20 + "第 7 天规则" + "后续说明" * 30

        quote = quote_window(
            text,
            ["第", "7", "天"],
            CITATION_QUOTE_MAX_CHARS,
        )

        self.assertLessEqual(len(quote), CITATION_QUOTE_MAX_CHARS)
        self.assertIn("第 7 天规则", quote)

    def test_fallback_quote_starts_at_chunk_start(self):
        text = "甲" * 300

        quote = quote_window(
            text,
            ["不存在"],
            CITATION_QUOTE_MAX_CHARS,
        )

        self.assertEqual(quote, text[:CITATION_QUOTE_MAX_CHARS])

    def test_citation_event_uses_full_chunk_metadata(self):
        candidate = SearchCandidate(
            chunk_id="c1",
            document_id="d1",
            document_name="制度.pdf",
            seq=1,
            text="第二章 考勤。第 7 天规则。",
            page_no=7,
            section="第二章 考勤",
            char_start=100,
            char_end=130,
            bm25_score=-1.0,
            score_norm=1.0,
            coverage_idf=0.8,
            hits=2,
        )

        event = citation_event(candidate, 1, ["第", "7", "天"])

        self.assertEqual(event.n, 1)
        self.assertEqual(event.chunk_id, "c1")
        self.assertEqual(event.doc, "制度.pdf")
        self.assertEqual(event.page, 7)
        self.assertEqual(event.section, "第二章 考勤")
        self.assertEqual(event.score, 1.0)
        self.assertLessEqual(len(event.quote), CITATION_QUOTE_MAX_CHARS)


if __name__ == "__main__":
    unittest.main()
