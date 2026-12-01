import csv
import re
import unittest
from pathlib import Path

import docx
import openpyxl
import pdfplumber

ROOT = Path(__file__).resolve().parents[1]
CORPUS = ROOT / "evaluation" / "corpus"
SCENARIOS = ("study", "job", "create")


def text_chars(text: str) -> int:
    return len(re.sub(r"\s+", "", text))


def docx_text(path: Path) -> str:
    document = docx.Document(path)
    parts = [paragraph.text for paragraph in document.paragraphs]
    for table in document.tables:
        for row in table.rows:
            parts.extend(cell.text for cell in row.cells)
    return "\n".join(parts)


def workbook_data_rows(path: Path) -> int:
    workbook = openpyxl.load_workbook(path, read_only=True, data_only=True)
    try:
        return sum(
            1
            for sheet in workbook.worksheets
            for row in sheet.iter_rows(values_only=True)
            if any(value is not None and str(value).strip() for value in row)
        )
    finally:
        workbook.close()


class CorpusTest(unittest.TestCase):
    def test_scenario_file_counts_and_names(self):
        for scenario in SCENARIOS:
            files = sorted(
                path for path in (CORPUS / scenario).iterdir() if path.is_file()
            )
            self.assertEqual(len(files), 3, scenario)
            names = [path.name for path in files]
            self.assertEqual(len(names), len(set(names)), scenario)
        all_files = [path for path in CORPUS.rglob("*") if path.is_file()]
        self.assertEqual(len(all_files), 9)
        self.assertTrue(all(path.stat().st_size <= 20 * 1024 * 1024 for path in all_files))

    def test_study_corpus(self):
        with pdfplumber.open(CORPUS / "study" / "课程大纲.pdf") as pdf:
            self.assertEqual(len(pdf.pages), 10)
            page_texts = [page.extract_text() or "" for page in pdf.pages]
            self.assertTrue(all(text_chars(text) >= 400 for text in page_texts))
            self.assertIn("实验报告须在第 7 天 24:00 前提交", page_texts[6])
            self.assertNotIn(
                "实验报告须在第 7 天 24:00 前提交",
                "".join(text for i, text in enumerate(page_texts) if i != 6),
            )
            self.assertTrue(any(page.extract_tables() for page in pdf.pages))
        study_notes_path = CORPUS / "study" / "研究方法讲义.docx"
        study_notes = docx.Document(study_notes_path)
        self.assertTrue(any(p.style.name.startswith("Heading") for p in study_notes.paragraphs))
        self.assertGreaterEqual(len(study_notes.tables), 1)
        self.assertGreaterEqual(text_chars(docx_text(study_notes_path)), 1200)
        grades = openpyxl.load_workbook(CORPUS / "study" / "成绩构成.xlsx", read_only=True)
        self.assertEqual(grades.sheetnames, ["成绩构成", "评分标准"])
        self.assertEqual(grades["成绩构成"]["A1"].value, "考核项")
        grades.close()
        self.assertGreaterEqual(
            workbook_data_rows(CORPUS / "study" / "成绩构成.xlsx"),
            15,
        )

    def test_job_corpus(self):
        with pdfplumber.open(CORPUS / "job" / "产品运营岗位JD.pdf") as pdf:
            self.assertEqual(len(pdf.pages), 8)
            page_texts = [page.extract_text() or "" for page in pdf.pages]
            self.assertTrue(all(text_chars(text) >= 400 for text in page_texts))
            text = "".join(page_texts)
            self.assertIn("产品运营", text)
            self.assertIn("三年", text)
            self.assertTrue(any(page.extract_tables() for page in pdf.pages))
        resume_path = CORPUS / "job" / "候选人简历.docx"
        resume = docx.Document(resume_path)
        self.assertTrue(any(p.style.name.startswith("Heading") for p in resume.paragraphs))
        self.assertGreaterEqual(len(resume.tables), 1)
        self.assertGreaterEqual(text_chars(docx_text(resume_path)), 1200)
        matrix = openpyxl.load_workbook(CORPUS / "job" / "技能矩阵.xlsx", read_only=True)
        self.assertEqual(matrix.sheetnames, ["技能矩阵", "项目证据"])
        self.assertEqual(matrix["技能矩阵"]["A1"].value, "技能")
        matrix.close()
        self.assertGreaterEqual(
            workbook_data_rows(CORPUS / "job" / "技能矩阵.xlsx"),
            15,
        )

    def test_create_corpus(self):
        with pdfplumber.open(CORPUS / "create" / "品牌内容指南.pdf") as pdf:
            self.assertEqual(len(pdf.pages), 8)
            page_texts = [page.extract_text() or "" for page in pdf.pages]
            self.assertTrue(all(text_chars(text) >= 400 for text in page_texts))
            text = "".join(page_texts)
            self.assertIn("语气", text)
            self.assertIn("禁用", text)
            self.assertTrue(any(page.extract_tables() for page in pdf.pages))
        plan_path = CORPUS / "create" / "内容策划案.docx"
        plan = docx.Document(plan_path)
        self.assertTrue(any(p.style.name.startswith("Heading") for p in plan.paragraphs))
        self.assertGreaterEqual(len(plan.tables), 1)
        self.assertGreaterEqual(text_chars(docx_text(plan_path)), 1200)
        with (CORPUS / "create" / "选题清单.csv").open(
            encoding="utf-8",
            newline="",
        ) as stream:
            rows = list(csv.reader(stream))
        self.assertEqual(rows[0], ["选题", "渠道", "优先级", "截止日期"])
        self.assertGreaterEqual(len(rows), 16)

    def test_all_pdfs_have_text_layer(self):
        pdf_paths = list(CORPUS.rglob("*.pdf"))
        self.assertEqual(len(pdf_paths), 3)
        for path in pdf_paths:
            with pdfplumber.open(path) as pdf:
                text = "".join(page.extract_text() or "" for page in pdf.pages)
                self.assertGreater(len(text.strip()), 50, path.name)


if __name__ == "__main__":
    unittest.main()
