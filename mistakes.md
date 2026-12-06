# mistakes.md

This file records where the agent (Claude Code, model `claude-opus-5-5`) or
a tool it built went wrong, how the mistake was found, and what was done
about it. Newest entries go at the bottom of each section.

## Process mistakes by the agent

| Date | Mistake | How it was found | Fix / status |
|---|---|---|---|
| 2026-12-05 | Created files nobody asked for (`profile_raw.py`, `results/raw_profile.json`) while updating `data/README.md`. | The user asked why the script existed. | The user chose to keep them. The script was moved to `src/01_profile_raw.py`. Rule added to AGENTS.md: ask first. |
| 2026-12-05 | Put a one-off job (the 400-article Gaussian sample) in `src/` as `02_sample_gaussian_dates.py`. | The user said one-off jobs must not have a script in `src/`. | Script removed. The method is documented in `data/README.md`. |
| 2026-12-05 | Gave the wrong centre of the Gaussian in a question to the user: 2010-05-24 instead of 2010-05-09. | The agent's own later computation. | Corrected in the next message. |
| 2026-12-05 | Asked the user questions that were hard to understand (terse, no examples). | The user asked for them to be rewritten. | Questions were rewritten with examples and lettered options. |
| 2026-12-05 | Some example ids in `codebook.md` did not support their class. Example: #0294 cited as a renewables sector example, although its text never names the industry. | The agent's own check of every cited id against its headline and text. | Four weak examples replaced. |
| 2026-12-05 | Said the codebook had "50 topic classes". It has 43 leaf classes plus 9 parents. | The classifier's dry-run counted the ids. | Corrected in the next message. |
| 2026-12-05 | The first classifier test used Ollama's OpenAI-compatible endpoint, whose default context is shorter than the prompt (about 5,000 tokens). Every call failed with "HTTP 400: the prompt is longer than the context length". The script also hid the server's error text. | First run against the real server. | The script now uses the native Ollama API with `num_ctx` 8192, shows the server's error text, and warns when the server reports far fewer prompt tokens than were sent. |
| 2026-12-05 | The classifier's resume check compared only the prompt, not the model or parameters. Labels from different settings could have been mixed in one file. | The agent's own review of the script. | The fingerprint now covers prompt + schema + model + API + parameters. |
| 2026-12-05 | The 100-article run was started as a child of the chat session, so closing the session would have killed it. Its log stayed empty because Python buffers output written to a file. | The user asked to close the session. | Restarted with `setsid nohup` (resume skipped the 27 done) and with `PYTHONUNBUFFERED=1`. |
| 2026-12-06 | `03_classifier.py` accepted any two upper-case letters as a country, so "EU" was kept as a geography. | Review of the 100-article run. | The script now uses the official ISO 3166-1 alpha-2 list (249 codes) in the JSON schema and in validation. "EU" and "UK" are rejected. |
| 2026-12-06 | Did not document new derived outputs (`classifications/`, `rankings/`, the human-annotated CSV) in `data/README.md` when they were created. | The agent noticed while writing the ranker documentation. | All documented; the AGENTS.md rule already required it. |
| 2026-12-06 | Proposed rubric v3 with a level-1 definition in the scale that did not match the level-1 rule. | The user. | Aligned before implementation. |
| 2026-12-06 | Tried to write a second rubric change (v3 draft) into `plan.md` and `src/04_ranker.py` with only the approval given for v2. | The permission system blocked the edit. | Asked the user; v3 was applied only after explicit permission. |
| 2026-12-06 | The first corruption test of `07_verifier.py` ran the corruption step with the system Python, which has no pandas. The step failed, the verifier checked intact copies, and its clean result could have been read as a passed test. | The agent read the error in the output. | Re-run with the project environment; all 10 corruptions were then detected. |
| 2026-12-06 | `08_evaluator.py` compared NaN with None when counting articles identical in every dimension, so the count would always have been wrong. | The agent's review of the code before the first real run. | Fixed with `pd.isna` before any result was produced. |

## Classifier errors (gemma4:12b, prompt v1 `315c9ac18089`, thinking off)

All found on 2026-12-06 in the 100-article test run
(`data/derived/classifications/training_clean_sample100/`, random sample with
seed 42 from `training_clean.parquet`). This was a review by the agent, **not
by a person**: it is not a measure of accuracy (codebook rule 9).

| Error | Examples (headline) | Why it is wrong |
|---|---|---|
| Sports and lifestyle labelled `non_financial` with `general.public_policy_and_society`. Only 2 of 8 sports articles became `out_of_scope`. | "LeBron James to Sign With Miami Heat"; "NFL Team Owners Meet With Players in Contract Talks"; "Serena Williams May Face U.S. Open Ban"; "NHL, Players Union Meet"; "Fangio Mercedes Racer Sets $29.7 Million Auction Record"; "Wii Games Boost Performance of Trainee Surgeons" | Codebook decision D2: sports, lifestyle and studies are `out_of_scope`. |
| Sectors with no evidence in the text. | Hong Kong short-selling table → `technology.software_internet`; Dubai GDP → `consumer.retail`; Turkish bonds and lira → `financials.banks`; LeBron James → `consumer.leisure_travel_gaming`; "QISDA CORP February Sales" → `technology.hardware` (name only) | Rule 6 and choice H: a sector only when the text states the industry and it matters. |
| Structural themes for single events. | Gupta insider case → `crisis_legacy_and_bailout_exit`; Iran tanker fleet → `resource_nationalism`; South Korea creative economy → `china_rebalancing_and_slowdown` | Rule 7: a theme only when the text discusses a long-term trend. |
| Odd or invalid geographies. | Fangio auction → `QA`; franc and EU bank tests → `EU` | Rule 5; "EU" is not a country code. |
| Too many topics on market wraps. | "S&P 500 Rises to 5-Year High" → adds `corporate.shareholder_returns` and `corporate.m_and_a` | Codebook choice D: label a cause only when it is discussed, not just named. |

**Response:** prompt v2 adds a "Key reminders" block that restates these
rules, plus the codebook's worked examples. The same 100 articles were re-run
in `data/derived/classifications/training_clean_sample100_v2/` to compare.

**Result of v2** (2026-12-06, same 100 articles, prompt v2, gemma4:12b,
thinking off). Counted from the two `labels.jsonl` files with an inline
command; the counts are not stored in `results/`.

| Measure | v1 | v2 |
|---|---|---|
| `out_of_scope` articles | 2 | 5 |
| Articles with a sector | 75 | 50 |
| Articles with a structural theme | 20 | 12 |
| Topics per article | 1.67 | 1.48 |
| Invalid labels | 0 | 0 |

**Fixed in v2:**
- LeBron James, Serena Williams and the Wii study are now `out_of_scope`.
- The sectors on Hong Kong short selling, Dubai GDP, Turkish bonds and
  QISDA are gone.
- The Gupta theme is gone.
- "EU" became `euro_area`.

**Still wrong in v2:**
- "NFL Team Owners Meet With Players in Contract Talks", "NHL, Players Union
  Meet" and the "Fangio Mercedes" auction are still `non_financial` +
  `general.public_policy_and_society`. The auction is also still labelled
  `QA`.
- "S&P 500 Rises to 5-Year High" still has `corporate.shareholder_returns`,
  `corporate.m_and_a` and two sectors.
- "Iran Tanker Owner…" is still `resource_nationalism`.
- "South Korea Can't Just Order Up Creative Economy" is still
  `china_rebalancing_and_slowdown` and has two sectors.

## Classifier errors on the 50 hand-annotation articles (prompt with evidence `d6d787ddd224`)

Run on the 50 articles of `annotazioni_manuali_50.csv`
(`data/derived/classifications/annotazioni_manuali_50/`): gemma4:12b,
thinking off, about 14.3 s per article, 0 failed calls, 0 invalid labels.

**How it was found:** the script's evidence check. The model gave 210
evidence phrases; 14 were not found in the text the model received. The
agent looked at those 14 phrases (not at the labels) to find the cause.

| Count | Error | Comment |
|---|---|---|
| Most (mainly `financial_scope`) | The model joined real fragments of the text with "..." or skipped words, so the phrase as a whole is not in the text. | The fragments are genuine, but the phrase is not a word-for-word copy, so the flag is correct. |
| A few | The phrase was not taken from the article: once a piece of the codebook, once the reason code `no_evidence` given as the evidence of an assigned label, and some slightly edited phrases. | Genuine evidence failures. The labels concerned are unsupported. |

**Status:**
- The labels were kept and listed in `unverified_evidence`, as plan
  section 4 requires.
- Details per article are withheld until the human annotation is finished,
  so they cannot influence it (codebook rule 9).
- **User decision (2026-12-06):** fragments joined by an ellipsis count as
  verified when every fragment comes from the article, in order.
  Implemented in `03_classifier.py`, and applied to the saved responses with
  `--reverify` (no new model calls; labels unchanged).
- **Agent mistake found while doing this:** the evidence check did not
  handle two Bloomberg text artefacts, so it wrongly flagged correct quotes:
  - line-break hyphens ("interest- rates" vs "interest-rates");
  - quote marks that the model dropped (`"soft skills"` vs `soft skills`).

  **How it was found:** by reading the evidence that was still unverified
  after the ellipsis rule. **Fix:** both are now normalised away. In the
  first report to the user the agent also said 6 genuine failures remained;
  the correct number is 5.

**Final result:** 5 of 210 evidence phrases unverified, in 5 articles, all
genuine model failures. 7 articles have evidence verified as ordered
fragments.

## Classifier errors found by comparison with the human labels (50 articles)

**How it was found:** a one-off comparison of
`data/derived/classifications/annotazioni_manuali_50/labels.jsonl` with
`data/derived/annotazioni_50_etichettate_umano.CSV` (2026-12-06). The
criteria were fixed before computing. The results are in
`results/classification_eval_*.csv` (no script kept, by user decision: one-off
job).

- **Scope.** 7 of 50 articles differ. The main pattern: 4 articles the
  annotator marked `out_of_scope` were labelled `non_financial` by the model.
  - Three are management or career advice columns ("4 Tips for Efficient
    Succession Planning", "How Entrepreneurs Should Handle Succession",
    "Corporate Ethics Isn't About Rules…"). The model gave them
    `general.public_policy_and_society`, although codebook D2 puts
    management and career advice in `out_of_scope`.
  - One is a crime report ("Conn. State Police Says Victims…").

  This repeats the v1/v2 problem with `general.public_policy_and_society`.
- **Over-labelling.** In every dimension the model gives more labels than
  the annotator: precision is lower than recall.
  - Structural themes: 8 predicted, 4 human; micro F1 0.333.
  - `macro.growth_and_activity`: 6 predicted, 2 human.
  - `US`: 16 predicted, 10 human.

**Status:** recorded, not yet acted on. Any change to the prompt or codebook
must not be tuned on these 50 articles if they are also used to report the
final evaluation (plan section 11, change control).

## AI ranker: scores squeezed to 0 and 2 (rubric v1)

**What went wrong:** on the technical test brief ("Earnings, results and
strategy of European car and truck makers", 50 candidate articles), the
ranker with the original rubric of `plan.md` section 5 never used 1 or 3.
- 47 articles scored 0 and 3 scored 2.
- Scania (new plant as orders rise), Volkswagen (management reorganisation
  amid the Porsche merger) and a German equity preview listing BMW, Daimler
  and Volkswagen all got 2.

**How it was found:** the user looked at the top 6 and said they would give
Scania 3, Volkswagen 3 and BMW 1 (2026-12-06). These judgments were given
after seeing the ranking: they are development feedback, not an independent
evaluation.

**Cause (agent's analysis):**
- The rubric had no operational line between 2 ("a meaningful aspect") and
  3 ("central need, concrete information").
- It had no rule for a subject that is only mentioned (an item in a list).

**Fix (rubric v2, approved by the user and written into `plan.md` section 5):**
- An anchored 0–3 rubric based on whether the brief is the article's main
  subject, only mentioned, or absent; whether the essential categories are
  met; and whether there is concrete information.
- Decision steps recorded by the model before the score.
- A Python consistency check that flags, without correcting, scores that
  disagree with those steps.

**Caveat:** the new rubric was written with these three articles in view, so
results on them are optimistic.

**Result of rubric v2 (agent mistake):** it was worse. The four articles
above 0 all got 1, including Scania and Volkswagen; there were 0
inconsistent scores. Both causes are in the agent's wording of the rubric:

1. **"Main subject" was read too narrowly.** The model marked Scania and
   Volkswagen as `mentioned_only` because each is "a single company …
   rather than a broad overview of the European sector". The rubric did not
   say that one company within the brief's scope can be the main subject.
2. **"Every essential category is met" was conjunctive.** The brief
   interpretation marked both `corporate.earnings_and_guidance` and
   `corporate.strategy_and_operations` as essential, so an article about
   strategy alone could never reach 3. Within one dimension these
   categories should be alternatives.

**How it was found:** by reading the intermediate judgments saved in
`data/derived/rankings/brief_328f7e8197/ai_ranker/scores.jsonl`.

**Status:** the user revised the v3 proposal before approving it:
- several main topics are allowed;
- no rigid AND across dimensions: the brief is first analysed into mandatory
  constraints, central priorities and preferred aspects;
- one central priority in depth can earn 3;
- conflicts between the text and the predicted labels are reported;
- the rationale must name the requirement ids;
- a clearly violated constraint gives 1.

The agent also aligned the definition of level 1 between the scale and the
rules, which had diverged in its proposal. v3 was written into
`src/04_ranker.py` and `plan.md` section 5 with the user's explicit
permission.

**Result on the same brief** (same model and parameters; v1/v2 reused):
- Scania 3, Volkswagen 3, BMW/Daimler 1: identical to the user's judgments
  (v1: 2/2/2; v2: 1/1/1).
- 0 inconsistent scores; 0 unverified quotes; 0 rationales without a
  requirement id; 12 articles with label–text conflicts listed.
- This is a regression check on three articles that shaped the rubric, not
  evidence of a general improvement.

## Extractor: contradictory "not available" lists

**What went wrong:** in the first real runs of `src/09_extractor.py`
(2026-12-06, gemma4:12b), the model's `not_available` list contradicted its
own extracted items in 4 of 5 articles. For "Slowing Polish Economy…" it
claimed entities, numbers and financial implications were not available,
then extracted all three with verified quotes. The report showed the wrong
list, and the Writer would have read it as fact.

**How it was found:** the extractor's consistency check flagged it; the agent
read the reports.

**Fix:**
- The model's list is kept as `not_available_claimed`.
- `not_available`, which the report and the Writer use, leaves out any type
  for which verified items were extracted.
- The contradiction stays flagged.

Both briefs were re-run.

**Known remaining limit:**
- A type the model wrongly calls missing and also fails to extract cannot be
  detected.
- The summary is checked for at least one verified supporting quote, not
  one per sentence. For example, a Scania summary sentence about Volkswagen's
  board seats is in the text but not covered by its quotes.

## Extractor: needless 4,000-character limit (agent mistake)

**What went wrong:** the agent recommended reading "the first 4,000
characters" and implied it was close to what fits in the model's context.
In fact, with `num_ctx` 8192 about 21,800 characters of text fit in one
call.
- 2 of the 5 extracted articles were truncated: "Slowing Polish Economy…"
  lost 3,319 of 7,319 characters, and "How Governments Can Boost
  Consumption" lost 1,210 of 5,210.
- Across the de-duplicated dataset, 20.8% of articles are longer than
  4,000 characters.
- Quotes were also checked against the truncated text, not against the
  complete original article as `plan.md` states.

**How it was found:** the user questioned the limit; the agent then measured
text lengths, tokens per character and the context capacity (2026-12-06).

**Fix (approved by the user):**
- The full text goes into one call when it fits the context.
- A larger context is used for the run only when needed.
- The text is split into parts only beyond the maximum context.
- Quotes are always checked against the complete original article.
- Coverage (characters sent and not analysed) is recorded per article.

## Extractor full-text change: two bugs found by the agent's own test

**How they were found:** an end-to-end test with a mock server and an
artificially small context (2026-12-06). It hung until its timeout and had
interrupted the session once. A traceback located both bugs.

1. **The maximum context was ignored** when it was not one of the standard
   values. With `--num-ctx-max 4096`, the run stayed at 2048 tokens although
   4,287 were needed.
2. **`split_text` looped forever** when the context left a negative number
   of characters for the text.

Neither bug could trigger with the real settings: `num_ctx` 8192 is enough
for the selected articles.

**Fix:**
- The maximum is always one of the candidate context sizes.
- `split_text` refuses parts under 1,000 characters.
- The article is then recorded as failed, with a clear message, instead of
  hanging.

## Writer: false "unsupported number" flags (agent mistake)

**What went wrong:** in the first real runs of `src/10_writer.py`
(2026-12-06), the model also wrote the fact ids inside the sentence text, for
example "… orders from that country [A1-F1]". The agent's number check read
the digits of the ids as numbers missing from the facts. Almost every
sentence was flagged (11 and 14 flagged sentences), and the references
appeared twice.

**How it was found:** the agent read the first generated newsletter.

**Fix:**
- Ids written in the text are moved into the sentence's fact list, and this
  is recorded.
- The prompt now says to put ids only in the fact list.

Both newsletters were regenerated (2 calls).

## Newsletter saved in the wrong folder (agent mistake)

**What went wrong:** `src/10_writer.py` saved the newsletter in
`data/derived/rankings/<brief-id>/<run>/newsletter/`. The newsletter is a
user-facing result, and the project layout (README.md) puts results in
`results/`.

**How it was found:** the user could not find the folder (2026-12-06).

**Fix:**
- Both newsletters were moved to `results/newsletters/<brief-id>/`.
- The Writer's default output folder was changed to that location.
- `data/README.md` was updated.
- A rule was added to AGENTS.md.
