# M0 Gate Report

- **Status:** PASS
- **Verified runtime commit:** `659308d`
- **Report first committed:** `0a20d19`
**Verified date:** 2026-11-30

The runtime and frozen-input evidence was collected at `659308d`. The report
was first committed at `0a20d19`; intervening commits changed only README,
feature-tracking and report documentation. Later closure commits change only
documentation, the human-readable precheck and license-review metadata; they do
not alter runtime code, frozen corpus, `cases.json`, or `precheck.json`.

## Repository

- Public source: <https://github.com/suanrong704/xunwen>
- `OPC_PROJECT_SOURCE_URL` is present in `.env.example` and defaults in
  `app/backend/config.py`.
- Project license: Apache-2.0.

## Runtime Baseline

| Item | Version |
|---|---|
| Python | 3.13.6 |
| SQLite | 3.50.4 |
| FTS5 | Enabled |
| pdfplumber | 0.11.11 |
| pypdfium2 | 5.15.2 |
| jieba | 0.42.1 |

`requirements.lock.txt` SHA-256:

```text
d19a728fc77333f8faab5c232936b2737701c7fe67a4a65dea5d70ef4fc7e1f6
```

## Database

- `PRAGMA user_version=2`.
- Migrations `001_init.sql` and `002_token_df.sql` apply to a fresh database.
- Migration is idempotent.
- The SQLite connection closes cleanly on Windows.
- `token_df` is scoped by `workspace_id`.

## Tests

```text
app\.venv\Scripts\python.exe -m unittest discover -s tests -v
Ran 19 tests: PASS

app\.venv\Scripts\python.exe -m unittest tools\validate_fixtures.py tools\validate_corpus.py tools\validate_evaluation.py -v
Ran 22 tests: PASS
```

Total: 41 tests passing.

## Frozen Evaluation

| Item | SHA-256 |
|---|---|
| `evaluation/corpus.sha256` | `8d67b656fb7762f1a12e0e9b300faca719b1f7dacb02b5107ef8323809409ba4` |
| `evaluation/cases.json` | `add71aa8f2bd1af8c2026788de95592f1be684505a00ede356b87fd177d944c7` |
| `evaluation/precheck.json` | `f60eb6f72100358bdf3834f1511f06bccf0b8b19d53eaea90422bc1326219b84` |

Page proxy at `RAG_COVERAGE_IDF_MIN=0.40`: answer hit 100%, none 100%,
first-page accuracy 30/30.

Approximate 400/600/80 chunk proxy: answer hit 97%, none 100%, first-page
accuracy 30/30, answer/negative window 0.007. This is not M2 acceptance
evidence; the real chunker must rerun the frozen set.

## Frontend Asset

- Package: `@picocss/pico@2.1.1`
- License: MIT
- CSS SHA-256: `fbc9a63fc9fc9f72d12fd7fc9806e11fa9f77ae4f9cad146b27003a1119ba3db`
- License SHA-256: `afaff063e044233f917b7807dccab022f09dca474f92b642846bee4850655bbf`
- Manifest SHA-256: `8c99f67b7a49fbf3254e147b38ae25564c63357b5f16862a925b97c42d8f822a`

## Licenses and Vulnerability Audit

- `web/licenses.json` contains 64 package/vendored entries.
- Installed versions match the lock file with 0 mismatches.
- No unreviewed components outside the approved dependency list. MPL-2.0
  `certifi 2026.11.20` is explicitly reviewed in
  `docs/changes/CHG-20261130-04.md`.
- PDFium, pypdfium2, pdfplumber, Pillow, pdfminer.six and Pico license data are
  included.
- `pip-audit`: 65 dependencies scanned, 0 known vulnerabilities.
- Audit JSON: `docs/reports/pip-audit.json`.

## Known Limits

- M1 API, authentication, upload, parser worker and retrieval runtime have not
  started.
- Real parser-derived `section` and real chunker output do not exist yet.
- M2 must rerun the full evaluation after chunking and update AC-22 evidence.
- Single-document workspace recall is not promised equal to the frozen
  multi-document workspace; see `evaluation/freeze.md` and `RISK-15`.

## Verdict

M0 repository, environment, migration, tokenization, fixture, frozen
evaluation, vendored frontend, license inventory and dependency-audit gates pass.
M1 is not started.
