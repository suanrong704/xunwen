import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))

from backend.services.tokenizer import normalize_lookup_text, normalize_tokens


class TokenizerTest(unittest.TestCase):
    def test_gpt_forms_share_token(self):
        for text in ("GPT-4", "gpt4", "ＧＰＴ４"):
            self.assertIn("gpt4", normalize_tokens(text))

    def test_dates_and_decimals_remain_distinct(self):
        self.assertEqual(normalize_lookup_text("2025-2026"), "2025-2026")
        self.assertEqual(normalize_lookup_text("3.14"), "3.14")
        self.assertEqual(normalize_lookup_text("50%"), "50%")

    def test_chinese_date_normalizes_to_iso(self):
        self.assertEqual(
            normalize_lookup_text("2026 年 6 月 1 日"),
            "2026-06-01",
        )
        self.assertIn("2026-06-01", normalize_tokens("截止日期为 2026 年 6 月 1 日"))

    def test_single_char_policy_is_explicit(self):
        self.assertNotIn("的", normalize_tokens("课程的考勤规则"))
        self.assertIn("课", normalize_tokens("课"))


if __name__ == "__main__":
    unittest.main()
