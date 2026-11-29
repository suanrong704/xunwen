import json
import csv
import unittest
from collections import Counter
from pathlib import Path

import docx
import openpyxl
import pdfplumber

ROOT = Path(__file__).resolve().parents[1]
EVALUATION = ROOT / "evaluation"
CORPUS = EVALUATION / "corpus"
CASES_PATH = EVALUATION / "cases.json"
PRECHECK_PATH = EVALUATION / "precheck.json"
SCENARIOS = ("study", "job", "create")


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def corpus_files(scenario: str) -> dict[str, Path]:
    return {
        path.name: path
        for path in (CORPUS / scenario).iterdir()
        if path.is_file()
    }


def document_page_count(path: Path) -> int:
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        with pdfplumber.open(path) as pdf:
            return len(pdf.pages)
    if suffix == ".pptx":
        from pptx import Presentation

        return len(Presentation(path).slides)
    return 1


def target_text(path: Path, page: int) -> str:
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        with pdfplumber.open(path) as pdf:
            return pdf.pages[page - 1].extract_text() or ""
    if suffix == ".docx":
        document = docx.Document(path)
        parts = [paragraph.text for paragraph in document.paragraphs]
        for table in document.tables:
            for row in table.rows:
                parts.extend(cell.text for cell in row.cells)
        return "\n".join(parts)
    if suffix == ".xlsx":
        workbook = openpyxl.load_workbook(path, read_only=True, data_only=True)
        try:
            parts = []
            for sheet in workbook.worksheets:
                for row in sheet.iter_rows(values_only=True):
                    parts.extend(str(value) for value in row if value is not None)
            return "\n".join(parts)
        finally:
            workbook.close()
    if suffix == ".csv":
        with path.open(encoding="utf-8", newline="") as stream:
            return "\n".join(",".join(row) for row in csv.reader(stream))
    return path.read_text(encoding="utf-8")


class EvaluationTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases = load_json(CASES_PATH)
        cls.precheck = load_json(PRECHECK_PATH)

    def test_case_counts(self):
        self.assertEqual(len(self.cases), 45)
        counts = Counter(case["scenario"] for case in self.cases)
        self.assertEqual(counts, {scenario: 15 for scenario in SCENARIOS})
        no_answer = Counter(
            case["scenario"] for case in self.cases if not case["answerable"]
        )
        self.assertEqual(no_answer, {scenario: 5 for scenario in SCENARIOS})

    def test_ids_and_questions_are_unique(self):
        ids = [case["id"] for case in self.cases]
        questions = [case["question"] for case in self.cases]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(len(questions), len(set(questions)))
        for case in self.cases:
            self.assertRegex(case["id"], rf"^{case['scenario']}-\d{{2}}$")
            expected_number = int(case["id"].split("-")[1])
            self.assertGreaterEqual(expected_number, 1)
            self.assertLessEqual(expected_number, 15)

    def test_targets_and_keywords_are_valid(self):
        for case in self.cases:
            files = corpus_files(case["scenario"])
            if case["answerable"]:
                self.assertGreaterEqual(len(case["expected_targets"]), 1)
                self.assertGreaterEqual(len(case["acceptable_keywords"]), 2)
                non_question_keyword = any(
                    keyword not in case["question"]
                    for keyword in case["acceptable_keywords"]
                )
                self.assertTrue(non_question_keyword, case["id"])
                for target in case["expected_targets"]:
                    self.assertIn(target["doc"], files, case["id"])
                    max_page = document_page_count(files[target["doc"]])
                    self.assertGreaterEqual(target["page"], 1)
                    self.assertLessEqual(target["page"], max_page)
                    text = target_text(files[target["doc"]], target["page"])
                    self.assertTrue(
                        any(
                            keyword in text
                            for keyword in case["acceptable_keywords"]
                        ),
                        f"{case['id']} keyword missing from "
                        f"{target['doc']} page {target['page']}",
                    )
            else:
                self.assertEqual(case["expected_targets"], [])
                self.assertEqual(case["acceptable_keywords"], [])

    def test_precheck_matches_cases(self):
        self.assertEqual(len(self.precheck), 12)
        scenario_counts = Counter(case["scenario"] for case in self.precheck)
        self.assertEqual(
            scenario_counts,
            {scenario: 4 for scenario in SCENARIOS},
        )
        no_answer = Counter(
            case["scenario"] for case in self.precheck if not case["answerable"]
        )
        self.assertEqual(no_answer, {"study": 2, "job": 1, "create": 1})
        cases_by_id = {case["id"]: case for case in self.cases}
        for case in self.precheck:
            self.assertIn(case["id"], cases_by_id)
            self.assertEqual(case, cases_by_id[case["id"]])

    def test_json_source_references_exist(self):
        template = ROOT / "docs" / "evaluation" / "45题命题模板与核对清单.md"
        self.assertTrue(CASES_PATH.exists())
        self.assertTrue(PRECHECK_PATH.exists())
        self.assertTrue(template.exists())


if __name__ == "__main__":
    unittest.main()
