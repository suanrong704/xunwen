from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
import tempfile
from collections import Counter
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

import jieba

ROOT = Path(__file__).resolve().parents[1]
APP_DIR = ROOT / "app"
sys.path.insert(0, str(APP_DIR))

from backend.auth import utc_now
from backend.config import (
    DEFAULT_TOP_K,
    PROMPT_TOP_N,
    RAG_COVERAGE_IDF_MIN,
    RAG_MIN_HITS,
    STOPWORDS_FILE,
    TOKEN_RULES_FILE,
)
from backend.db import connect, migrate
from backend.services.chunker import build_chunks
from backend.services.citations import citation_event
from backend.services.index import replace_document_chunks
from backend.services.parse_office import parse_docx, parse_pptx, parse_xlsx
from backend.services.parse_pdf import parse_pdf
from backend.services.parse_text import parse_csv, parse_markdown, parse_txt
from backend.services.retriever import evidence_state, search
from backend.services.tokenizer import normalize_tokens

CASES_PATH = ROOT / "evaluation" / "cases.json"
PRECHECK_PATH = ROOT / "evaluation" / "precheck.json"
CORPUS_DIR = ROOT / "evaluation" / "corpus"
PRECHECK_REPORT = ROOT / "evaluation" / "precheck.md"
REPORT = ROOT / "evaluation" / "report.md"
SCENARIOS = ("study", "job", "create")

PARSERS = {
    ".pdf": parse_pdf,
    ".docx": parse_docx,
    ".xlsx": parse_xlsx,
    ".csv": parse_csv,
    ".pptx": parse_pptx,
    ".txt": parse_txt,
    ".md": parse_markdown,
}


@dataclass(frozen=True)
class EvalRow:
    case_id: str
    scenario: str
    question: str
    answerable: bool
    content_tokens: tuple[str, ...]
    state: str
    best_cov_idf: float
    best_hits: int
    first_doc: str
    first_page: int | None
    first_chunk_id: str
    first_quote: str
    expected_targets: tuple[tuple[str, int], ...]
    first_target_hit: bool
    first_delivered_hit: bool
    top_n_target_hit: bool
    quote_has_keyword: bool
    chunk_has_keyword: bool
    passed: bool
    reason: str


def load_cases() -> list[dict]:
    return json.loads(CASES_PATH.read_text(encoding="utf-8"))


def load_precheck() -> list[dict]:
    return json.loads(PRECHECK_PATH.read_text(encoding="utf-8"))


def select_cases(
    cases: list[dict],
    scenario: str | None = None,
    ids: str | None = None,
) -> tuple[list[dict], bool]:
    if scenario and ids:
        raise ValueError("--scenario and --ids are mutually exclusive")
    if scenario:
        if scenario not in SCENARIOS:
            raise ValueError(f"unknown scenario: {scenario}")
        return [case for case in cases if case["scenario"] == scenario], True
    if ids:
        requested = [item.strip() for item in ids.split(",") if item.strip()]
        if not requested:
            raise ValueError("--ids requires at least one id")
        if len(requested) != len(set(requested)):
            raise ValueError("--ids contains duplicate ids")
        by_id = {case["id"]: case for case in cases}
        missing = [case_id for case_id in requested if case_id not in by_id]
        if missing:
            raise ValueError(f"unknown case ids: {', '.join(missing)}")
        return [by_id[case_id] for case_id in requested], True
    return list(cases), False


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        while block := stream.read(1024 * 1024):
            digest.update(block)
    return digest.hexdigest()


def _insert_eval_workspace(conn, scenario: str, now: str) -> str:
    workspace_id = f"eval-{scenario}"
    conn.execute(
        """
        INSERT INTO workspaces(id, tenant_id, name, scenario, created_at)
        VALUES(?, 'eval-tenant', ?, ?, ?)
        """,
        (workspace_id, f"评测-{scenario}", scenario, now),
    )
    return workspace_id


def _ingest_corpus(conn, scenarios: set[str], now: str) -> None:
    conn.execute(
        """
        INSERT INTO tenants(id, name, plan, status, created_at)
        VALUES('eval-tenant', '评测租户', 'free', 'active', ?)
        """,
        (now,),
    )
    conn.execute(
        """
        INSERT INTO users(
            id, tenant_id, email, password_hash, role, created_at
        ) VALUES('eval-user', 'eval-tenant', 'eval@example.com', 'x', 'owner', ?)
        """,
        (now,),
    )
    for scenario in sorted(scenarios):
        workspace_id = _insert_eval_workspace(conn, scenario, now)
        files = sorted(
            path
            for path in (CORPUS_DIR / scenario).iterdir()
            if path.is_file()
        )
        for index, path in enumerate(files):
            parser = PARSERS.get(path.suffix.lower())
            if parser is None:
                raise ValueError(f"no parser for {path}")
            parsed = parser(path)
            document_id = f"eval-{scenario}-{index}"
            job_id = f"eval-job-{scenario}-{index}"
            conn.execute(
                """
                INSERT INTO documents(
                    id, workspace_id, filename, mime, size, path, status,
                    page_count, err, created_at
                ) VALUES (?, ?, ?, 'application/octet-stream', ?, ?,
                          'chunking', 0, NULL, ?)
                """,
                (
                    document_id,
                    workspace_id,
                    path.name,
                    path.stat().st_size,
                    f"{workspace_id}/{path.name}",
                    now,
                ),
            )
            conn.execute(
                """
                INSERT INTO jobs(
                    id, workspace_id, document_id, status, progress, created_at
                ) VALUES(?, ?, ?, 'chunking', 60, ?)
                """,
                (job_id, workspace_id, document_id, now),
            )
            conn.commit()
            replace_document_chunks(
                conn,
                document_id,
                build_chunks(
                    parsed,
                    merge_short_sections=(path.suffix.lower() == ".docx"),
                ),
                parsed.page_count,
                now,
            )


def _evaluate_case(conn, case: dict) -> EvalRow:
    workspace_id = f"eval-{case['scenario']}"
    token_list = normalize_tokens(case["question"])
    query_tokens = tuple(token_list)
    candidates = search(
        conn,
        workspace_id,
        case["question"],
        DEFAULT_TOP_K,
    )
    state = evidence_state(candidates, case["question"])
    expected = tuple(
        (target["doc"], int(target["page"]))
        for target in case["expected_targets"]
    )
    first = candidates[0] if candidates else None
    first_event = citation_event(first, 1, token_list) if first else None
    top_candidates = candidates[:PROMPT_TOP_N]
    matching_candidates = [
        candidate
        for candidate in top_candidates
        if (candidate.document_name, candidate.page_no) in expected
    ]
    matched = matching_candidates[0] if matching_candidates else None
    first_target_hit = bool(
        first
        and (first.document_name, first.page_no) in expected
    )
    quote = first_event.quote if first_event else ""
    keywords = case["acceptable_keywords"]
    quote_has_keyword = any(keyword in quote for keyword in keywords)
    keyword_candidate = next(
        (
            candidate
            for candidate in matching_candidates
            if any(keyword in candidate.text for keyword in keywords)
        ),
        None,
    )
    chunk_has_keyword = bool(
        keyword_candidate
    )
    if case["answerable"]:
        passed = state == "kb" and chunk_has_keyword
        if passed:
            reason = "ok"
        elif state != "kb":
            reason = "answer_state_none"
        elif matched is None:
            reason = "target_not_in_top_n"
        else:
            reason = "citation_chunk_keyword_missing"
    else:
        passed = state == "none"
        reason = "ok" if passed else "unexpected_kb"
    return EvalRow(
        case_id=case["id"],
        scenario=case["scenario"],
        question=case["question"],
        answerable=bool(case["answerable"]),
        content_tokens=query_tokens,
        state=state,
        best_cov_idf=first.coverage_idf if first else 0.0,
        best_hits=first.hits if first else 0,
        first_doc=first_event.doc if first_event else "",
        first_page=first_event.page if first_event else None,
        first_chunk_id=first_event.chunk_id if first_event else "",
        first_quote=first_event.quote if first_event else "",
        expected_targets=expected,
        first_target_hit=first_target_hit,
        first_delivered_hit=state == "kb" and first_target_hit,
        top_n_target_hit=matched is not None,
        quote_has_keyword=quote_has_keyword,
        chunk_has_keyword=chunk_has_keyword,
        passed=passed,
        reason=reason,
    )


def evaluate_cases(cases: list[dict]) -> list[EvalRow]:
    with tempfile.TemporaryDirectory() as tmp:
        db_path = Path(tmp) / "evaluation.db"
        migrate(db_path)
        conn = connect(db_path)
        try:
            _ingest_corpus(conn, {case["scenario"] for case in cases}, utc_now())
            return [_evaluate_case(conn, case) for case in cases]
        finally:
            conn.close()


def _p95(values: list[float]) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    position = (len(ordered) - 1) * 0.95
    lower = math.floor(position)
    upper = math.ceil(position)
    if lower == upper:
        return ordered[lower]
    fraction = position - lower
    return ordered[lower] + (ordered[upper] - ordered[lower]) * fraction


def _cell(value) -> str:
    if value is None:
        return "—"
    return str(value).replace("|", "\\|").replace("\n", " ")


def _targets_text(targets: tuple[tuple[str, int], ...]) -> str:
    if not targets:
        return "—"
    return "；".join(f"{doc} p{page}" for doc, page in targets)


def _metrics(rows: list[EvalRow]) -> dict[str, float | int]:
    answerable = [row for row in rows if row.answerable]
    negatives = [row for row in rows if not row.answerable]
    kb_answerable = [row for row in answerable if row.state == "kb"]
    answer_hits = sum(row.passed for row in answerable)
    negative_none = sum(row.state == "none" for row in negatives)
    state_correct = sum(
        (row.state == "kb") if row.answerable else (row.state == "none")
        for row in rows
    )
    return {
        "answerable": len(answerable),
        "negative": len(negatives),
        "answer_hits": answer_hits,
        "answer_hit_rate": (
            answer_hits / len(answerable) if answerable else 0.0
        ),
        "negative_none": negative_none,
        "negative_none_rate": (
            negative_none / len(negatives) if negatives else 0.0
        ),
        "state_accuracy": state_correct / len(rows) if rows else 0.0,
        "first_citation_accuracy": (
            sum(row.first_target_hit for row in answerable) / len(answerable)
            if answerable
            else 0.0
        ),
        "first_citation_hits": sum(
            row.first_target_hit for row in answerable
        ),
        "first_delivered_accuracy": (
            sum(row.first_delivered_hit for row in answerable)
            / len(answerable)
            if answerable
            else 0.0
        ),
        "first_delivered_hits": sum(
            row.first_delivered_hit for row in answerable
        ),
        "first_citation_accuracy_kb": (
            sum(row.first_target_hit for row in kb_answerable)
            / len(kb_answerable)
            if kb_answerable
            else 0.0
        ),
        "first_citation_hits_kb": sum(
            row.first_target_hit for row in kb_answerable
        ),
        "kb_answerable": len(kb_answerable),
        "answer_min": min(
            (row.best_cov_idf for row in answerable),
            default=0.0,
        ),
        "negative_max": max(
            (row.best_cov_idf for row in negatives),
            default=0.0,
        ),
        "negative_p95": _p95(
            [row.best_cov_idf for row in negatives]
        ),
    }


def _threshold_rows(rows: list[EvalRow]) -> list[tuple[float, int, float, float, float]]:
    result = []
    for threshold in (0.35, 0.40, 0.45):
        for min_hits in (1, 2, 3):
            answerable = [row for row in rows if row.answerable]
            negatives = [row for row in rows if not row.answerable]
            answer_hits = sum(
                row.best_cov_idf >= threshold
                and row.best_hits >= min(min_hits, len(row.content_tokens))
                and row.top_n_target_hit
                and row.chunk_has_keyword
                for row in answerable
            )
            negative_none = sum(
                not (
                    row.best_cov_idf >= threshold
                    and row.best_hits >= min(
                        min_hits,
                        len(row.content_tokens),
                    )
                )
                for row in negatives
            )
            state_correct = sum(
                (
                    row.best_cov_idf >= threshold
                    and row.best_hits >= min(
                        min_hits,
                        len(row.content_tokens),
                    )
                )
                == row.answerable
                for row in rows
            )
            result.append(
                (
                    threshold,
                    min_hits,
                    answer_hits / len(answerable) if answerable else 0.0,
                    negative_none / len(negatives) if negatives else 0.0,
                    state_correct / len(rows) if rows else 0.0,
                )
            )
    return result


def _confusion_matrix(rows: list[EvalRow]) -> dict[tuple[str, str], int]:
    doc_scenarios = {
        path.name: scenario
        for scenario in SCENARIOS
        for path in (CORPUS_DIR / scenario).iterdir()
        if path.is_file()
    }
    matrix: Counter[tuple[str, str]] = Counter()
    for row in rows:
        if not row.answerable:
            continue
        retrieved = doc_scenarios.get(row.first_doc, "none")
        matrix[(row.scenario, retrieved)] += 1
    return dict(matrix)


def _render_report(
    rows: list[EvalRow],
    *,
    subset: bool,
    gate: bool,
) -> str:
    metrics = _metrics(rows)
    gate_passed = (
        metrics["answer_hit_rate"] >= 0.90
        and metrics["negative_none_rate"] == 1.0
        and metrics["state_accuracy"] >= 0.93
    )
    if not subset:
        gate_passed = gate_passed and (
            metrics["first_delivered_accuracy"] >= 0.95
            and metrics["negative_max"] < RAG_COVERAGE_IDF_MIN
        )
    generated_at = (
        datetime.now(timezone.utc)
        .replace(microsecond=0)
        .isoformat()
        .replace("+00:00", "Z")
    )
    lines = [
        "# M1 Precheck Gate" if subset and gate else "# M2 Retrieval Evaluation",
        "",
        f"**Generated at:** {generated_at}",
        f"**Subset:** {'true' if subset else 'false'}",
        f"**Gate applies:** {'true' if gate or not subset else 'false'}",
    ]
    if gate or not subset:
        gate_name = "M1 precheck" if subset else "M2 full 45-case"
        lines.extend(
            [
                f"**Gate passed:** {'true' if gate_passed else 'false'}",
                f"**Gate mode:** {gate_name} gate",
            ]
        )
    else:
        lines.extend(
            [
                "**Gate mode:** observational only; not release evidence",
            ]
        )
    lines.extend(
        [
            f"**Threshold:** `RAG_COVERAGE_IDF_MIN={RAG_COVERAGE_IDF_MIN}`",
            f"**Minimum hits:** `RAG_MIN_HITS={RAG_MIN_HITS}`",
            "",
            "## Inputs",
            "",
            f"- `cases.json`: `{_sha256(CASES_PATH)}`",
            f"- `precheck.json`: `{_sha256(PRECHECK_PATH)}`",
            f"- `STOPWORDS_FILE`: `{_sha256(STOPWORDS_FILE)}`",
            f"- `TOKEN_RULES_FILE`: `{_sha256(TOKEN_RULES_FILE)}`",
            f"- `jieba`: `{getattr(jieba, '__version__', 'unknown')}`",
            "",
            "## Summary",
            "",
            "| Metric | Value |",
            "|---|---:|",
            f"| Questions | {len(rows)} |",
            f"| Answerable / negative | {metrics['answerable']} / {metrics['negative']} |",
            f"| Answer hit rate | {metrics['answer_hit_rate']:.3f} |",
            f"| Negative `none` rate | {metrics['negative_none_rate']:.3f} |",
            f"| Overall state accuracy | {metrics['state_accuracy']:.3f} |",
            f"| First delivered citation target | {metrics['first_delivered_accuracy']:.3f} |",
            f"| First citation target (internal candidate observation) | {metrics['first_citation_accuracy']:.3f} |",
            f"| Delivered citations / all answerable | {metrics['first_delivered_hits']}/{metrics['answerable']} |",
            f"| Internal candidate citations (observation) | {metrics['first_citation_hits']}/{metrics['answerable']} ({metrics['first_citation_accuracy']:.3f}) |",
            f"| Knowledge-base-only citations (observation) | {metrics['first_citation_hits_kb']}/{metrics['kb_answerable']} ({metrics['first_citation_accuracy_kb']:.3f}) |",
            f"| Answer minimum / negative maximum | {metrics['answer_min']:.3f} / {metrics['negative_max']:.3f} |",
            f"| Negative p95 coverage | {metrics['negative_p95']:.3f} |",
            "",
            "The internal candidate observation can include a `none` result whose best "
            "candidate happens to match an expected target. Delivered citations require "
            "`state == kb` and retain all answerable questions in the denominator. "
            "The KB-only row is observational and never substitutes for the AC-22 gate.",
            "",
            "## Threshold And Hit Grid",
            "",
            "| Threshold | Min hits | Answer hit rate | Negative none rate | State accuracy |",
            "|---:|---:|---:|---:|---:|",
        ]
    )
    for threshold, min_hits, answer_rate, none_rate, state_rate in _threshold_rows(rows):
        lines.append(
            f"| {threshold:.2f} | {min_hits} | {answer_rate:.3f} | "
            f"{none_rate:.3f} | {state_rate:.3f} |"
        )
    lines.extend(
        [
            "",
            "## Confusion Matrix",
            "",
            "| Expected scenario | study | job | create | none |",
            "|---|---:|---:|---:|---:|",
        ]
    )
    matrix = _confusion_matrix(rows)
    for scenario in SCENARIOS:
        lines.append(
            f"| {scenario} | "
            + " | ".join(
                str(matrix.get((scenario, retrieved), 0))
                for retrieved in (*SCENARIOS, "none")
            )
            + " |"
        )
    lines.extend(
        [
            "",
            "## Results",
            "",
            "| ID | Scenario | Question | State | Best cov IDF | Hits | First citation | Quote | "
            "Expected targets | Internal candidate target | First delivered target | Top-N target | "
            "Quote keyword | Chunk keyword | Content tokens | Result | Reason |",
            "|---|---|---|---|---:|---:|---|---|---|---|---|---|---|---|---|---|",
        ]
    )
    for row in rows:
        first = (
            f"{row.first_doc} p{row.first_page}"
            if row.first_doc and row.first_page is not None
            else "—"
        )
        lines.append(
            "| "
            + " | ".join(
                [
                    _cell(row.case_id),
                    _cell(row.scenario),
                    _cell(row.question),
                    _cell(row.state),
                    f"{row.best_cov_idf:.3f}",
                    str(row.best_hits),
                    _cell(first),
                    _cell(row.first_quote),
                    _cell(_targets_text(row.expected_targets)),
                    "yes" if row.first_target_hit else "no",
                    "yes" if row.first_delivered_hit else "no",
                    "yes" if row.top_n_target_hit else "no",
                    "yes" if row.quote_has_keyword else "no",
                    "yes" if row.chunk_has_keyword else "no",
                    _cell(" ".join(row.content_tokens)),
                    "PASS" if row.passed else "FAIL",
                    _cell(row.reason),
                ]
            )
            + " |"
        )
    lines.extend(
        [
            "",
            "## Notes",
            "",
            "- Corpus Markdown length includes heading markers, blank separators, "
            "and table pipes; do not compare it directly with the frozen text "
            "character proxy.",
            "- Text chunks are bounded by `CHUNK_MAX_CHARS`; tables use "
            "`TABLE_CHUNK_MAX_CHARS`.",
            "- Exact precheck runs apply the M1 three-condition gate. Unfiltered "
            "45-case runs apply the M2 five-condition gate, including delivered "
            "citation accuracy. Other subsets are observational only.",
            "- Exit codes: `0` pass/observation, `1` gate failure, `2` invalid input. "
            "A failed gate still writes its complete report.",
        ]
    )
    return "\n".join(lines) + "\n"


def _is_precheck_ids(ids: str | None, precheck: list[dict]) -> bool:
    if not ids:
        return False
    requested = {item.strip() for item in ids.split(",") if item.strip()}
    expected = {case["id"] for case in precheck}
    return len(requested) == len(expected) and requested == expected


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--ids")
    parser.add_argument("--scenario", choices=SCENARIOS)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)

    cases = load_cases()
    precheck = load_precheck()
    precheck_mode = _is_precheck_ids(args.ids, precheck)
    try:
        selected, subset = select_cases(
            cases,
            scenario=args.scenario,
            ids=args.ids,
        )
    except ValueError as exc:
        print(f"input error: {exc}", file=sys.stderr)
        return 2
    output = args.output or (PRECHECK_REPORT if precheck_mode else REPORT)
    rows = evaluate_cases(selected)
    report = _render_report(
        rows,
        subset=subset,
        gate=precheck_mode or not subset,
    )
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(report, encoding="utf-8", newline="\n")

    metrics = _metrics(rows)
    gate_passed = (
        metrics["answer_hit_rate"] >= 0.90
        and metrics["negative_none_rate"] == 1.0
        and metrics["state_accuracy"] >= 0.93
    )
    if not precheck_mode and not subset:
        gate_passed = gate_passed and (
            metrics["first_delivered_accuracy"] >= 0.95
            and metrics["negative_max"] < RAG_COVERAGE_IDF_MIN
        )
    print(
        f"wrote {output}: {len(rows)} cases, "
        f"answer_hit_rate={metrics['answer_hit_rate']:.3f}, "
        f"negative_none_rate={metrics['negative_none_rate']:.3f}, "
        f"first_delivered_accuracy={metrics['first_delivered_accuracy']:.3f}, "
        f"first_candidate_accuracy={metrics['first_citation_accuracy']:.3f}, "
        f"kb_first_citation_accuracy={metrics['first_citation_accuracy_kb']:.3f}"
    )
    if (precheck_mode or not subset) and not gate_passed:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
