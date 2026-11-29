import csv
import unittest
from pathlib import Path

import docx
import openpyxl
import pdfplumber

ROOT = Path(__file__).resolve().parents[1]
CORPUS = ROOT / "evaluation" / "corpus"
SCENARIOS = ("study", "job", "create")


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
            self.assertEqual(len(pdf.pages), 12)
            self.assertIn(
                "实验报告须在第 7 天 24:00 前提交",
                pdf.pages[6].extract_text() or "",
            )
            self.assertNotIn(
                "实验报告须在第 7 天 24:00 前提交",
                "".join(
                    page.extract_text() or ""
                    for index, page in enumerate(pdf.pages)
                    if index != 6
                ),
            )
            self.assertTrue(any(page.extract_tables() for page in pdf.pages))
        study_notes = docx.Document(CORPUS / "study" / "研究方法讲义.docx")
        self.assertTrue(any(p.style.name.startswith("Heading") for p in study_notes.paragraphs))
        self.assertGreaterEqual(len(study_notes.tables), 1)
        grades = openpyxl.load_workbook(CORPUS / "study" / "成绩构成.xlsx", read_only=True)
        self.assertEqual(grades.sheetnames, ["成绩构成", "评分标准"])
        self.assertEqual(grades["成绩构成"]["A1"].value, "考核项")
        grades.close()

    def test_job_corpus(self):
        with pdfplumber.open(CORPUS / "job" / "产品运营岗位JD.pdf") as pdf:
            self.assertEqual(len(pdf.pages), 3)
            text = "".join(page.extract_text() or "" for page in pdf.pages)
            self.assertIn("产品运营", text)
            self.assertIn("三年", text)
            self.assertTrue(any(page.extract_tables() for page in pdf.pages))
        resume = docx.Document(CORPUS / "job" / "候选人简历.docx")
        self.assertTrue(any(p.style.name.startswith("Heading") for p in resume.paragraphs))
        self.assertGreaterEqual(len(resume.tables), 1)
        matrix = openpyxl.load_workbook(CORPUS / "job" / "技能矩阵.xlsx", read_only=True)
        self.assertEqual(matrix.sheetnames, ["技能矩阵", "项目证据"])
        self.assertEqual(matrix["技能矩阵"]["A1"].value, "技能")
        matrix.close()

    def test_create_corpus(self):
        with pdfplumber.open(CORPUS / "create" / "品牌内容指南.pdf") as pdf:
            self.assertEqual(len(pdf.pages), 6)
            text = "".join(page.extract_text() or "" for page in pdf.pages)
            self.assertIn("语气", text)
            self.assertIn("禁用", text)
            self.assertTrue(any(page.extract_tables() for page in pdf.pages))
        plan = docx.Document(CORPUS / "create" / "内容策划案.docx")
        self.assertTrue(any(p.style.name.startswith("Heading") for p in plan.paragraphs))
        self.assertGreaterEqual(len(plan.tables), 1)
        with (CORPUS / "create" / "选题清单.csv").open(
            encoding="utf-8",
            newline="",
        ) as stream:
            rows = list(csv.reader(stream))
        self.assertEqual(rows[0], ["选题", "渠道", "优先级", "截止日期"])
        self.assertGreaterEqual(len(rows), 6)

    def test_all_pdfs_have_text_layer(self):
        pdf_paths = list(CORPUS.rglob("*.pdf"))
        self.assertEqual(len(pdf_paths), 3)
        for path in pdf_paths:
            with pdfplumber.open(path) as pdf:
                text = "".join(page.extract_text() or "" for page in pdf.pages)
                self.assertGreater(len(text.strip()), 50, path.name)


if __name__ == "__main__":
    unittest.main()
