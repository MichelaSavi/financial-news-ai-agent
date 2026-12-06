"""Run the whole news-analysis agent on a new dataset and a brief (plan.md section 10).

    uv run my-analysis --dataset <file.parquet> --brief <brief.txt> [options]

Run from the project root; the server address and model come from LLM_BASE_URL and
LLM_MODEL, or from --server and --model. LLM_API defaults to "ollama" (native API),
LLM_NUM_CTX to 8192, LLM_THINK to false.

Steps (each one is an existing script, called through its main()):
 1. 02_cleaner.py    schema check against data/README.md, duplicate links removed; dataset profile
 2. period           one model call: the brief's time indication -> start/end dates + exact quote,
                     checked in Python; stop if missing, invalid or outside the dataset's dates
 3. candidates       articles dated within the period; time estimate before further model calls;
                     stop with an explanation if 0 candidates or if the estimate exceeds --max-hours
 4. 11_screener.py   only if candidates > --max-candidates (default 60): headline screening
 5. 03_classifier.py, 04_ranker.py (rubric v3), 05_baseline_tfidf.py
 6. 08_evaluator.py  once per brief; includes 07_verifier.py
 7. 09_extractor.py  Top-6 extraction and Top-6 report; 10_writer.py newsletter in English
 8. summary          printed in English; run_manifest.json

Essential steps (1-3, classification, ranking) stop the run when they fail; evaluation and
newsletter failures do not. Re-running the same brief on the same day resumes the same run.

Outputs
    results/runs/<YYYY-MM-DD>_<brief-id>/      newsletter.md (or fallback_report.md), top6_report.md,
        baseline_top6.csv, verification.md, evaluation.md, screening.csv (if screened),
        dataset_profile.json, run_manifest.json
    data/derived/runs/<YYYY-MM-DD>_<brief-id>/ intermediate data and model-call logs of every step
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import importlib.util
import json
import os
import shutil
import sys
import time
from pathlib import Path

import pandas as pd
import pyarrow.compute as pc
import pyarrow.parquet as pq

SRC = Path(__file__).resolve().parent
ROOT = SRC.parent


def _load(name: str, file: str):
    spec = importlib.util.spec_from_file_location(name, SRC / file)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# Measured per-item times (seconds) on gemma4:12b / Tesla M40, used only to estimate run time.
T = {"period": 20, "screen_call": 30, "classify": 15, "rate": 15, "brief_analysis": 30,
     "evaluation": 400, "extract": 45, "writer": 120, "reload": 60}

PERIOD_PROMPT = """You read an analyst's news brief and find the time period it asks about.
Convert it to explicit calendar dates, inclusive, in the format YYYY-MM-DD (e.g. "the first week of
September 2012" -> 2012-09-01 to 2012-09-07; "March 2011" -> 2011-03-01 to 2011-03-31).
Copy into quote the exact words of the brief that state the period.
If the brief gives no time indication, or the year cannot be determined from the brief itself, set
has_period to false and leave the dates empty. Do not guess. Answer with JSON."""
PERIOD_SCHEMA = {"type": "object", "properties": {
    "has_period": {"type": "boolean"}, "start": {"type": "string"}, "end": {"type": "string"},
    "quote": {"type": "string"}, "interpretation": {"type": "string"}},
    "required": ["has_period", "start", "end", "quote", "interpretation"]}


def now() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")


class Run:
    def __init__(self, results: Path, work: Path):
        self.results, self.work = results, work
        self.steps, self.facts = [], {}
        self.t0 = time.time()

    def step(self, name: str, status: str, detail: str = "", seconds: float = 0.0) -> None:
        self.steps.append({"step": name, "status": status, "detail": detail, "seconds": round(seconds, 1)})
        print(f"[{status.upper():7}] {name}: {detail}", flush=True)

    def call(self, name: str, fn, argv: list[str]) -> int:
        print(f"\n=== {name} ===", flush=True)
        t = time.time()
        try:
            code = fn(argv)
        except SystemExit as e:  # argparse or explicit exits inside a step
            code = e.code if isinstance(e.code, int) else 1
        except Exception as e:  # keep the run alive; report the step as failed
            self.step(name, "failed", f"{type(e).__name__}: {e}", time.time() - t)
            return 1
        self.step(name, "ok" if code == 0 else "failed", f"exit code {code}", time.time() - t)
        return code

    def finish(self, status: str, message: str, args, files: list[str]) -> int:
        manifest = {"status": status, "message": message, "finished": now(),
                    "seconds": round(time.time() - self.t0, 1),
                    "settings": {"dataset": str(args.dataset), "brief_file": str(args.brief),
                                 "text_col": args.text_col, "max_candidates": args.max_candidates,
                                 "max_hours": args.max_hours, "top_k": args.top_k,
                                 "model": os.environ.get("LLM_MODEL"), "api": os.environ.get("LLM_API"),
                                 "num_ctx": os.environ.get("LLM_NUM_CTX"), "think": os.environ.get("LLM_THINK"),
                                 "temperature": 0, "seed": 42},
                    **self.facts, "steps": self.steps, "intermediate_data": str(self.work),
                    "files": sorted({f for f in files if (self.results / f).exists()} | {"run_manifest.json"})}
        (self.results / "run_manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False),
                                                        encoding="utf-8")
        print("\n" + "=" * 72)
        print(f"RUN {status.upper()}: {message}")
        for s in self.steps:
            print(f"  {s['status']:8} {s['step']:28} {s['seconds']:7.0f} s  {s['detail'][:80]}")
        for k in ("dataset_rows", "period", "candidates_in_period", "candidates_analysed", "scored_above_0",
                  "top6_extracted", "newsletter_sections"):
            if k in self.facts:
                print(f"  {k}: {self.facts[k]}")
        print(f"  Results: {self.results}")
        for f in manifest["files"]:
            print(f"    - {f}")
        print(f"  Intermediate data and model-call logs: {self.work}")
        print(f"  Total time: {manifest['seconds'] / 60:.1f} min")
        return 0 if status == "completed" else 1


def extract_period(clf, rk, brief: str, work: Path) -> tuple[dict | None, str]:
    """One model call; returns (period, error message)."""
    cache = work / "period.json"
    fp = hashlib.sha256((PERIOD_PROMPT + brief + os.environ["LLM_MODEL"]).encode()).hexdigest()
    if cache.exists() and json.loads(cache.read_text()).get("fingerprint") == fp:
        p = json.loads(cache.read_text())
        return (p["period"], "") if p.get("period") else (None, p.get("error", "no period"))
    client = clf.Client(os.environ["LLM_BASE_URL"], os.environ["LLM_MODEL"], os.environ["LLM_API"],
                        os.environ.get("LLM_API_KEY"), int(os.environ["LLM_NUM_CTX"]), PERIOD_SCHEMA,
                        os.environ["LLM_THINK"].lower() == "true")
    raw, info = rk.call_json(client, PERIOD_PROMPT, f"Brief: {brief}", work / "period_calls.jsonl", {"step": "period"})
    period, err = None, ""
    if raw is None:
        err = f"the model call failed: {info['error']}"
    elif not raw.get("has_period"):
        err = "the brief contains no usable time indication (add a period, e.g. 'during the first week of September 2012')"
    else:
        try:
            start, end = dt.date.fromisoformat(raw["start"]), dt.date.fromisoformat(raw["end"])
        except (ValueError, TypeError):
            start = end = None
            err = f"the dates returned are not valid: {raw.get('start')!r} to {raw.get('end')!r}"
        if start and end:
            if start > end:
                err = f"the period starts after it ends: {start} to {end}"
            elif not clf.evidence_found(raw.get("quote", ""), brief)[0]:
                err = f"the period's supporting quote is not in the brief: {raw.get('quote')!r}"
            else:
                period = {"start": str(start), "end": str(end), "quote": raw["quote"],
                          "interpretation": raw.get("interpretation", "")}
    cache.write_text(json.dumps({"fingerprint": fp, "period": period, "error": err, "raw_output": info.get("raw_output")},
                                indent=2, ensure_ascii=False), encoding="utf-8")
    return period, err


def write_verification_md(eval_dir: Path, dest: Path) -> None:
    vdir = eval_dir / "verification"
    if not (vdir / "summary.json").exists():
        return
    s = json.loads((vdir / "summary.json").read_text(encoding="utf-8"))
    issues = pd.read_csv(vdir / "issues.csv")
    L = ["# Verification", "", f"Verdict: **{s['verdict']}**. Issues by severity: {s['issues_by_severity'] or 'none'}.", "",
         "Severities: error = output wrong or untraceable; warning = suspect; review = apparent conflict for a person "
         "to check (not a certain error).", "", "## Row counts", ""]
    L += [f"- {k}: {v['n']} ({v['reason']})" for k, v in s["counts"].items()]
    if len(issues):
        L += ["", "## Issues", "", "| Severity | Component | Check | Article | Detail |", "|---|---|---|---|---|"]
        for _, r in issues.iterrows():
            L += [f"| {r['severity']} | {r['component']} | {r['check']} | {'' if pd.isna(r['article_id']) else r['article_id']} | "
                  f"{str(r['detail']).replace('|', '/')[:200]} |"]
    dest.write_text("\n".join(L) + "\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dataset", type=Path, required=True, help="Parquet file with the columns of data/README.md")
    ap.add_argument("--brief", type=Path, required=True, help="Text file with the brief, including a time indication")
    ap.add_argument("--text-col", default="Article", help="Column with the article text (default Article)")
    ap.add_argument("--model", help="Model name (default: LLM_MODEL)")
    ap.add_argument("--server", help="Model server URL (default: LLM_BASE_URL)")
    ap.add_argument("--out", type=Path, default=Path("results/runs"), help="Results folder (default results/runs)")
    ap.add_argument("--work", type=Path, default=Path("data/derived/runs"), help="Intermediate data folder")
    ap.add_argument("--max-candidates", type=int, default=60)
    ap.add_argument("--max-hours", type=float, default=2.0)
    ap.add_argument("--top-k", type=int, default=6)
    ap.add_argument("--run-id", help="Default: <today>_<brief-id>; reuse an id to resume a run")
    args = ap.parse_args(argv)

    # paths given by the operator are resolved before moving to the project root (scripts use relative paths)
    args.dataset, args.brief = args.dataset.resolve(), args.brief.resolve()
    args.out, args.work = args.out.resolve() if args.out.is_absolute() else ROOT / args.out, \
        args.work.resolve() if args.work.is_absolute() else ROOT / args.work
    os.chdir(ROOT)
    if args.model:
        os.environ["LLM_MODEL"] = args.model
    if args.server:
        os.environ["LLM_BASE_URL"] = args.server
    for k, v in {"LLM_API": "ollama", "LLM_NUM_CTX": "8192", "LLM_THINK": "false"}.items():
        os.environ.setdefault(k, v)

    brief = args.brief.read_text(encoding="utf-8").strip() if args.brief.exists() else ""
    brief_id = "brief_" + hashlib.sha256(brief.encode()).hexdigest()[:10]
    run_id = args.run_id or f"{dt.date.today()}_{brief_id}"
    run = Run(args.out / run_id, args.work / run_id)
    run.results.mkdir(parents=True, exist_ok=True)
    run.work.mkdir(parents=True, exist_ok=True)
    files = ["newsletter.md", "fallback_report.md", "top6_report.md", "baseline_top6.csv", "verification.md",
             "evaluation.md", "screening.csv", "dataset_profile.json", "brief.txt", "run_manifest.json"]
    print(f"Run {run_id}: dataset {args.dataset}, brief {args.brief}")
    if not args.dataset.exists():
        run.step("inputs", "failed", f"dataset not found: {args.dataset}")
        return run.finish("stopped", "the dataset file does not exist", args, files)
    if not brief:
        run.step("inputs", "failed", f"brief missing or empty: {args.brief}")
        return run.finish("stopped", "the brief file is missing or empty", args, files)
    if not os.environ.get("LLM_BASE_URL") or not os.environ.get("LLM_MODEL"):
        run.step("inputs", "failed", "no model configured")
        return run.finish("stopped", "set LLM_BASE_URL and LLM_MODEL, or use --server and --model", args, files)
    (run.results / "brief.txt").write_text(brief + "\n", encoding="utf-8")
    (run.work / "brief.txt").write_text(brief + "\n", encoding="utf-8")

    cln, clf, rk = _load("cleaner", "02_cleaner.py"), _load("classifier", "03_classifier.py"), _load("ranker", "04_ranker.py")

    # ---- 1. schema check, duplicates, profile
    clean = run.work / "clean.parquet"
    if run.call("1 schema check and cleaning", cln.main, [str(args.dataset), "-o", str(clean)]) != 0:
        return run.finish("stopped", "the dataset does not match the schema in data/README.md (see the messages above)",
                          args, files)
    table = pq.read_table(clean)
    raw_rows = pq.ParquetFile(args.dataset).metadata.num_rows
    dates = table["Date"]
    text = table[args.text_col].to_pandas().fillna("")
    profile = {"file": str(args.dataset), "rows": raw_rows, "rows_after_duplicate_removal": table.num_rows,
               "duplicates_removed": raw_rows - table.num_rows,
               "date_min": str(pc.min(dates).as_py()), "date_max": str(pc.max(dates).as_py()),
               "empty_texts": int((text.str.strip() == "").sum()),
               "text_length_chars": {"median": int(text.str.len().median()) if len(text) else 0,
                                     "max": int(text.str.len().max()) if len(text) else 0}}
    (run.results / "dataset_profile.json").write_text(json.dumps(profile, indent=2), encoding="utf-8")
    run.facts["dataset_rows"] = f"{raw_rows} ({profile['duplicates_removed']} duplicates removed), " \
                                f"{profile['date_min'][:10]} to {profile['date_max'][:10]}"

    # ---- 2. period of the brief
    t = time.time()
    period, err = extract_period(clf, rk, brief, run.work)
    if period is None:
        run.step("2 period of the brief", "failed", err, time.time() - t)
        return run.finish("stopped", f"cannot determine the brief's period: {err}", args, files)
    start = dt.datetime.fromisoformat(period["start"])
    end = dt.datetime.fromisoformat(period["end"]) + dt.timedelta(days=1)
    run.facts["period"] = f"{period['start']} to {period['end']} (from: \"{period['quote']}\")"
    run.step("2 period of the brief", "ok", run.facts["period"], time.time() - t)
    dmin, dmax = pc.min(dates).as_py(), pc.max(dates).as_py()
    if end <= dmin or start > dmax:
        return run.finish("stopped", f"the brief's period ({period['start']} to {period['end']}) does not overlap the "
                          f"dataset's dates ({str(dmin)[:10]} to {str(dmax)[:10]})", args, files)

    # ---- 3. candidates and time estimate
    mask = pc.and_(pc.greater_equal(dates, pd.Timestamp(start)), pc.less(dates, pd.Timestamp(end)))
    cand_table = table.filter(mask)
    n = cand_table.num_rows
    run.facts["candidates_in_period"] = n
    print(f"Kept {n} of {table.num_rows} articles dated within {period['start']} to {period['end']} (reason: brief period)")
    if n == 0:
        run.step("3 candidates", "failed", "no article in the period")
        return run.finish("stopped", f"no article in the dataset is dated within {period['start']} to {period['end']}",
                          args, files)
    candidates = run.work / "candidates.parquet"
    pq.write_table(cand_table, candidates)
    k_full = min(n, args.max_candidates)
    screen_calls = -(-n // 40) if n > args.max_candidates else 0
    est = (screen_calls * T["screen_call"] + k_full * (T["classify"] + T["rate"]) + T["brief_analysis"]
           + T["evaluation"] + min(args.top_k, k_full) * T["extract"] + T["writer"] + 2 * T["reload"])
    run.facts["time_estimate_min"] = round(est / 60)
    detail = (f"{n} candidates; {'screening ' + str(screen_calls) + ' calls, then ' if screen_calls else ''}"
              f"full pipeline on {k_full}; estimated {est / 60:.0f} min (limit {args.max_hours:.1f} h)")
    if est > args.max_hours * 3600:
        run.step("3 candidates and time estimate", "failed", detail)
        return run.finish("stopped", f"the estimated time ({est / 3600:.1f} h for {n} articles in the period) exceeds "
                          f"the limit of {args.max_hours} h. Narrow the period in the brief, or raise --max-hours.",
                          args, files)
    run.step("3 candidates and time estimate", "ok", detail)

    # ---- 4. screening (only when needed)
    links = run.work / "candidate_links.csv"
    if n > args.max_candidates:
        scr = _load("screener", "11_screener.py")
        sdir = run.work / "screening"
        if run.call("4 headline screening", scr.main, ["--articles", str(candidates), "--brief-file",
                                                       str(run.work / "brief.txt"), "--max-candidates",
                                                       str(args.max_candidates), "--text-col", args.text_col,
                                                       "--out-dir", str(sdir)]) != 0:
            return run.finish("stopped", "headline screening failed", args, files)
        shutil.copy(sdir / "selected_links.csv", links)
        shutil.copy(sdir / "screening.csv", run.results / "screening.csv")
    else:
        pd.DataFrame({"link": cand_table["Link"].to_pylist()}).to_csv(links, index=False)
        run.step("4 headline screening", "skipped", f"{n} candidates <= {args.max_candidates}: all analysed")
    analysed = len(pd.read_csv(links))
    run.facts["candidates_analysed"] = analysed
    if analysed == 0:
        return run.finish("stopped", "no headline passed the screening: no relevant news for this brief and period",
                          args, files)

    # ---- 5. classification, ranking, baseline
    labels_dir, rank_dir, base_dir = run.work / "classification", run.work / "ranking", run.work / "baseline"
    run.call("5a classification", clf.main, [str(candidates), "--links-csv", str(links), "--out-dir", str(labels_dir)])
    lab = labels_dir / "labels.jsonl"
    ok_labels = sum(1 for line in lab.open() if not json.loads(line).get("error")) if lab.exists() else 0
    if ok_labels == 0:
        return run.finish("stopped", "classification failed for every candidate", args, files)
    rk_code = run.call("5b AI ranking (rubric v3)", rk.main,
                       ["--articles", str(candidates), "--labels", str(lab), "--links-csv", str(links),
                        "--brief-file", str(run.work / "brief.txt"), "--top-k", str(args.top_k),
                        "--text-col", args.text_col, "--out-dir", str(rank_dir)])
    if rk_code != 0 or not (rank_dir / "ranking_full.csv").exists():
        return run.finish("stopped", "AI ranking failed: no Top 6 can be produced", args, files)
    full = pd.read_csv(rank_dir / "ranking_full.csv")
    run.facts["scored_above_0"] = int((full["score"] > 0).sum())
    bl = _load("baseline", "05_baseline_tfidf.py")
    if run.call("5c TF-IDF baseline", bl.main, ["--articles", str(candidates), "--links-csv", str(links), "--brief-file",
                                                str(run.work / "brief.txt"), "--top-k", str(args.top_k),
                                                "--text-col", args.text_col, "--out-dir", str(base_dir)]) == 0:
        shutil.copy(base_dir / "top_k.csv", run.results / "baseline_top6.csv")

    # ---- 6. evaluator (once per brief; includes the verifier)
    ev = _load("evaluator", "08_evaluator.py")
    eval_dir = run.work / "evaluation"
    run.call("6 evaluation and verification", ev.main,
             ["--articles", str(candidates), "--links-csv", str(links), "--labels", str(lab), "--ranking-dir",
              str(rank_dir), "--baseline-dir", str(base_dir), "--text-col", args.text_col, "--out-dir", str(eval_dir)])
    if (eval_dir / "report.md").exists():
        shutil.copy(eval_dir / "report.md", run.results / "evaluation.md")
    write_verification_md(eval_dir, run.results / "verification.md")

    # ---- 7. extraction + Top-6 report, newsletter
    ex = _load("extractor", "09_extractor.py")
    ext_dir = run.work / "extraction"
    run.call("7a extraction and Top-6 report", ex.main, ["--ranking-dir", str(rank_dir), "--articles", str(candidates),
                                                         "--text-col", args.text_col, "--out-dir", str(ext_dir)])
    if (ext_dir / "top6_report.md").exists():
        shutil.copy(ext_dir / "top6_report.md", run.results / "top6_report.md")
        x = json.loads((ext_dir / "extraction.json").read_text())
        run.facts["top6_extracted"] = f"{x['counts']['processed']} of {x['counts']['received']} " \
                                      f"(excluded with score 0: {x['counts']['excluded']})"
        wr = _load("writer", "10_writer.py")
        news_dir = run.work / "newsletter"
        run.call("7b newsletter", wr.main, ["--extraction-dir", str(ext_dir), "--out-dir", str(news_dir)])
        for f in ("newsletter.md", "fallback_report.md"):
            if (news_dir / f).exists():
                shutil.copy(news_dir / f, run.results / f)
        if (news_dir / "newsletter.json").exists():
            nj = json.loads((news_dir / "newsletter.json").read_text())
            if nj.get("newsletter"):
                run.facts["newsletter_sections"] = len(nj["newsletter"]["sections"])
    failed = [s["step"] for s in run.steps if s["status"] == "failed"]
    return run.finish("completed", "all steps finished" + (f"; failed non-essential steps: {failed}" if failed else ""),
                      args, files)


if __name__ == "__main__":
    sys.exit(main())
