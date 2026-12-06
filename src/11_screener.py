"""Headline screener: reduce many candidate articles to at most --max-candidates before the full pipeline.

Used by 12_run_pipeline.py only when a brief's period contains more articles than
the full pipeline can process in reasonable time (plan.md section 10).

Method
- The model reads only the headlines (the first 200 characters of the text when a
  headline is empty), --batch-size per call (default 40), together with the brief,
  and rates each one: 2 likely relevant, 1 possibly relevant (related or unclear),
  0 unrelated. One integer per headline; JSON constrained by a schema.
- Python checks every answer: each numbered headline must have exactly one rating
  0-2. Headlines left unrated, and every headline of a call that fails after
  retries, get rating 1 (kept as "possibly relevant") and are flagged, so a
  failure never drops articles silently.
- Selection: headlines rated 1 or 2, ordered by rating (descending), then by TF-IDF
  cosine similarity between the brief and headline + first 500 characters (the
  baseline's vectorizer, 05_baseline_tfidf.py; descending), then by article id;
  the first --max-candidates are kept.
- Every call is logged (prompt, raw output, model, parameters); results are saved.
- Limit: screening sees only the headline; without human judgments it is unknown
  how many relevant articles it loses.

Usage (normally called by 12_run_pipeline.py)
    uv run my-analysis ... (or) python src/11_screener.py --articles candidates.parquet \
        --brief-file brief.txt --max-candidates 60 --out-dir data/derived/runs/<run>/screening

Output: screening.csv (every candidate: rating, flags, similarity, selected),
selected_links.csv (column 'link', for the next steps), calls.jsonl, run.json
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import pyarrow.parquet as pq

SRC = Path(__file__).parent


def _load(name: str, file: str):
    spec = importlib.util.spec_from_file_location(name, SRC / file)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


clf = _load("classifier", "03_classifier.py")
rk = _load("ranker", "04_ranker.py")
bl = _load("baseline", "05_baseline_tfidf.py")

SYSTEM = """You screen news headlines for an analyst's brief. For each numbered headline, judge only from the
headline whether the article could be relevant to the brief:
  2 = likely relevant: the headline is about something the brief asks for;
  1 = possibly relevant: related to the brief, or unclear from the headline alone;
  0 = unrelated to the brief.
When in doubt between 0 and 1, give 1. Rate every numbered headline exactly once.
Answer with JSON {"ratings": [{"n": <number>, "score": <0, 1 or 2>}, ...]}."""


def schema(n: int) -> dict:
    return {"type": "object", "properties": {"ratings": {"type": "array", "items": {
        "type": "object", "properties": {"n": {"type": "integer", "enum": list(range(1, n + 1))},
                                         "score": {"type": "integer", "enum": [0, 1, 2]}},
        "required": ["n", "score"]}}}, "required": ["ratings"]}


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--articles", type=Path, required=True, help="Parquet with the candidate articles")
    ap.add_argument("--brief-file", type=Path, required=True)
    ap.add_argument("--max-candidates", type=int, default=60)
    ap.add_argument("--batch-size", type=int, default=40)
    ap.add_argument("--id-col", default="Link")
    ap.add_argument("--headline-col", default="Headline")
    ap.add_argument("--text-col", default="Article")
    ap.add_argument("--out-dir", type=Path, required=True)
    args = ap.parse_args(argv)
    out = args.out_dir
    out.mkdir(parents=True, exist_ok=True)
    brief = args.brief_file.read_text(encoding="utf-8").strip()

    df = pq.read_table(args.articles, columns=[args.id_col, args.headline_col, args.text_col]).to_pandas()
    df.columns = ["article_id", "headline", "text"]
    df = df.drop_duplicates("article_id").sort_values("article_id").reset_index(drop=True)
    df["shown"] = [h.strip() if isinstance(h, str) and h.strip() else rk.prepare_text(t or "", 200)
                   for h, t in zip(df["headline"], df["text"])]
    print(f"Screening {len(df)} candidate headlines (batches of {args.batch_size}) to keep at most {args.max_candidates}")

    base, model = os.environ.get("LLM_BASE_URL"), os.environ.get("LLM_MODEL")
    if not base or not model:
        print("Set LLM_BASE_URL and LLM_MODEL.", file=sys.stderr)
        return 2
    api = os.environ.get("LLM_API", "ollama")
    ctx = int(os.environ.get("LLM_NUM_CTX", "8192"))
    think = os.environ.get("LLM_THINK", "false").lower() == "true"
    sha = hashlib.sha256((SYSTEM + brief + model + api + str(ctx) + str(args.batch_size)).encode()).hexdigest()
    done = out / "screening.csv"
    meta = out / "run.json"
    if done.exists() and meta.exists() and json.loads(meta.read_text())["fingerprint"] == sha \
            and set(pd.read_csv(done)["article_id"]) == set(df["article_id"]):
        print(f"Reusing screening results in {done} (same brief, candidates and settings)")
        return 0

    scores, flags = {}, {}
    t0, failed_calls = time.time(), 0
    for b0 in range(0, len(df), args.batch_size):
        batch = df.iloc[b0:b0 + args.batch_size]
        user = f"Brief: {brief}\n\nHeadlines:\n" + "\n".join(f"{i}. {h}" for i, h in enumerate(batch["shown"], 1))
        client = clf.Client(base, model, api, os.environ.get("LLM_API_KEY"), ctx, schema(len(batch)), think)
        raw, info = rk.call_json(client, SYSTEM, user, out / "calls.jsonl", {"step": "screening", "batch_start": b0})
        got = {}
        if raw is None:
            failed_calls += 1
        else:
            for r in raw.get("ratings") or []:
                if isinstance(r, dict) and r.get("n") in range(1, len(batch) + 1) and r.get("score") in (0, 1, 2):
                    got.setdefault(r["n"], r["score"])
        for i, a in enumerate(batch["article_id"], 1):
            if i in got:
                scores[a] = got[i]
            else:
                scores[a] = 1
                flags[a] = "call failed: kept as possibly relevant" if raw is None else "unrated: kept as possibly relevant"
        n_done = b0 + len(batch)
        if (b0 // args.batch_size) % 10 == 9 or n_done == len(df):
            print(f"  {n_done}/{len(df)} headlines screened, {(time.time() - t0) / (b0 // args.batch_size + 1):.1f} s/call",
                  flush=True)

    df["rating"] = df["article_id"].map(scores)
    df["flag"] = df["article_id"].map(flags).fillna("")
    df["text500"] = df["text"].fillna("").map(lambda t: rk.prepare_text(t, 500))
    df["document"] = df["headline"].fillna("") + " " + df["text500"]
    ranked, _ = bl.rank(df[["article_id", "headline", "document"]], brief)
    df["tfidf_similarity"] = df["article_id"].map(dict(zip(ranked["article_id"], ranked["similarity"])))
    keep = df[df["rating"] >= 1].sort_values(["rating", "tfidf_similarity", "article_id"],
                                             ascending=[False, False, True], kind="stable").head(args.max_candidates)
    df["selected"] = df["article_id"].isin(set(keep["article_id"]))
    df[["article_id", "headline", "rating", "flag", "tfidf_similarity", "selected"]].to_csv(done, index=False)
    pd.DataFrame({"link": keep["article_id"]}).to_csv(out / "selected_links.csv", index=False)
    counts = {"candidates": len(df), "rated_2": int((df["rating"] == 2).sum()), "rated_1": int((df["rating"] == 1).sum()),
              "rated_0": int((df["rating"] == 0).sum()), "flagged": int((df["flag"] != "").sum()),
              "failed_calls": failed_calls, "selected": len(keep), "calls": -(-len(df) // args.batch_size),
              "seconds": round(time.time() - t0, 1)}
    meta.write_text(json.dumps({"finished": now(), "fingerprint": sha, "model": model, "api": api,
                                "params": {"temperature": 0, "seed": clf.SEED, "num_ctx": ctx, "think": think},
                                "batch_size": args.batch_size, "max_candidates": args.max_candidates,
                                "counts": counts}, indent=2), encoding="utf-8")
    print(f"Screening: {counts['rated_2']} likely, {counts['rated_1']} possibly, {counts['rated_0']} unrelated "
          f"({counts['flagged']} flagged, {failed_calls} failed calls); kept {len(keep)} (reason: rating >= 1, "
          f"then TF-IDF, max {args.max_candidates}) -> {out / 'selected_links.csv'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
