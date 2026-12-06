# AGENTS.md

Rules for any agent working in this repository.

- Never modify anything in `data/raw/`.
- After every filter, merge or drop, print the number of rows and the reason.
- Every number in a write-up comes from a file in `results/`; name the script that made it.
- Follow `plan.md`. Ask before changing anything in it, and list every analysis choice you make.
- Fix random seeds, and log the prompt, output and model name of every model call.
- No causal claims unless the design supports them. Say "I am not sure" when you are not.

Before processing any dataset, the agent MUST read `data/README.md`.

The README documents the expected dataset schema, including:
- Column names
- Column meanings
- Data types
- Units of measurement
- Valid values and constraints

Testing datasets should follow the same schema as production datasets.

If a testing dataset intentionally differs from the production schema,
the differences must be explicitly documented.

## Do

- **Ask before creating files.** Ask before creating any file, script or
  folder the user did not request, even when a rule here seems to call for
  it.
- **Run one-off jobs as commands.** One-off jobs (samples, splits, exports)
  are run as commands. Only the reusable pipeline goes into `src/`,
  numbered in the order it runs.
- **Document every derived file.** Record each new file in `data/derived/`
  in `data/README.md`: how it was made, the seed, the row counts, and any
  difference from the raw schema.
- **Record every mistake.** As soon as a mistake is found, record it in
  `mistakes.md`: what went wrong, how it was found, and what was done.
- **Check numbers and dates before stating them.** Compute them, or quote
  them from a file or a script's output.
- **Ask questions plainly.** Use plain language, concrete examples from the
  data, and lettered options the user can answer in one line.
- **Test a model on a small sample first.** Before running a model on many
  items, run it on about 100, measure the time per item, and review the
  output for systematic errors before scaling up.
- **Check that the prompt fits.** Make sure the model's context window
  holds the whole prompt: compare the prompt tokens the server reports with
  the prompt's size.
- **Validate model output in code.** Check it against closed lists
  (codebook ids, ISO 3166-1 codes), not only through instructions in the
  prompt.
- **Fingerprint each labelling run.** Cover prompt, schema, model and
  parameters, and never mix labels from different fingerprints in one
  output.
- **Run long jobs detached.** Use `setsid nohup`, unbuffered output, a log
  file and the ability to resume, so they survive the end of a chat
  session.
- **Use the project environment and check that tests ran.** Run every
  Python command with the packages it needs (`uv run --with …`). Before
  trusting a test result, check that the test really used its inputs, for
  example that a corruption step ran.
- **Check two-part proposals against each other.** When a proposal has two
  parts that must agree (a scale and its rules, a definition and its code),
  compare them before presenting it.
- **Put user-facing outputs in `results/`.** Reports and newsletters go in
  `results/`. Intermediate data (labels, scores, extractions) goes in
  `data/derived/`.
- **Archive before changing a fixed method.** When a rubric or prompt
  changes, keep the previous run under a versioned folder name and compare
  old and new on the same inputs.

## Don't

- **Don't treat AI labels as ground truth.** This includes an AI's review of
  AI labels. Accuracy is measured only against independent human
  annotations (codebook rule 9).
- **Don't let the classifier infer from outside the text.** No sectors from
  company names, no structural themes for single events, no topics that are
  only mentioned.
- **Don't send an Ollama prompt longer than the server's default context**
  through the OpenAI-compatible endpoint. Use the native API with `num_ctx`.
- **Don't keep an analysis choice silent.** List it in the reply and, when
  it is lasting, in the relevant README or codebook.
- **Don't change `plan.md`, `codebook.md` decisions or `data/raw/` without
  asking the user.**
- **Don't treat an earlier approval as approval for a new change.** Every
  new change to `plan.md` or to a method needs its own explicit approval.
- **Don't present a check on development examples as an improvement.**
  Results on the examples used to tune a method are regression checks, not
  evidence of improvement.
