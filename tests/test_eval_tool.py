import re
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "app"))

from backend.config import CITATION_QUOTE_MAX_CHARS
from tools.run_eval import (
    _metrics,
    evaluate_cases,
    load_cases,
    load_precheck,
    main,
    select_cases,
)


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
            self.assertEqual(self._run(["--output", str(output)]), 1)
            report = output.read_text(encoding="utf-8")

        rows = re.findall(r"^\| (?:study|job|create)-\d{2} \|", report, re.M)
        self.assertEqual(len(rows), 45)
        self.assertIn("**Subset:** false", report)
        self.assertIn("**Gate applies:** true", report)
        self.assertIn("**Gate passed:** false", report)
        self.assertIn("M2 full 45-case gate", report)
        self.assertIn("First delivered citation target", report)
        self.assertIn("| First delivered citation target | 0.933 |", report)
        self.assertIn("| Delivered citations / all answerable | 28/30 |", report)
        self.assertIn("Internal candidate citations (observation)", report)
        self.assertIn("Knowledge-base-only citations (observation)", report)

    def test_delivered_citation_gate_does_not_discard_none_answerable_case(self):
        rows = evaluate_cases(self.cases)
        metrics = _metrics(rows)
        study08 = next(row for row in rows if row.case_id == "study-08")

        self.assertEqual(metrics["answerable"], 30)
        self.assertEqual(metrics["first_citation_hits"], 29)
        self.assertEqual(metrics["first_delivered_hits"], 28)
        self.assertAlmostEqual(metrics["first_delivered_accuracy"], 28 / 30)
        self.assertEqual(metrics["kb_answerable"], 29)
        self.assertTrue(study08.first_target_hit)
        self.assertFalse(study08.first_delivered_hit)
        self.assertEqual(study08.state, "none")

    def test_observational_subset_does_not_fail_process(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "subset.md"
            self.assertEqual(
                self._run(["--scenario", "study", "--output", str(output)]),
                0,
            )
            report = output.read_text(encoding="utf-8")
        self.assertIn("**Gate applies:** false", report)
        self.assertIn("observational only", report)

    def test_invalid_selection_returns_input_error(self):
        self.assertEqual(self._run(["--ids", "not-a-case"]), 2)
        self.assertEqual(
            self._run(["--ids", "study-01", "--scenario", "study"]),
            2,
        )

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
        self.assertIn("**Gate applies:** true", report)
        self.assertIn("First citation target", report)
        self.assertIn("**Gate mode:** M1 precheck gate", report)

    def test_console_prioritizes_delivered_citation_metric(self):
        output = StringIO()
        with tempfile.TemporaryDirectory() as tmp:
            with redirect_stdout(output):
                exit_code = main(
                    ["--output", str(Path(tmp) / "report.md")]
                )

        console = output.getvalue()
        candidate = "first_candidate_accuracy=0.967"
        delivered = "first_delivered_accuracy=0.933"
        self.assertEqual(exit_code, 1)
        self.assertIn(candidate, console)
        self.assertIn(delivered, console)
        self.assertLess(console.index(delivered), console.index(candidate))
        self.assertNotIn(", first_citation_accuracy=", console)

    def test_evaluation_uses_bounded_citation_event_quote(self):
        case = next(item for item in self.cases if item["id"] == "study-01")

        row = evaluate_cases([case])[0]

        self.assertTrue(row.first_quote)
        self.assertLessEqual(len(row.first_quote), CITATION_QUOTE_MAX_CHARS)


if __name__ == "__main__":
    unittest.main()
