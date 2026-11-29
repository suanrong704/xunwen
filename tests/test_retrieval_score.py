import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))

from backend.services.retrieval_score import idf, score_chunk


class RetrievalScoreTest(unittest.TestCase):
    def test_idf_formula(self):
        self.assertAlmostEqual(idf(1, 10), math.log(11 / 2) + 1)
        self.assertGreater(idf(1, 10), idf(9, 10))

    def test_section_title_boost_raises_weighted_coverage(self):
        query = {"定量分析", "样本", "缺失值"}
        chunk = {"定量分析", "样本"}
        df = {"定量分析": 1, "样本": 8, "缺失值": 3}
        plain = score_chunk(query, chunk, set(), df, 10, 1.5)
        titled = score_chunk(query, chunk, {"定量分析"}, df, 10, 1.5)
        self.assertGreater(titled.coverage, plain.coverage)
        self.assertEqual(titled.hits, 2)

    def test_no_query_tokens_returns_none_state_inputs(self):
        result = score_chunk(set(), {"任意"}, set(), {}, 10, 1.5)
        self.assertEqual(result.coverage, 0.0)
        self.assertEqual(result.hits, 0)


if __name__ == "__main__":
    unittest.main()
