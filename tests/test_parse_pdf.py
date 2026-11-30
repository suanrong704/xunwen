import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))

from backend.services.parse_pdf import ParseError, parse_pdf
from backend.services.parsed import write_parsed

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests" / "fixtures"


class PdfParserTest(unittest.TestCase):
    def test_page7_block_and_offsets(self):
        parsed = parse_pdf(FIXTURES / "page7.pdf")
        self.assertEqual(parsed.page_count, 8)
        page7 = [block for block in parsed.blocks if block.page_no == 7]
        self.assertTrue(any("第 7 页规则" in block.text for block in page7))
        self.assertFalse(
            any(
                "第 7 页规则" in block.text
                for block in parsed.blocks
                if block.page_no != 7
            )
        )
        for block in parsed.blocks:
            slice_text = parsed.markdown[block.char_start : block.char_end]
            self.assertEqual(slice_text, block.text)

        with tempfile.TemporaryDirectory() as tmp:
            output_dir = Path(tmp)
            write_parsed(parsed, output_dir, "doc-page7")
            markdown = (output_dir / "doc-page7.md").read_text(encoding="utf-8")
            meta = json.loads(
                (output_dir / "doc-page7.meta.json").read_text(encoding="utf-8")
            )
            self.assertIn("第 7 页规则", markdown)
            self.assertEqual(meta["page_count"], 8)

    def test_scanned_pdfs_require_ocr(self):
        for name in ("scanned.pdf", "scanned-single.pdf"):
            with self.assertRaises(ParseError) as raised:
                parse_pdf(FIXTURES / name)
            self.assertEqual(raised.exception.code, "ocr_required")
            self.assertIn("需 OCR", raised.exception.message)

    def test_table_pdf_produces_markdown_table(self):
        parsed = parse_pdf(FIXTURES / "table.pdf")
        tables = [block for block in parsed.blocks if block.kind == "table"]
        self.assertEqual(len(tables), 1)
        self.assertIn("|", parsed.markdown)
        self.assertIn("table_fallback", parsed.warnings)
        self.assertEqual(parsed.markdown.count("课堂参与"), 1)


if __name__ == "__main__":
    unittest.main()
