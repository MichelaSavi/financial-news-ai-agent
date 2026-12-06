# data

- `raw/`: original data, exactly as received. Never modify it.
- `derived/`: data produced by the scripts in `src/` from `raw/`.

## `raw/bloomberg_financial_data.parquet.gzip`

Bloomberg News articles (financial and economic news) from `bloomberg.com/news`.
One row = one article.

All figures in this section come from `results/raw_profile.json`, produced by
`src/01_profile_raw.py` (run with
`uv run --no-project --with pyarrow python src/01_profile_raw.py`).
No rows were filtered or dropped to compute them.

### File

| Property | Value |
|---|---|
| Format | Apache Parquet (written by pyarrow 16.1.0 / pandas 2.2.2) |
| Compression | GZIP **inside** Parquet (per column). The `.gzip` extension does not mean the file is gzipped: read it directly with `pd.read_parquet` / `pq.read_table` |
| Size | 482,000,591 bytes (~460 MiB) |
| Rows | 446,762 |
| Columns | 5 |
| Index | none stored (pandas `RangeIndex` 0–446,761) |

### Columns

| Column | Type (Arrow) | Description | Units / format | Valid values and constraints |
|---|---|---|---|---|
| `Headline` | `string` | Article title. | Free text, English. | Not null. 0–171 characters (median ≈ 61). 1 row has an empty string. 436,870 distinct values, so some headlines repeat (e.g. recurring tables such as "USDA Boxed Beef Cutout Closing Prices…"). |
| `Journalists` | `list<string>` | Author names (bylines) of the article. | List of person names; can also hold the generic byline `"Bloomberg News"`. | The list itself is never null. Length 0–5: 0 → 3,774 rows, 1 → 362,820, 2 → 71,777, 3 → 7,997, 4 → 392, 5 → 2. 5,387 distinct names. 2,731 elements are empty strings `""`. |
| `Date` | `timestamp[ns]` | Publication timestamp of the article. | Date and time to the second; **no timezone stored** (naive). | Not null. Range 2006-10-20 20:16:16 → 2013-11-26 04:51:52. Rows are **not** sorted by date. |
| `Link` | `string` | URL of the article on bloomberg.com. | `http://www.bloomberg.com/news/YYYY-MM-DD/<slug>.html` | Not null. All rows match this pattern. 446,628 distinct values: 134 URLs appear twice (134 extra rows). The `YYYY-MM-DD` in the URL is a date, see note below. |
| `Article` | `string` | Full body text of the article. | Free text, English; paragraphs joined into one string (no line breaks kept). May include tables flattened into text and editor contact lines. | Not null, never empty. 25–73,941 characters (median ≈ 2,010; mean ≈ 2,728). 1,924 rows have fewer than 200 characters. 442,540 distinct values. |

### Things to know before using it

- **Coverage over time is very uneven.** Rows per year (from `Date`):
  2006: 93, 2007: 504, 2008: 230, 2009: 257, 2010: 59,419, 2011: 139,688,
  2012: 140,549, 2013: 106,022. Before 2010 there are only 1,084 rows. 2013
  stops on 26 November.
- **`Date` vs the date in `Link`.** For 408,452 rows the calendar day of
  `Date` equals the day in the URL. For 35,503 rows `Date` is 1 day later,
  for 2,788 rows more than 1 day later (up to 1,030 days), and for 19 rows it
  is earlier. I am not sure what `Date` is exactly (first publication, last
  update, or a different timezone from the URL date): the dataset has no
  documentation on this. Choose one of the two and record the choice in
  `plan.md` before analysing time.
- **Timezone unknown.** `Date` has no timezone. I am not sure whether it is
  UTC or New York time.
- **Possible duplicates.** 134 URLs appear twice; `Headline` and `Article`
  also have repeated values (recurring automatic tables, wire updates).
  Whether to deduplicate is an analysis choice, not done here.
- **Authors.** `"Bloomberg News"` (11,892 occurrences) is a generic byline,
  not a person. Empty strings in `Journalists` and empty lists mean the author
  is unknown.
- **Automatic content.** Many rows are machine-generated tables (e.g. Taiwan
  monthly sales reports, the top author has 19,237 articles), not written
  news. Their text contains flattened tables and numbers.

### Testing datasets

Any test dataset must follow the schema above; document here any intentional
difference. `derived/testing.parquet` follows it exactly. See below for
`derived/sample_400_gaussian_dates.parquet`, which has 2 extra columns.

## `derived/`

The three files below were made on 2026-12-05 by **one-off commands**, at the
user's request. No script for them is kept in `src/`, so the row counts below
come from the printed output of those commands, not from a file in
`results/`. All three are made from `raw/bloomberg_financial_data.parquet.gzip`
after dropping the 134 rows with a duplicated `Link` (keeping the first):
446,762 → 446,628 rows.

The three files do not overlap (checked on `Link`). Together they contain all
446,628 de-duplicated articles exactly once.

### `derived/sample_400_gaussian_dates.parquet`

400 articles whose `Date` values follow a Gaussian over time, made to correct
for the uneven number of articles per year in the raw data.

- **Target:** a Gaussian over `Date`. Its centre is the midpoint of the date
  range (2010-05-09 12:34:04). Its σ is the range / 6 (≈ 432 days). It is cut
  at the first and last dates (2006-10-20 → 2013-11-26).
- **Method:** stratified by calendar month.
  - Each month gets a fixed quota: its share of the Gaussian × 400, rounded
    with the largest-remainder method so the quotas sum to 400.
  - Inside each month, articles are drawn uniformly at random without
    replacement, seed 42 (`numpy.random.default_rng`).
- **Months with no articles** (2008-07 and 2010-05) give half of their quota
  to the month before and half to the month after.
- **Months with too few articles:** 2008-08 has only 4, so all 4 are taken
  and the 2 extra go to 2008-09.
- **Per year:** 2007: 9, 2008: 42, 2009: 102, 2010: 130, 2011: 85, 2012: 28,
  2013: 4.
- **Schema difference:** the 5 raw columns, plus 2 extra columns:

| Column | Type | Description |
|---|---|---|
| `raw_row_index` | `int64` | 0-based position of the row in the raw file. |
| `inclusion_prob` | `float64` | Probability that this article was selected: month quota / articles in that month (from 0.0000889 to 1.0). Use 1 / `inclusion_prob` as a weight to get back to the raw distribution. |

Rows are sorted by `Date`.

### `derived/training.parquet` and `derived/testing.parquet`

A random 70 / 30 split of the de-duplicated articles that are **not** in
`sample_400_gaussian_dates.parquet`.

- 446,628 − 400 = 446,228 rows were split at random, seed 42
  (`numpy.random.default_rng(42).permutation`).
- `training.parquet`: 312,360 rows (70%). `testing.parquet`: 133,868 rows
  (30%).
- **Schema:** exactly the same 5 columns and types as the raw file. No
  columns were added.
- Rows keep their raw-file order.
- **Compression:** Snappy (the pyarrow default), not GZIP like the raw file.
  That is why `training.parquet` (≈ 528 MB) is larger than the raw file.

### `derived/training_clean.parquet`

The output of `src/02_cleaner.py` run on `derived/training.parquet`
(2026-12-05).

- **Column check:** the columns and types match the schema above.
- **Duplicates:** 0 rows dropped (duplicate `Link`; the rule keeps the
  earliest `Date`, and the first row in the file on ties). The result is
  312,360 rows, the same as `training.parquet`.
- **Schema, order and compression:** same schema and row order as the input;
  Snappy compression.

The counts come from the script's printed output.

## `annotazioni_manuali_50.csv` (project root)

50 articles to annotate by hand, made on 2026-12-06 by a one-off command (no
script in `src/`).

- **Source and selection:** drawn from `derived/sample_400_gaussian_dates.parquet`
  at random (pandas `sample(n=50, random_state=42)`) and sorted by `Date`.
- **Purpose:** independent human annotations against the taxonomy in
  `codebook.md`, used to measure how well `src/03_classifier.py` agrees with
  a person (codebook rule 9). The analysis is limited to these 50 articles,
  not the whole training set.
- **Independence:** none of the 50 had been labelled by the model or
  appeared in `osservazioni.md` when the file was made.
- **Format:** UTF-8 with BOM, comma-separated, every field quoted.

Pre-filled columns:

| Column | Content |
|---|---|
| `annot_id` | 1–50 |
| `raw_row_index` | 0-based row of the article in the raw file |
| `date` | `Date` as YYYY-MM-DD |
| `link` | the article's `Link` |
| `headline` | the article's `Headline` |
| `text_first_500` | the first 500 characters of `Article`, prepared exactly as the classifier receives them: "To contact…" boilerplate removed, whitespace collapsed. The full text is not included, so the annotator sees the same input as the model, and because some articles exceed Excel's 32,767-character cell limit. |

Columns to fill by hand:

| Column | Content |
|---|---|
| `financial_scope` | one of `financial`, `non_financial`, `out_of_scope` |
| `topics`, `sectors`, `structural_themes` | codebook ids, several separated by `;` |
| `geographies` | ISO 3166-1 alpha-2 codes or region/supranational ids, several separated by `;` |
| `reason_topics`, `reason_geographies`, `reason_sectors`, `reason_structural_themes` | `not_applicable`, `no_evidence` or `ambiguous`, only when that dimension is empty |
| `note` | free text, optional |

**Annotation rules:**
- Use only the headline and `text_first_500`; do not open the link.
- `out_of_scope` articles leave every dimension empty.

## `derived/classifications/` (output of `src/03_classifier.py`)

One folder per classifier run. Each holds:
- `labels.jsonl`: one line per article, with the labels, evidence, flags,
  prompt, raw response, model and timing;
- `calls.jsonl`: every model call;
- `system_prompt_<sha12>.txt`;
- `runs.jsonl` and, for detached runs, `run.log`.

| Folder | Articles | Prompt version |
|---|---|---|
| `training_clean_sample100/` | 100 random training articles (seed 42) | prompt v1, no evidence |
| `training_clean_sample100_v2/` | the same 100 articles | prompt v2 with reminders, no evidence |
| `annotazioni_manuali_50/` | the 50 hand-annotated articles | prompt with evidence |

The `annotazioni_manuali_50/` labels were later re-verified with
`--reverify`, applying the ordered-fragment evidence rule.

All runs: gemma4:12b, thinking off, temperature 0, seed 42. See
`mistakes.md` for the problems found.

## `derived/annotazioni_50_etichettate_umano.CSV`

The human annotations of the 50 articles of `annotazioni_manuali_50.csv`,
returned by the user (2026-12-06). It was saved by Excel and differs from the
original file in format:
- semicolon-separated, Windows-1252 encoding, dates as dd/mm/yyyy;
- the `reason_*` and `note` columns are absent.

Multi-labels within a cell are separated by `;` (quoted). All labels are
valid codebook ids. It was compared with the classifier in
`results/classification_eval_*.csv`.

## `derived/rankings/<brief-id>/` (outputs of `src/04_ranker.py` and `src/05_baseline_tfidf.py`)

`<brief-id>` is `brief_` plus the first 10 characters of the brief's SHA-256.

- `ai_ranker/` contains:
  - `brief.txt` and `brief_interpretation.json`;
  - `scores.jsonl`: one line per article, with the comparison with the
    predicted labels, score, rationale, evidence, prompt, raw response and
    timing;
  - `ranking_full.csv` and `top_k.csv`;
  - `calls.jsonl`, `system_prompt_<sha12>.txt`, `runs.jsonl`.
- `baseline_tfidf/` contains `brief.txt`, `ranking_full.csv`, `top_k.csv`
  and `config.json`.

`brief_328f7e8197/` is a **technical test**, not an evaluation:
- brief: "Earnings, results and strategy of European car and truck makers",
  chosen by the agent;
- candidates: the 50 articles of `annotazioni_manuali_50.csv`;
- run on 2026-12-06.

Its AI-ranker runs (same model and parameters):
- `ai_ranker_rubric_v1/`: the original 0–3 rubric;
- `ai_ranker_rubric_v2/`: anchored rubric v2 with decision steps, using the
  same brief interpretation (copied from v1);
- `ai_ranker_rubric_v3/`: rubric v3, with its own brief analysis (mandatory
  constraints, central priorities, preferred aspects).

See `mistakes.md` for the results of both.

`brief_04096a00ee/ai_ranker_rubric_v3/`:
- **Brief:** "Fiscal and monetary policy of Central and Eastern European
  economies".
- **Candidates:** 25 of the 50 articles of `annotazioni_manuali_50.csv`,
  drawn at random (pandas `sample(n=25, random_state=42)`) and listed in
  `candidates.csv`.
- **Run:** rubric v3, same model and parameters as brief_328f7e8197
  (2026-12-06).
- **No human relevance judgments exist** for this brief.

## `derived/rankings/<brief-id>/<ranker-run>/verification/` (output of `src/07_verifier.py`)

Deterministic checks of one ranker run, together with its classifier labels
and, if given, its baseline (`plan.md` section 7.1). No model calls; the
checked files are never changed.

- `issues.csv`: one row per problem, with columns severity (error, warning,
  review, info), component, check, article_id and detail.
- `summary.json`: row counts with reasons, issue counts and the verdict
  (pass, pass_with_warnings or fail).

First runs (2026-12-06), both `pass_with_warnings` with 0 errors:

| Run | Warnings | Review flags |
|---|---|---|
| `brief_328f7e8197/ai_ranker_rubric_v3/verification/`, with the baseline | 7: 5 classifier evidence phrases not in the text, 2 extra input columns | 12 label–text conflicts |
| `brief_04096a00ee/ai_ranker_rubric_v3/verification/` | 4: 2 classifier evidence phrases, 2 extra input columns | none |

## `derived/rankings/<brief-id>/<ranker-run>/evaluation/` (output of `src/08_evaluator.py`)

Robustness checks without human annotations (`plan.md` section 7.2):
- `report.md` and `summary.json`;
- `sample.csv`: at most 10 articles, seed 42, stratified on the saved score;
- `classification_repeat.csv` and `unstable_labels.csv`;
- `paraphrase.json` and `paraphrase_ranking.csv`;
- `order_check.json`;
- `calls.jsonl`: every new model call;
- `verification/`: a run of `src/07_verifier.py`.

**First run** (2026-12-06), on `brief_328f7e8197/ai_ranker_rubric_v3/`: 22
new model calls, about 6 minutes.
- **Classification repeat:** identical to the saved labels for 10 of 10
  articles.
- **Paraphrase:** same scores and ranking; Top-6 overlap 1.0. The
  paraphrase's brief analysis added categories, so it was flagged as not
  equivalent.
- **Python ordering:** stable.
- **Verification:** `pass_with_warnings`.

## `derived/rankings/<brief-id>/<ranker-run>/extraction/` (output of `src/09_extractor.py`)

Fact extraction from the ranker's Top 6 (`plan.md` section 7.3).
- `extraction.json`: for the Writer.
- `top6_report.md`: always produced, even when nothing is extracted.
- `calls.jsonl`, `system_prompt_<sha12>.txt` and `run.json`.

Only Top-6 articles with a score above 0 are extracted, in English.
- **Text:** the complete text, without the "To contact…" boilerplate. It is
  sent in one call when it fits the context, which is chosen per run
  (8,192 tokens, raised up to `--num-ctx-max` only when needed). Longer
  articles are split into parts at sentence boundaries.
- **Coverage:** per article, characters in the article, sent and not
  analysed, and the number of parts (`coverage` in `extraction.json`).
- **Items:** each has a type, a kind (fact, forecast, opinion or uncertain)
  and an exact quote, checked against the complete original article.
- **Not available:** `not_available` lists the types the article does not
  give; `not_available_claimed` keeps the model's own list (see
  `mistakes.md`).

Current runs (2026-12-06, complete texts, gemma4:12b, thinking off,
`num_ctx` 8192, 1 part per article, 0 characters not analysed, all quotes
verified):

| Brief | Top 6 | Extracted | Items |
|---|---|---|---|
| `brief_328f7e8197` | 6 | 3 (3 excluded with score 0) | 24 |
| `brief_04096a00ee` | 6 | 2 (4 excluded) | 18 |

The earlier runs on the first 4,000 characters are kept in
`extraction_first4000/` for comparison. In those runs 2 of the 5 articles
were truncated (see `mistakes.md`).

## `results/newsletters/<brief-id>/` (output of `src/10_writer.py`)

The newsletter is a user-facing result, so it is saved in `results/`, not in
`data/derived/`. It was moved there on 2026-12-06.

English newsletter written from the ranker run's `extraction/extraction.json`.

**How it is written:**
- Only the articles the Extractor processed are used, in ranker order.
- Only facts with verified quotes reach the model, numbered `A<k>-F<j>`.
- Every sentence lists the facts that support it.

**Files:**
- `newsletter.md`: sentences followed by their fact ids, a source line per
  article, and an Evidence appendix with each cited fact's kind and exact
  quote. Flagged sentences are marked ⚠.
- `newsletter.json`: sentences, fact ids, flags, facts, prompt and raw
  response.
- `calls.jsonl`, `system_prompt_<sha12>.txt` and `run.json`.
- `fallback_report.md`: only when generation fails.

With 0 processed articles no model is called and `newsletter.md` says that
no relevant news was found.

**Current runs** (2026-12-06, gemma4:12b, thinking off, 1 call each):
- `brief_328f7e8197`: 3 sections, 0 flagged sentences.
- `brief_04096a00ee`: 2 sections, 1 review flag (an attributed opinion
  without a listed attribution verb).

## `derived/test_datasets/` (test inputs for `uv run my-analysis`)

These are made by a one-off command (2026-12-06) from the raw file and have
**exactly the production schema** (5 columns, same types).

| File | Rows | How it was made |
|---|---|---|
| `bloomberg_2012_09.parquet` | 9,016 | every raw row dated September 2012 (no duplicate links in that month) |
| `bloomberg_small_40.parquet` | 40 | 40 random rows (numpy `default_rng(42)`) of the 2,141 rows dated 2012-09-01 to 2012-09-07 |

Test briefs in `briefs/`:

| File | Purpose |
|---|---|
| `cee_first_week_sep_2012.txt` | normal run |
| `cee_no_period.txt` | brief without a time period: must stop |
| `cee_march_2015.txt` | period outside the dataset: must stop |
| `cee_september_2012.txt` | 9,016 candidates: the time estimate exceeds 2 h, so the run must stop |

## `derived/runs/<date>_<brief-id>/` and `derived/test_runs/`

Intermediate data of each `uv run my-analysis` run:
- `clean.parquet`, `candidates.parquet`, `candidate_links.csv`;
- `period.json`;
- one folder per step (`screening/`, `classification/`, `ranking/`,
  `baseline/`, `evaluation/`, `extraction/`, `newsletter/`), each with its
  model-call log.

The results of each run are in `results/runs/<date>_<brief-id>/` (see the
root `README.md`).

`derived/test_runs/` holds the test runs of the command:
- `results/` and `work/`, with one sub-folder per test run (`test_a_schema`,
  `test_b_noperiod`, `test_c_outside`, `test_d_budget`, `test_e_small`,
  `test_f_week`);
- the logs of the two full runs;
- the script `run_e_f.sh` that launched them. Before publishing on GitHub
  (2026-12-06) its server address was replaced by the placeholder
  `http://my-server:11434`; the runs used an Ollama server on the local network.

**Status of the test runs:**
- `test_a_schema` to `test_d_budget` stopped as intended.
- `test_e_small` completed: all steps, 31.7 min.
- `test_f_week` (screening path) was **stopped by the user** after 1,200 of
  2,141 headlines had been screened (25.8 s per call of 40 headlines). Its
  screening calls are logged in `work/test_f_week/screening/calls.jsonl`;
  no screening result or later step exists.
