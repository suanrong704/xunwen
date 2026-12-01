import re
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "app"))

from tools.run_eval import load_cases, load_precheck, main, select_cases


class EvaluationToolTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases = load_cases()
        cls.precheck = load_precheck()

    def _run(self, args):
        with redirect_stdout(StringIO()):
            return main(args)

    def test_default_selection_is_all_45_cases(self):
        selected, subset = select_cases(self.cases)

        self.assertEqual(len(selected), 45)
        self.assertFalse(subset)

    def test_scenario_selection_is_15_case_subset(self):
        selected, subset = select_cases(self.cases, scenario="study")

        self.assertEqual(len(selected), 15)
        self.assertTrue(subset)
        self.assertTrue(all(case["scenario"] == "study" for case in selected))

    def test_exact_id_selection_preserves_requested_order(self):
        selected, subset = select_cases(
            self.cases,
            ids="job-01,study-01",
        )

        self.assertEqual([case["id"] for case in selected], ["job-01", "study-01"])
        self.assertTrue(subset)

    def test_no_arg_mode_writes_45_row_observational_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "report.md"
            self.assertEqual(self._run(["--output", str(output)]), 0)
            report = output.read_text(encoding="utf-8")

        rows = re.findall(r"^\| (?:study|job|create)-\d{2} \|", report, re.M)
        self.assertEqual(len(rows), 45)
        self.assertIn("**Subset:** false", report)
        self.assertIn("**Gate:** false", report)

    def test_precheck_mode_writes_12_rows_and_citation_observation(self):
        ids = ",".join(case["id"] for case in self.precheck)
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "precheck.md"
            self.assertEqual(
                self._run(["--ids", ids, "--output", str(output)]),
                0,
            )
            report = output.read_text(encoding="utf-8")

        rows = re.findall(r"^\| (?:study|job|create)-\d{2} \|", report, re.M)
        self.assertEqual(len(rows), 12)
        self.assertIn("**Subset:** true", report)
        self.assertIn("**Gate:** true", report)
        self.assertIn("First citation target", report)


if __name__ == "__main__":
    unittest.main()
