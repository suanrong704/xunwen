import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))

from backend.services.parse_office import parse_docx, parse_pptx, parse_xlsx
from backend.services.parse_text import parse_csv, parse_markdown, parse_txt

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests" / "fixtures"


class OfficeTextParserTest(unittest.TestCase):
    def test_docx(self):
        parsed = parse_docx(FIXTURES / "policy.docx")
        self.assertEqual(parsed.page_count, 1)
        self.assertTrue(any(block.kind == "heading" for block in parsed.blocks))
        self.assertTrue(any(block.kind == "table" for block in parsed.blocks))

    def test_xlsx_sections_are_sheets(self):
        parsed = parse_xlsx(FIXTURES / "jobs.xlsx")
        self.assertEqual(parsed.page_count, 1)
        self.assertEqual(set(block.section for block in parsed.blocks), {"岗位", "技能"})

    def test_pptx_slides_are_pages(self):
        parsed = parse_pptx(FIXTURES / "deck.pptx")
        self.assertEqual(parsed.page_count, 3)
        self.assertEqual({block.page_no for block in parsed.blocks}, {1, 2, 3})

    def test_csv_txt_markdown(self):
        csv_parsed = parse_csv(FIXTURES / "notes.csv")
        self.assertEqual(csv_parsed.page_count, 1)
        self.assertTrue(any(block.kind == "table" for block in csv_parsed.blocks))

        txt_parsed = parse_txt(FIXTURES / "plain.txt")
        self.assertIn("第一段", txt_parsed.markdown)

        markdown_parsed = parse_markdown(FIXTURES / "notes.md")
        self.assertTrue(
            any(block.kind == "heading" for block in markdown_parsed.blocks)
        )

    def test_chinese_input_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "中文资料.txt"
            path.write_text("中文路径内容", encoding="utf-8")
            parsed = parse_txt(path)
            self.assertIn("中文路径内容", parsed.markdown)

    def test_text_parsers_strip_bom(self):
        with tempfile.TemporaryDirectory() as tmp:
            txt = Path(tmp) / "bom.txt"
            txt.write_text("\ufeff第一段", encoding="utf-8")
            self.assertNotIn("\ufeff", parse_txt(txt).markdown)

            md = Path(tmp) / "bom.md"
            md.write_text("\ufeff# 标题", encoding="utf-8")
            parsed = parse_markdown(md)
            self.assertNotIn("\ufeff", parsed.markdown)
            self.assertTrue(any(block.kind == "heading" for block in parsed.blocks))


if __name__ == "__main__":
    unittest.main()
