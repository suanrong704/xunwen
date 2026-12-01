import csv
import json
import unittest
from pathlib import Path

import docx
import openpyxl
import pdfplumber
import pptx

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests" / "fixtures"
MANIFEST = FIXTURES / "manifest.json"


class FixtureTest(unittest.TestCase):
    def test_manifest_matches_files(self):
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        recorded = {item["name"] for item in manifest["files"]}
        actual = {
            path.name
            for path in FIXTURES.iterdir()
            if path.is_file() and path.name != "manifest.json"
        }
        self.assertEqual(actual, recorded)
        self.assertEqual(len(actual), 10)

    def test_page7_content_only_on_physical_page_seven(self):
        with pdfplumber.open(FIXTURES / "page7.pdf") as pdf:
            self.assertGreaterEqual(len(pdf.pages), 8)
            for index, page in enumerate(pdf.pages):
                text = page.extract_text() or ""
                if index == 6:
                    self.assertIn("第 7 页规则", text)
                else:
                    self.assertNotIn("第 7 页规则", text)

    def test_scanned_pdfs_have_no_text_layer(self):
        for name, expected_pages in (
            ("scanned.pdf", 2),
            ("scanned-single.pdf", 1),
        ):
            with pdfplumber.open(FIXTURES / name) as pdf:
                self.assertEqual(len(pdf.pages), expected_pages)
                text = "".join(page.extract_text() or "" for page in pdf.pages)
                self.assertLess(len(text.strip()), 50)

    def test_table_pdf_has_extractable_table(self):
        with pdfplumber.open(FIXTURES / "table.pdf") as pdf:
            self.assertEqual(len(pdf.pages), 2)
            tables = pdf.pages[0].extract_tables()
            self.assertTrue(tables)
            self.assertGreaterEqual(len(tables[0]), 3)
            self.assertGreaterEqual(len(tables[0][0]), 3)

    def test_office_files_open_and_have_expected_structure(self):
        policy = docx.Document(FIXTURES / "policy.docx")
        self.assertTrue(
            any(p.style.name.startswith("Heading") for p in policy.paragraphs)
        )
        self.assertGreaterEqual(len(policy.tables), 1)

        workbook = openpyxl.load_workbook(FIXTURES / "jobs.xlsx", read_only=True)
        self.assertEqual(workbook.sheetnames, ["岗位", "技能"])
        self.assertEqual(workbook["岗位"]["A1"].value, "岗位")
        workbook.close()

        presentation = pptx.Presentation(FIXTURES / "deck.pptx")
        self.assertEqual(len(presentation.slides), 3)

    def test_text_csv_and_markdown_are_utf8(self):
        text = (FIXTURES / "plain.txt").read_text(encoding="utf-8")
        self.assertIn("第一段", text)
        markdown = (FIXTURES / "notes.md").read_text(encoding="utf-8")
        self.assertIn("# 标题", markdown)
        with (FIXTURES / "notes.csv").open(
            encoding="utf-8",
            newline="",
        ) as stream:
            rows = list(csv.reader(stream))
        self.assertEqual(rows[0], ["序号", "备注", "优先级"])
        self.assertGreaterEqual(len(rows), 3)


if __name__ == "__main__":
    unittest.main()
