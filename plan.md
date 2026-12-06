# Financial News Classification and Ranking Agent — Project Plan

## 1. User, problem, and expected value

**Beneficiary:** a financial analyst or adviser monitoring a chosen sector, geography, or investment topic.

**Problem:** the volume of financial news makes it difficult to identify relevant articles efficiently. Simple keyword searches may miss semantically related stories and retrieve superficial matches.

**Proposed solution:** a reusable Python agent that classifies financial articles using a predefined codebook, ranks them against a natural-language brief, and checks its own outputs. It always provides a human-readable report of the top six source-identifiable articles. A source-grounded newsletter is an additional presentation format; failure or omission of newsletter generation must not prevent delivery of the ranked report.

**Value proposition:** identify relevant news while reducing the number of articles the user must read. This is a hypothesis to test, not a result already established.

## 2. Research questions and hypotheses

**Main question:** Does classification-informed AI ranking retrieve articles more relevant to a user's financial brief than a deterministic keyword baseline?

**Secondary questions:** How reliable are the predicted classifications compared with independent human labels? How well does the ranking align with human relevance judgments? Is it stable across paraphrased briefs and reordered input? Can the workflow run on another compatible dataset?

- **H1:** The classifier produces taxonomy-valid, evidence-supported labels with measurable agreement against independent human annotations.
- **H2:** The AI ranker, using predicted taxonomy labels *and* article text, improves relevance ranking over a keyword-based baseline.
- **H3:** Repeated classification, equivalent briefs, and shuffled article orders produce sufficiently stable predictions and rankings, with discrepancies explicitly reported.

**Falsification:** H2 is not supported if the AI ranker does not outperform the baseline on the prespecified primary metric. Any thresholds for agreement and stability must be fixed before viewing evaluation results; no success threshold is currently claimed as approved.

## 3. Dataset and preparation

The working corpus is historical Bloomberg financial news, approximately 446,000 records after earlier deduplication.

The dataset has been partitioned as follows:

1. **400 articles** selected separately through random sampling that takes the corpus distribution into account.
2. The remaining records randomly partitioned into **70% training/development** and **30% testing**.
3. **1,000 articles taken exclusively from the 70% training/development partition**, used to develop the taxonomy and codebook. They are separate from the 400 articles and the 30% testing partition.

The split is already established and will not be recreated. Existing sampling outputs and metadata will be preserved. `Training` refers to development data; no model fine-tuning is being claimed.

**Evaluation status — human annotation set:** classification is evaluated against **50 articles annotated by hand**. They were drawn at random (pandas `sample(n=50, random_state=42)`) from the 400-article sample and saved as `annotazioni_manuali_50.csv` in the project root; the file is documented in `data/README.md`. The classification research evaluation is limited to these 50 articles: the classifier is not run on the whole training partition.

- **Same input as the model.** The annotator sees only the headline and the first 500 characters of the article text, prepared exactly as the classifier receives them. Human and model therefore judge the same input, and agreement is measured on that input, not on full articles.
- **Annotations come first.** Annotations are made before any model label for these articles is seen. When the file was created, none of the 50 had been labelled by the model or appeared in `osservazioni.md`. The classifier will be run on them only after the annotations are complete.
- **Deviation from the course brief.** The written course brief specifies **200 manually annotated text items**. Using 50 is a **deviation from that requirement**. It will be disclosed as such in the results and the reflection, not described as meeting it.
- **Small sample.** With 50 items, many labels will have little or no support and per-label metrics will be unstable. Support counts will be reported with every metric, and labels with insufficient support will be identified explicitly (Section 8).
- **Documentation.** The number of completed annotations and the final evaluated subset will be documented.

Avoid modifying `data/raw/`. Do not commit proprietary full article text, personal credentials, or unnecessary identifying information.

## 4. Codebook and classification

**Operational reference:** `codebook.md` in the project root (`my-analysis/codebook.md`). Classification instructions are taken from the root codebook; no separate canonical taxonomy file is assumed.

The codebook defines multi-label article classification along four independent dimensions: `topics`, `geographies`, `sectors`, `structural_themes`, plus exactly one `financial_scope` value (`financial`, `non_financial`, `out_of_scope`).

Classification rules: use only defined labels; require supporting article text; do not infer from incidental mentions; apply the most specific supported category without redundantly assigning its parent; allow empty dimensions; use geography, sector, and structural-theme labels only when materially and explicitly supported. Classification is distinct from relevance to a particular brief.

The Python classifier must load **the project codebook**, request structured predictions with evidence, reject unknown labels and flag unverifiable evidence, and save article ID, predicted labels, supporting spans, prompt, response, model identifier, and execution metadata.

## 5. Query-specific ranking

**Inputs:** new compatible article dataset, natural-language brief, optional article date/URL metadata, and requested number of results (`top_k`, default **6**).

The ranker first **interprets/classifies the input brief using the same taxonomy as the article codebook**, identifying relevant topics, geographies, sectors, and structural themes while respecting the codebook hierarchy. This is a separate interpretation step, not a rerun of article classification. It then compares the brief's categories with each article's **saved predicted labels and original text**, assessing both category alignment and the substantive information conveyed. Missing or incorrect predicted labels must not automatically exclude an otherwise relevant article. Human reference labels must never be supplied to the ranker.

**Brief analysis.** Before any article is scored, the ranker extracts from the brief three explicit lists. Each item has a description, an exact quote from the brief that justifies it, and the corresponding codebook categories (possibly none):
- **Mandatory constraints (C1, C2, …):** conditions an article must satisfy to answer the brief at all, such as a region, a sector, a type of entity or a period. Only what the brief requires, not what it merely mentions.
- **Central priorities (P1, P2, …):** the information needs the brief is about. They are alternatives: an article can fully answer the brief by covering one of them in depth. At least one is required.
- **Preferred or alternative aspects (A1, A2, …):** things the brief would welcome but does not require.

**Relevance rubric (v3, adopted):**

- **3 — Highly relevant:** at least one central priority is a main topic of the article, and every mandatory constraint is met according to the text.
- **2 — Relevant:** a central priority is a main topic but a mandatory constraint is not fully met (only partly met, or not verifiable from the text); or a main topic of the article is closely related to a central priority without being it, with no mandatory constraint clearly violated.
- **1 — Marginal:** a central priority appears only as a mention, one item in a list, or background; or a central priority (or a closely related topic) is a main topic but a mandatory constraint is clearly not met.
- **0 — Not relevant:** every central priority is absent; at most generic words in common with the brief.

**Definitions:**
- **Main topic:** the headline and lead, or a substantial part of the text, are about it. An article can have more than one main topic. A single company, event or decision is enough; the article need not cover the whole brief, the whole sector or several companies.
- **Mention:** one item among others, a passing reference, or background.

**Rules of application** (for each article, before the score):
1. For each central priority, record `main_topic`, `related_main_topic`, `mentioned` or `absent`.
2. For each mandatory constraint, record `met`, `partly_met`, `not_met` or `unclear` (not verifiable from the text). Constraints are judged on the text; predicted labels are only signals.
3. The score follows from the best priority status:

   | Best priority status | Constraints | Score |
   |---|---|---|
   | `main_topic` | any `not_met` | 1 |
   | `main_topic` | all `met` | 3 |
   | `main_topic` | otherwise (some `partly_met` or `unclear`) | 2 |
   | `related_main_topic` | any `not_met` | 1 |
   | `related_main_topic` | otherwise | 2 |
   | `mentioned` | — | 1 |
   | all `absent` | — | 0 |

4. Preferred aspects never change the score level; they may be named in the rationale.
5. Predicted categories are signals, not evidence, and a missing predicted label never lowers the score. When the text contradicts a predicted label, or shows a brief-relevant fact the labels miss, the ranker lists it in `label_text_conflicts` in its output.
6. The rationale names the requirement ids that justify the score and says how each is met, for example "3: P2 (strategy) is the main topic; C1 (Europe) met; C2 (car/truck makers) met".
7. The evidence is an exact quote from the headline or text that supports the decisive requirement.

The ranker assigns the score itself. Python checks, and flags without correcting:
- that the score agrees with the rule applied to the recorded statuses;
- that the rationale names at least one requirement id;
- that the evidence and the brief quotes are verifiable.

The ranker directly assigns a 0–3 rating under this rubric, explicitly explaining how the predicted categories relate to the brief and citing evidence from the source text. There is **no approved 40/60 formula** or separately weighted fusion at present. Order articles by rating, using stable article IDs to break ties deterministically. Record brief ID, article ID, labels, rating, brief/category matches, rationale, evidence, and rank. A later, more granular tie-break may be designed on development data only. **Operational output:** return the **Top 6** articles by default (`top_k = 6`), or all candidates if fewer than six are available. Keep `top_k` configurable and save the complete scored ranking, including articles not selected, for comparison and verification.

## 6. Baseline and comparison

Use a deterministic, non-LLM **TF-IDF + cosine similarity** baseline. For each brief, represent the brief and candidate-article headlines/text with the same documented text-processing and TF-IDF configuration; rank articles by descending cosine similarity. Specify tokenization, text normalization, treatment of missing fields, vectorizer fitting scope, and any headline/text combination in the implementation and log the configuration. Break ties deterministically using stable article IDs.

The baseline takes **exactly the same original brief and candidate articles** as the AI ranker, without using AI-generated labels, AI brief interpretations, human relevance judgments, or LLM calls. Return **Top 6 by default**, keep `top_k` configurable, and retain all similarity scores and ranks in the stored output. Baseline similarity values do not need to be transformed to the AI's ordinal 0–3 scale.

The baseline is an independent comparison, not a component of the AI relevance score. During experimental development, compare the two **complete rankings** using independent human relevance judgments and the prespecified **NDCG@10 and Precision@10** metrics (Section 8). Differences between the two systems alone do not prove which is more accurate. The operational baseline remains runnable without any human labels.

## 7. Operational Verifier and robustness Evaluator

**No human labels are needed to run the operational agent.** The Verifier and Evaluator are part of the executable pipeline and produce auditable diagnostics on any compatible article dataset. Human annotations are reserved for a separate, optional research evaluation procedure.

### 7.1 Verifier — checks on all processed articles

Use deterministic Python checks wherever possible: valid input schema; row counts and reasons for drops; valid active labels in `codebook.md`; supported evidence spans present in the article text; scores in the 0–3 range; unique, traceable article IDs; failed model calls; missing or duplicate outputs; and correctly ordered ranking results. Flag apparent conflicts between the brief, score rationale, and evidence for closer review. Record failures and warnings rather than silently correcting unsupported outputs.

### 7.2 Evaluator — consistency and robustness without reference labels

The Evaluator (`src/08_evaluator.py`) runs automatically without human annotations. It reuses the saved classifier and ranker outputs and keeps new model calls to a small, bounded number. The model, API and parameters of every repeat are taken from the saved outputs, so repeats use exactly the original settings.

**Sample.** Checks 1 and 2 share one reproducible sample of at most **10 articles**, drawn with a fixed seed (42) from the candidates that have both a saved classification and a saved score. The sample is stratified so that the ranking check is informative: up to half come from articles with a saved score above 0, the rest from articles scored 0. The selection is saved with the results.

1. **Classification consistency.** Each sampled article is classified **once more** with the same model, parameters, prompt and codebook as the saved labels; the codebook version is checked by fingerprint. The two label sets are compared per dimension with **Jaccard similarity**, and the financial scope is compared too. A pair where both sets are empty is counted separately and kept out of the mean: it is agreement on absence, not evidence of accuracy. Labels present in only one of the two runs are reported as **unstable**.
2. **Ranking robustness to a paraphrase.** The brief is rewritten **once** with the same meaning, keeping every condition of the request. The paraphrase is generated by the model unless the user supplies one. Its brief analysis is compared with the original's (categories of constraints and priorities); if they differ, this is flagged, because ranking differences would then not be evidence of instability. The sampled articles are rated under the paraphrase and ranked with the ranker's own rule. The result is compared with the saved ranking of the same articles: **Top-6 overlap** (`k = min(6, sample size)`), entries to and exits from the top, rank changes and score changes. Ties are ordered by article id, so overlap among articles scored 0 says little; the number of articles scored above 0 is reported with it.
3. **Input-order stability.** Two checks are kept distinct:
   - **Python ordering (no model calls, all candidates):** the saved scores are shuffled with the seed and reversed, then re-ranked with the ranker's rule, and the result is compared with the saved ranking. This checks only the sorting and the deterministic tie rule.
   - **Model sensitivity to input order:** not run by default. The ranker rates each article in its own call, so the model never sees the other articles or their order. Re-rating in another order would measure the repeatability of the calls, not order sensitivity. An option re-rates the sample in shuffled order when this is wanted.
4. **Evidence and output verification (all candidates, no model calls).** The Evaluator runs the Verifier (7.1). It checks that categories are valid in `codebook.md`, scores are 0–3, quotes are present in the original texts, and ids and outputs are correct and complete. Doubtful explanations are reported as review flags, not as certain errors.

**Report.** The Evaluator writes a report with:
- the Jaccard similarities of the repeated classification and the unstable labels;
- the Top-6 overlap and rank changes under the paraphrase;
- the problems found and the articles that need attention;
- the number of articles verified and of additional model calls;
- the checks that were not run, with the reason (time or configuration: no server, an option set, a codebook changed since the saved labels).

Every new model call is logged with its prompt, raw output, model and parameters.

**Separation from the experimental evaluation.** The experimental evaluation with human annotations (NDCG@10 and Precision@10, Section 8) stays separate, and the Evaluator never requires human annotations.

**Limit of the claim:** high agreement, high top-k overlap and verified source quotations demonstrate consistency and traceability, **not ground-truth correctness**. Stability measures robustness, not semantic correctness: an AI system may repeat the same erroneous judgment. The operational report must never call its robustness metrics “accuracy” or claim that ranking outperforms the baseline without independent relevance judgments.

### 7.3 Extraction and optional newsletter

**Extractor** (`src/09_extractor.py`). The Extractor receives the ranker's **Top 6** and keeps its order and relevance scores.

**Which articles are processed:**
- Only articles with a relevance score **above 0** are processed.
- Articles with score 0, and failed ratings, are excluded from extraction. The ranking is not changed, and excluded articles are **not replaced** by articles from outside the Top 6.
- If fewer than six articles score above 0, only those are processed.
- If every Top-6 article scores 0, the extraction result is empty and this is stated explicitly.
- The numbers of articles received, excluded (with the reason) and processed are recorded.

**Which text is read.** The Extractor reads the **complete text** of each processed article, with the "To contact…" boilerplate removed:
- The text is sent in one model call when it fits the model's context.
- The context is chosen once per run. It stays at the value the other steps use (8,192 tokens) when the longest selected article fits, otherwise it uses the smallest larger size up to a configurable maximum (default 32,768 tokens). This costs no extra calls.
- Only an article longer than that maximum is split into parts at sentence boundaries, with one call per part. Items are merged without duplicate quotes and the summaries are joined.
- For every article the Extractor records the characters in the article, sent and not analysed, the number of parts, and a warning if the server reports far fewer prompt tokens than were sent.

**What is extracted** from each processed article:
- the central event;
- the entities involved;
- dates, places and numerical data;
- financial implications;
- a short factual summary that preserves the article's meaning.

**Rules for the extracted content:**
- Each item is tied to the article id and to an exact quote from the text. Quotes are checked against the **complete original article** (headline and full text as stored), with the same matching rule as the classifier.
- Each item is marked as a **fact**, **forecast**, **opinion** or **uncertain** information.
- Nothing is inferred from outside the text. Information the article does not give is listed explicitly as not available.
- Extraction is in English, the language of the sources.
- Items whose quote cannot be verified are kept but flagged, and the Writer must not use them as verified facts.
- The model, prompts, responses and errors are logged.
- Results are saved as structured JSON for the Writer, with ids, scores and source references.

**Writer** (`src/10_writer.py`). The Writer assembles the extracted facts into a concise, source-grounded **English** newsletter tailored to the original brief. It preserves relevance order and traceability, and must not add unsupported facts or change the selection.

**Which articles.** Only the articles the Extractor processed are used: from 0 to 6, in the ranker's order. The Writer checks that they belong to the Top 6 and are not among the excluded ones. No article is added, recovered or reordered.

**Traceability:**
- The model receives only the extracted facts whose quote was verified, numbered per article (A1-F1, A1-F2, …). Unverified items never reach it.
- In one call it writes the newsletter sentence by sentence: a short introduction, one section per article with an informative title, and an optional conclusion only when the facts support it.
- Every sentence lists the ids of the facts that support it.
- Forecasts, opinions and uncertain items must keep their nature (expectation, attribution, unconfirmed). There is no investment advice and no sensational tone.

**Checks in Python.** These flag problems; they never fix content silently:
- the sections cover exactly the processed articles, in ranker order; a missing article gets a section built only from its verified facts, and it is marked;
- every fact id exists and belongs to the section's article; a sentence without supporting facts is marked unsupported;
- every number in a sentence appears in the cited facts;
- a sentence citing only forecasts, opinions or uncertain items uses hedging or attribution wording;
- there is no investment-advice or sensational wording;
- introduction or conclusion sentences that link several articles are flagged for review;
- fact ids written inside the sentence text are moved to the sentence's fact list, and this is recorded.

**Output.** `newsletter.md` puts each sentence with its fact ids, a source line per article (headline, date, relevance score, URL), and an Evidence appendix listing every cited fact with its kind and exact quote. Flagged sentences stay visible, marked ⚠. `newsletter.json` holds the structured result, the facts, the prompt and the raw response. The model call is logged.

**Special cases:**
- With 0 processed articles, no model is called, and the output states that no relevant news was found for the brief.
- If generation fails, a fallback report lists the available articles with their scores, the ranker's rationale, the extracted summary and the source.

**A useful final output is mandatory.** The pipeline always saves a readable **Top-6 report**, generated deterministically by the Extractor step without a model call. For each Top-6 article it shows:
- the rank, headline, date, relevance score, ranker rationale and source reference;
- for articles scoring above 0, the source-grounded summary and key facts;
- for articles scoring 0, the mark "not relevant, not extracted".

If every article scores 0, the report says so explicitly. If the optional newsletter is disabled or fails, the Top-6 report is still delivered; structured JSON alone is not considered a sufficient user-facing result. The Verifier flags claims without support in the referenced article. Newsletter presentation is downstream of selection, not the primary research metric.

## 8. Separate experimental evaluation during development

Human labels are **not inputs to the operational Verifier or Evaluator** and are never required for a new dataset. They are collected only to independently measure how often the AI is actually correct during the research and development phase.

**Classification research evaluation:** on the **50 hand-annotated articles in `annotazioni_manuali_50.csv`** (Section 3), compare predicted multilabel assignments against the independently prepared manual labels. Use precision, recall, and micro/macro F1, by dimension and support count. Rare labels with insufficient support must be identified explicitly; with 50 items this will apply to many labels.

**Ranking research evaluation:** select one or two briefs and manually score prespecified article–brief pairs from 0 to 3 before seeing AI or baseline scores. Compare AI ranking with the keyword baseline on the identical article set using **NDCG@10** (primary when at least 10 judged candidates exist) and **Precision@10** (human scores 2–3 are considered relevant); optionally report Spearman correlation with attention to score ties.

The operational **Top-6 robustness** tests from Section 7 also run during development; **Top-10** metrics here assess retrieval quality rather than the length of the user-facing selection. Fix stability thresholds and evaluation criteria **before** examining held-out outcomes. Independently recompute at least one key reported number and document discrepancies and limitations.

The 400-item sample, the 30% test partition, and the two weekly case studies have distinct roles. Do not mix the 1,000 codebook-development articles into independent evaluation. The course brief specifies **200 manually annotated items**; the classification evaluation uses **50** (Section 3). This must be disclosed as a deviation, not described as meeting the requirement. Human relevance judgments for ranking (above) are a separate annotation task.

## 9. Two one-week case studies — planned

Select **two separate periods of seven consecutive days** from an eligible portion of the historical corpus, with enough articles to construct useful news selections. These weeks have **not yet been selected**.

Select using a reproducible procedure based on publication dates and article counts (not AI predictions or apparent ranking success). Record the selection criteria, date ranges, number of candidates, article IDs, and intended brief for each period. Evaluate ranking against independent human relevance judgments on a prespecified, manageable subset. A readable Top-6 selection must be generated for each week; a coherent newsletter may additionally be generated as a demonstration.

## 10. Executable agent and reproducibility

Provide a **single tested Python command** that accepts at minimum input dataset path, text-column name, free-text brief, model identifier, and output directory. Other metadata columns must be configurable or optional. The program performs cleaning, classification, AI ranking (Top 6 by default), independent TF-IDF baseline ranking, verification, bounded robustness evaluation, and human-readable Top-6 report generation without needing Claude Code or OpenCode at runtime. Extraction and newsletter writing can be added downstream; failure of newsletter generation must not suppress the Top-6 report. Human labels are not expected for normal use; if separately supplied during development, an optional research evaluation can calculate accuracy-related metrics.

**The command.** `uv run my-analysis --dataset <file.parquet> --brief <brief.txt>`, run from the project root, with options for the text column, the model and the output folder (`src/12_run_pipeline.py`). The operator supplies:
- a **new dataset** each time: a Parquet file with the Bloomberg columns of `data/README.md`;
- a **brief** written in plain English text, which must contain a time indication.

Its size and period cannot be known in advance, so the command checks them on every run.

**Steps, in order:**
1. **Schema check and dataset profile.** `02_cleaner.py` checks the dataset against `data/README.md` and removes duplicate links. If the schema does not match, the run stops. The profile records rows, date range, duplicates, empty texts and text lengths.
2. **Period of the brief.** One model call turns the brief's time indication into start and end dates, with the exact quote. Python checks the quote and the dates. If there is no usable time indication, or the period does not overlap the dataset's dates, the run stops with a clear message and makes no further calls.
3. **Candidates and time estimate.** The articles dated within the period are the candidates. Before any further model call, the command estimates the run time from measured per-step times.
   - With 0 candidates it stops.
   - If the estimate exceeds the time limit (default **2 hours**, option `--max-hours`), it stops and explains: the candidates in the period, the estimate, and the advice to narrow the period in the brief or raise the limit. No articles are dropped silently.
4. **Headline screening** (`11_screener.py`), only when there are more than **60** candidates (option `--max-candidates`).
   - The model reads only the headlines, about 40 per call, and rates each one 2 (likely relevant), 1 (possibly relevant) or 0 (unrelated).
   - Up to 60 candidates with a rating of 1 or 2 are kept, ordered by rating, then by TF-IDF similarity to the brief, then by article id.
   - Headlines whose call fails, or that the model leaves unrated, count as 1 and are flagged.
   - **Limit:** screening sees only the headline, and without human judgments it is unknown how many relevant articles it loses.
5. **Classification, ranking and baseline:** classifier (Section 4), AI ranker v3 (Section 5) and TF-IDF baseline (Section 6) on the candidates.
6. **Evaluator, once per brief** (Section 7.2). It includes the Verifier (7.1).
7. **Extraction, Top-6 report and newsletter** (Section 7.3).
8. **Summary.** A final summary in English is printed: status of each step, counts, time, and where the files are.

**Failures.** If an essential step fails (dataset, period, classification of every candidate, ranker), the run stops with a clear message. If a non-essential step fails (evaluation, newsletter), the run continues. The Top-6 report is always delivered when the ranking succeeded. Re-running the same brief on the same day resumes the same run, and finished model calls are reused.

**Outputs:**
- **User-facing results** go in `results/runs/<date>_<brief-id>/`:
  - `newsletter.md`, and `fallback_report.md` if the newsletter fails;
  - `top6_report.md`;
  - `baseline_top6.csv`;
  - `verification.md`;
  - `evaluation.md`;
  - `screening.csv` when screening ran;
  - `dataset_profile.json`;
  - `run_manifest.json`, with the settings, model, period, counts, time and status of each step, and the list of files.
- **Intermediate data** (labels, scores, extractions, model-call logs) goes in `data/derived/runs/<date>_<brief-id>/`.

Place executable modules in `src/` and document their execution order. `README.md` must give a real command verified on a sample dataset, dependencies, model/provider setup, input schema, output paths, and known limitations.

**Classification model:** `gemma4:12b`, a Gemma 4 model with 11.9B parameters in GGUF format, quantized Q4_K_M. It is served by Ollama (llama.cpp runner) on a remote server with an NVIDIA Tesla M40 GPU.

`src/03_classifier.py` calls it through the native Ollama chat API (`/api/chat`) with these settings:
- temperature 0 and seed 42;
- `num_ctx` 8192;
- thinking disabled;
- output constrained by a JSON schema built from `codebook.md`.

The server address and model name are passed at run time through environment variables (`LLM_BASE_URL`, `LLM_MODEL`, `LLM_API=ollama`) and are not stored in the repository. Every call is logged with its prompt, raw response, model name and parameters.

**Ranking, screening, extraction and newsletter model:** the same `gemma4:12b` with the same settings (temperature 0, seed 42, native Ollama API, thinking disabled). The context is 8,192 tokens, raised by the Extractor and Writer only when a prompt needs it.

Model choices and relevant settings should be recorded **before model predictions are inspected**, with prompts and responses logged for reproducibility. The coding assistant's model is not automatically the model used by standalone Python.

## 11. Deliverables and error tracking

One GitHub repository containing working code, `README.md`, `error_analysis.md`, and a one-page `reflection.md`, with supporting results. Evaluation weights: Analysis 50%, Reflection 30%, Verification 20%.

`mistakes.md` records **actual observed** mistakes, how each was discovered, the correction, and the independent check. Proposed risks, unresolved methodological choices, and computational constraints belong in this plan or the final limitations, **not** as invented errors.

**Change control:** date and explain substantive changes to the codebook, model, scoring rubric, ranking method, or test protocol; do not tune these on held-out outcomes.
