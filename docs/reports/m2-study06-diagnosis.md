# M2 Study-06 First-Citation Diagnosis

> **2026-12-05 correction:** The anticipated 29/30 pass below was incorrect. It included
> `study-08`, which returns `none` and delivers no citation. CHG-12 fixes AC-22 at
> 28/30 = 0.933; M2 has a recorded release-gate deviation. The ranking diagnosis remains valid.

- **Status:** Accepted risk
- **Date:** 2026-12-01
- **Observed baseline:** `842632a` plus the diagnosis test in this change

## Question

`同伴评审的权重与提交时间分别是什么？`

Expected XLSX target: `成绩构成.xlsx p1`.

## Measured Candidates

| Rank | Document | Page | Coverage IDF | Hits | BM25 |
|---:|---|---:|---:|---:|---:|
| 1 | `课程大纲.pdf` | 3 | 0.701520 | 5 | -7.277580 |
| 2 | `成绩构成.xlsx` | 1 | 0.701520 | 5 | -6.248398 |

The XLSX candidate is already within `PROMPT_TOP_N`, so retrieval hit is true. The first
citation differs because ADR-019 uses BM25 ascending after equal coverage and hits.

## Options Considered

1. **No retrieval change (selected).** The PDF and XLSX both contain legitimate evidence.
   After the DOCX experiment repairs `study-08`, the expected first-citation accuracy is
   29/30 = 0.967, which clears the 0.95 gate with one question of margin.
2. **Change BM25 tie ordering.** Rejected: no product-neutral basis and it would rewrite
   ADR-019 after seeing evaluation results.
3. **Add worksheet names to FTS.** Rejected: the query terms already occur in the table
   text; this would alter `token_df` and the 0.391 negative boundary without addressing the
   measured tie.
4. **Change frozen target/question.** Rejected: it would require a corpus CHG and lower
   the independence of the evaluation.

## Residual Risk

If the CHG-gated DOCX merge does not make `study-08` a hit, M2 misses the 0.95
first-citation gate. In that case implementation stops and a new retrieval CHG is required;
no ranking change is silently introduced.
