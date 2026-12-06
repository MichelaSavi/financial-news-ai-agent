# Business Analytics Individual AI project — Michela Savi 3261178

## Financial news analysis agent

The tool reads a dataset of news articles and a short request (the **brief**)
written in plain English. It then:

1. finds the articles of the brief's period;
2. classifies them with a codebook;
3. ranks them by relevance to the brief;
4. checks its own outputs;
5. extracts facts with exact quotes;
6. writes a short English newsletter.

Everything runs with one Python command. A language model served by Ollama
does the reading; Python does every check.

---

## 1. Quick start: what to do when you open the folder

1. **Install [uv](https://docs.astral.sh/uv/)** if you do not have it. Python
   and the dependencies are installed automatically on the first run.
2. **Make sure an Ollama server is reachable**, with the model `gemma4:12b`.
   Tell the tool where it is:

   ```bash
   export LLM_BASE_URL=http://<ollama-server>:11434
   export LLM_MODEL=gemma4:12b
   ```

3. **Put your dataset in the project**, for example in `data/raw/`. Original
   files there are never modified. The file must follow the rules in
   [section 2](#2-the-dataset-you-provide).
4. **Write your brief** in a text file, for example `briefs/my_brief.txt`
   (create the folder). It must follow the rules in
   [section 3](#3-the-brief-you-write).
5. **Run the tool from the project folder:**

   ```bash
   uv run my-analysis --dataset data/raw/my_news.parquet --brief briefs/my_brief.txt
   ```

6. **Read the results** in `results/runs/<date>_<brief-id>/`. Start with
   `newsletter.md` and `top6_report.md`; [section 5](#5-what-you-get-back)
   describes every file.

Run the command once per brief. A new brief, or a new dataset, means a new
run.

---

## 2. The dataset you provide

- **Format:** one **Parquet** file (`.parquet`).
- **Content:** news articles in **English**. Any size and any period.
- **Columns:** exactly these five, with these names and types. These are the
  columns of the Bloomberg dataset described in `data/README.md`.

| Column | Type | Meaning |
|---|---|---|
| `Headline` | text | title of the article |
| `Journalists` | list of text | authors (may be an empty list) |
| `Date` | timestamp | publication date and time |
| `Link` | text | URL of the article; used as its unique id |
| `Article` | text | full text of the article |

**What the tool does with it:**
- **Extra or missing columns, or a wrong type:** the run stops and says what
  is wrong.
- **Duplicate links:** removed (the earliest date is kept), and the count is
  reported.
- **Profile:** recorded on every run (rows, date range, duplicates, empty
  texts, text lengths) in `dataset_profile.json`.

---

## 3. The brief you write

- **One plain-text file** (`.txt`) **in English**, one brief per file.
- **Say what you need:** the subject and the information you want, for
  example earnings, monetary policy or a merger.
- **Say any conditions every article must meet,** such as a region, a sector
  or a type of company.
- **Always include a time period with its year,** for example "during the
  first week of September 2012", "in March 2011" or "between 1 and 15 June
  2012". The model turns it into dates, and the tool checks them against the
  brief. Only articles dated within the period are analysed.

**Good brief:**

> Fiscal and monetary policy of Central and Eastern European economies
> during the first week of September 2012.

**Briefs that stop the run:**
- No period: "Fiscal policy in Eastern Europe."
- No year: "in the first week of September."
- A period outside the dataset's dates.

**Choosing the period.** A long period means many articles and a long run.
- Up to 60 articles in the period are all analysed.
- Above 60, the headlines are first screened and the 60 most promising are
  kept.
- If the estimated time exceeds 2 hours, the run stops before doing the
  work and asks you to shorten the period, or to raise the limit with
  `--max-hours`.

Example brief files are in `data/derived/test_datasets/briefs/`.

---

## 4. Running the tool

```bash
uv run my-analysis --dataset <file.parquet> --brief <brief.txt> [options]
```

| Option | Default | Meaning |
|---|---|---|
| `--server`, `--model` | `LLM_BASE_URL`, `LLM_MODEL` | model server and model name |
| `--text-col` | `Article` | column with the article text |
| `--max-candidates` | 60 | above this many articles in the period, headlines are screened first |
| `--max-hours` | 2 | if the estimated time is longer, the run stops before calling the model further |
| `--top-k` | 6 | number of articles in the Top report |
| `--out` | `results/runs` | where results go |
| `--work` | `data/derived/runs` | where intermediate data and model logs go |
| `--run-id` | `<today>_<brief-id>` | give the same id again to resume an interrupted run |

**Run time.** About 30 seconds per analysed article (60 at most), plus about
12 minutes for the final steps, plus about 26 seconds per 40 headlines when
screening runs. Measured on gemma4:12b with a Tesla M40 GPU; other hardware
will differ.

**Verified run.** On 2026-12-06 this test, on 40 Bloomberg articles,
completed in 31.7 minutes:

```bash
uv run my-analysis --dataset data/derived/test_datasets/bloomberg_small_40.parquet \
  --brief data/derived/test_datasets/briefs/cee_first_week_sep_2012.txt \
  --run-id test_e_small --out data/derived/test_runs/results --work data/derived/test_runs/work
```

Its results are in `data/derived/test_runs/results/test_e_small/`.

**At the end** the tool prints a summary in English: the status of each step,
the main counts, the total time and where the files are. If a step fails
that is not essential (evaluation, newsletter), the run continues; the Top
report is always delivered when ranking succeeded.

---

## 5. What you get back

Each run creates `results/runs/<date>_<brief-id>/`:

| File | What it is |
|---|---|
| `newsletter.md` | **the newsletter**, in English. Each sentence points to the extracted facts it uses, and the facts are listed at the end with their exact quotes |
| `top6_report.md` | **the Top 6 articles**, always produced when ranking succeeded: score 0–3, the reason for the score, a summary and the key facts of each relevant article, and the source link |
| `fallback_report.md` | only if the newsletter could not be written: the same articles with scores, reasons and summaries |
| `baseline_top6.csv` | the Top 6 of a simple keyword method, for comparison |
| `verification.md` | automatic checks of all outputs: errors, warnings, and items a person should review |
| `evaluation.md` | stability checks: repeated classification and a reworded brief. These show robustness, not accuracy |
| `screening.csv` | only when screening ran: every headline with its screening rating |
| `dataset_profile.json` | profile of your dataset |
| `brief.txt` | the brief used |
| `run_manifest.json` | settings, model, period found, counts, time and status of every step |

**Relevance scores:**
- **3:** the article's main subject is something the brief asks for, and
  every condition is met.
- **2:** the main subject, but a condition is only partly met, or a closely
  related subject.
- **1:** only a mention, or a condition clearly not met.
- **0:** not relevant.

Articles scoring 0 are listed in the Top report but not summarised. Every
article scoring 1 or more is summarised and goes into the newsletter.

The intermediate data of the run (labels, scores, extracted facts) and the
log of every model call (prompt, response, model, settings) are in
`data/derived/runs/<date>_<brief-id>/`.

---

## 6. How the repository is structured

```
.
├── README.md                    this file
├── plan.md                      project plan: question, hypotheses, method, evaluation
├── codebook.md                  the taxonomy used to classify articles
├── osservazioni.md              the 1,000 article observations the codebook was built from
├── AGENTS.md                    rules for the AI coding agent that built the project
├── mistakes.md                  mistakes found during development and how they were fixed
├── annotazioni_manuali_50.csv   the 50 articles prepared for hand annotation
├── pyproject.toml, uv.lock      dependencies and the `my-analysis` command
├── backup_root_pulita.zip       backup archive (not used by the code)
├── src/                         the code (see the table below)
├── data/
│   ├── README.md                dataset schema and description of every derived file
│   ├── raw/                     original data, never modified (the Bloomberg dataset)
│   └── derived/                 data produced by the code
│       ├── runs/                intermediate data of each run of the tool
│       ├── test_datasets/       small test datasets and example briefs
│       ├── test_runs/           test runs of the tool
│       ├── classifications/, rankings/   development runs of the classifier and ranker
│       ├── training*.parquet, testing.parquet, sample_400_gaussian_dates.parquet   data splits
│       └── annotazioni_50_etichettate_umano.CSV   human labels of the 50 articles
└── results/                     results meant to be read
    ├── runs/                    one folder per run of the tool (created on the first run)
    ├── newsletters/             newsletters from development runs
    ├── classification_eval_*.csv   classifier vs human labels on the 50 articles
    └── raw_profile.json         profile of the original Bloomberg dataset
```

### The code in `src/`, in the order the tool runs it

| Step | File | What it does |
|---|---|---|
| entry point | `my_analysis/__init__.py` | the `my-analysis` command; starts `12_run_pipeline.py` |
| orchestrator | `12_run_pipeline.py` | runs all steps, reads the period from the brief, estimates time, collects results |
| 1 | `02_cleaner.py` | checks the dataset schema, removes duplicate links |
| 2 | `11_screener.py` | screens headlines when the period has more than 60 articles |
| 3 | `03_classifier.py` | classifies each article with `codebook.md` (scope, topics, places, sectors, themes), with quotes |
| 4 | `04_ranker.py` | analyses the brief and scores each article 0–3 with quotes and reasons |
| 5 | `05_baseline_tfidf.py` | keyword (TF-IDF) ranking, for comparison |
| 6 | `08_evaluator.py` | stability checks; runs `07_verifier.py` (output checks) |
| 7 | `09_extractor.py` | extracts facts from the Top articles; writes the Top report |
| 8 | `10_writer.py` | writes the newsletter from the verified facts |

Two scripts are not part of a normal run:
- `01_profile_raw.py` profiles the original Bloomberg file.
- `06_evaluate_rankings.py` compares rankings with human relevance
  judgments (NDCG@10, Precision@10), for research.

Every step can also be run on its own: `uv run python src/<file> --help`.

---

## 7. Limitations to know

- **Built for English financial news.** The codebook and prompts assume
  English news in the style of Bloomberg. Other languages or genres will
  give poorer results.
- **Screening reads only headlines.** With more than 60 articles in the
  period, some relevant articles may be lost, and how many is unknown. This
  path has not yet been tested end to end on a full week.
- **Marginal articles appear in the newsletter.** Every article scoring 1 or
  more is included, even if it only touches the brief. Its score is shown
  next to its source.
- **The model is not always right.** The checks catch unsupported quotes,
  numbers and labels, but not every wrong judgment. On 50 hand-annotated
  articles the classifier gave more labels than a person
  (`results/classification_eval_by_dimension.csv`). Stability checks show
  consistency, not accuracy.
- **The text column.** The classifier always reads the `Article` column;
  `--text-col` affects the other steps.
