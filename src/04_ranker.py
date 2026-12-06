"""AI Ranker: rank articles against a natural-language brief, using the codebook taxonomy and the article text.

Rubric v3 (plan.md section 5). Steps:
1. Brief analysis (one model call, separate from article classification). The
   brief is turned into three explicit lists, each item with a description, an
   exact quote from the brief and the matching codebook categories (if any):
     mandatory constraints C1, C2, ... - conditions an article must satisfy;
     central priorities    P1, P2, ... - the information needs; alternatives;
     preferred aspects     A1, A2, ... - welcome but not required.
   Python numbers the items, checks categories against codebook.md and checks
   that each quote is in the brief (flagged, not removed, if not). At least one
   central priority is required. Saved in brief_interpretation.json and reused.
2. Category comparison (Python, deterministic): each category of each brief item
   is compared with the article's saved predicted labels: `match` (same or more
   specific label), `partial` (broader label), `no_match`, `no_labels`. These are
   signals only. Human labels are never read.
3. Relevance rating (one model call per article). The model reads the brief, the
   three lists, the comparison, and the article's headline and text. It records
   a status for every central priority (main_topic / related_main_topic /
   mentioned / absent) and every mandatory constraint (met / partly_met /
   not_met / unclear), lists contradictions between the text and the predicted
   labels, then gives a score 0-3, a rationale that names the requirement ids,
   and an exact quote. No numeric weights.
   Python applies the rubric rule to the recorded statuses and flags (does not
   correct) a different score:
     best priority main_topic:         1 if a constraint is not_met, 3 if all are met, else 2
     best priority related_main_topic: 1 if a constraint is not_met, else 2
     best priority mentioned:          1
     all priorities absent:            0
   It also flags a rationale without requirement ids, an unverified quote, and
   missing statuses. Missing or wrong labels never exclude an article.
4. Ranking: score descending, ties broken by article id (ascending). Failed
   ratings stay at the bottom with score null and the error. The full ranking
   and the top k (default 6; all if fewer) are saved.

Inputs
    --articles   Parquet with the article texts (any dataset with id/headline/text columns)
    --labels     labels.jsonl written by 03_classifier.py for those articles (reused, never recomputed)
    --brief / --brief-file   the brief in natural language
Model settings come from the same environment variables as 03_classifier.py
(LLM_BASE_URL, LLM_MODEL, LLM_API, LLM_API_KEY, LLM_NUM_CTX, LLM_THINK).

Usage (from the repository root)
    uv run --no-project --with pandas --with pyarrow python src/04_ranker.py \
        --articles data/derived/sample_400_gaussian_dates.parquet \
        --labels data/derived/classifications/annotazioni_manuali_50/labels.jsonl \
        --links-csv annotazioni_manuali_50.csv \
        --brief "Earnings, results and strategy of European car and truck makers" --top-k 6

Output (default data/derived/rankings/<brief-id>/ai_ranker/)
    brief.txt, brief_interpretation.json, scores.jsonl (one line per article),
    ranking_full.csv, top_k.csv, calls.jsonl (every model call: prompt, raw output,
    model, parameters, usage, time, error), system_prompt_<sha12>.txt, runs.jsonl
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import re
import sys
import time
import urllib.error
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import pyarrow.parquet as pq

# Reuse the classifier's codebook parser, model client and evidence check.
_spec = importlib.util.spec_from_file_location("classifier", Path(__file__).with_name("03_classifier.py"))
clf = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(clf)

DIMENSIONS = clf.DIMENSIONS
RUBRIC_VERSION = "v3"
LISTS = [("mandatory_constraints", "C", "constraint"), ("central_priorities", "P", "priority"),
         ("preferred_aspects", "A", "preferred")]
PRIORITY_STATUS = ["main_topic", "related_main_topic", "mentioned", "absent"]
CONSTRAINT_STATUS = ["met", "partly_met", "not_met", "unclear"]
REQ_ID = re.compile(r"\b[CPA]\d+\b")

# Rubric v3 of plan.md section 5 (approved by the user on 2026-12-06; history in mistakes.md).
RUBRIC = """3 - Highly relevant: at least one central priority is a main topic of the article, and every mandatory
    constraint is met according to the text.
2 - Relevant: a central priority is a main topic but a mandatory constraint is not fully met (only partly met,
    or not verifiable from the text); or a main topic of the article is closely related to a central priority
    without being it, with no mandatory constraint clearly violated.
1 - Marginal: a central priority appears only as a mention, one item in a list, or background; or a central
    priority (or a closely related topic) is a main topic but a mandatory constraint is clearly not met.
0 - Not relevant: every central priority is absent; at most generic words in common with the brief.

Main topic: the headline and lead, or a substantial part of the text, are about it. An article can have more
than one main topic. A single company, event or decision is enough; the article need not cover the whole brief,
the whole sector or several companies.
Mention: one item among others, a passing reference, or background."""

RULES = """1. For each central priority, record: main_topic / related_main_topic / mentioned / absent.
2. For each mandatory constraint, record: met / partly_met / not_met / unclear (not verifiable from the text).
   Judge constraints on the text; predicted labels are only signals.
3. Score rule (use the best priority status):
   - main_topic: 1 if any constraint is not_met; 3 if every constraint is met; otherwise (some constraint
     partly_met or unclear) 2.
   - related_main_topic: 1 if any constraint is not_met; otherwise 2.
   - mentioned: 1.
   - absent (all priorities): 0.
4. Preferred aspects never change the score level; they may be named in the rationale.
5. Predicted categories are signals, not evidence. Never give a lower score because a predicted label is
   missing. When the text contradicts a predicted label, or shows a brief-relevant fact that the labels miss
   (e.g. the text says "maker of heavy trucks" but there is no sector label), list it in label_text_conflicts.
6. The rationale must name the requirement ids that justify the score and say how each is met, e.g.
   "3: P2 (strategy) is the main topic; C1 (Europe) met; C2 (car/truck makers) met".
7. evidence: copy a short phrase (at most about 25 words) WORD FOR WORD from the headline or text that supports
   the decisive requirement; for a score of 0, a phrase that shows what the article is about instead."""


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def prepare_text(article: str, chars: int) -> str:
    """Same preparation as the classifier: drop the 'To contact...' boilerplate, collapse spaces, cut."""
    i = article.find("To contact the")
    if i >= 0:
        article = article[:i]
    return " ".join(article.split())[:chars]


def category_dimensions(cb: dict) -> dict[str, str]:
    dims = {c: "topics" for c in cb["topic_ids"]}
    dims.update({c: "sectors" for c in cb["sector_ids"]})
    dims.update({c: "structural_themes" for c in cb["themes"]})
    dims.update({c: "geographies" for c in list(clf.ISO2) + list(cb["geo_regions"])})
    return dims


# --------------------------------------------------------------------------- 1. brief analysis

def brief_prompt(cb: dict) -> str:
    def block(d: dict) -> str:
        return "\n".join(f"- {k}: {v}" for k, v in d.items())
    return f"""You analyse an analyst's news brief before any article is scored.
Extract from the brief three explicit lists:
- mandatory_constraints: conditions an article must satisfy to answer the brief at all (e.g. a region, a
  sector, a type of entity, a period). Only what the brief requires, not what it merely mentions.
- central_priorities: the information needs the brief is about. They are alternatives: an article can fully
  answer the brief by covering one of them in depth. At least one is required.
- preferred_aspects: things the brief would welcome but does not require (may be empty).
For every item give: a short description; brief_quote, the exact words of the brief that justify it (copied
word for word); and categories, the codebook ids below that correspond to it (may be empty). Do not invent
items that the brief does not state. Also restate the information need in one sentence, and give any time
frame the brief states ("" if none).

# Codebook categories
## topics
{block(cb["topics"])}
## geographies
ISO 3166-1 alpha-2 country codes (GB, not UK), or:
{block(cb["geo_regions"])}
## sectors
{block(cb["sectors"])}
## structural_themes
{block(cb["themes"])}
"""


def brief_schema(cb: dict) -> dict:
    ids = list(category_dimensions(cb))
    item = {"type": "object", "properties": {
        "description": {"type": "string"},
        "brief_quote": {"type": "string"},
        "categories": {"type": "array", "items": {"type": "string", "enum": ids}}},
        "required": ["description", "brief_quote", "categories"]}
    return {"type": "object", "properties": {
        "information_need": {"type": "string"}, "time_frame": {"type": "string"},
        **{name: {"type": "array", "items": item} for name, _, _ in LISTS}},
        "required": ["information_need", "time_frame", *[name for name, _, _ in LISTS]]}


def validate_brief(raw: dict, cb: dict, brief_text: str) -> dict:
    dims = category_dimensions(cb)
    out = {"information_need": raw.get("information_need", ""), "time_frame": raw.get("time_frame", "")}
    problems = []
    for name, prefix, role in LISTS:
        items = []
        for it in raw.get(name) or []:
            if not isinstance(it, dict):
                problems.append(f"{name}: item is not an object: {it!r}")
                continue
            cats = [c for c in it.get("categories") or [] if c in dims]
            bad = [c for c in it.get("categories") or [] if c not in dims]
            rid = f"{prefix}{len(items) + 1}"
            quote_ok = clf.evidence_found(it.get("brief_quote", ""), brief_text)[0]
            if bad:
                problems.append(f"{rid}: unknown categories removed {bad}")
            if not quote_ok:
                problems.append(f"{rid}: brief_quote not found in the brief")
            items.append({"id": rid, "role": role, "description": it.get("description", ""),
                          "brief_quote": it.get("brief_quote", ""), "quote_verified": quote_ok,
                          "categories": list(dict.fromkeys(cats))})
        out[name] = items
    if not out["central_priorities"]:
        problems.append("no central priority extracted")
    out["problems"] = problems
    return out


def requirements(brief: dict) -> list[dict]:
    return [it for name, _, _ in LISTS for it in brief[name]]


# --------------------------------------------------------------------------- 2. comparison

def compare(brief: dict, predicted: dict | None, dims: dict[str, str]) -> list[dict]:
    """Deterministic comparison of each requirement's categories with the article's predicted labels."""
    rows = []
    for req in requirements(brief):
        for b in req["categories"]:
            d = dims[b]
            if predicted is None:
                status, via = "no_labels", []
            else:
                labs = predicted.get(d) or []
                exact = [a for a in labs if a == b or a.startswith(b + ".")]
                broader = [a for a in labs if b.startswith(a + ".")]
                status, via = ("match", exact) if exact else ("partial", broader) if broader else ("no_match", [])
            rows.append({"requirement": req["id"], "role": req["role"], "dimension": d, "category": b,
                         "status": status, "article_labels": via})
    return rows


# --------------------------------------------------------------------------- 3. rating

def rating_prompt(brief_text: str, brief: dict) -> str:
    def lst(name):
        return "\n".join(f"- {it['id']}: {it['description']} (brief: \"{it['brief_quote']}\"; categories: "
                         f"{', '.join(it['categories']) or 'none'})" for it in brief[name]) or "- (none)"
    return f"""You rate how relevant one news article is to an analyst's brief.

# Brief
{brief_text}

# Brief analysis
Information need: {brief["information_need"]}
Time frame: {brief["time_frame"] or "none given"}
Mandatory constraints:
{lst("mandatory_constraints")}
Central priorities (alternatives; one covered in depth is enough):
{lst("central_priorities")}
Preferred aspects (never change the score level):
{lst("preferred_aspects")}

# Rubric (give one integer score)
{RUBRIC}

# Rules
{RULES}
"""


def rating_schema(brief: dict) -> dict:
    p_ids = [it["id"] for it in brief["central_priorities"]] or ["P1"]
    c_ids = [it["id"] for it in brief["mandatory_constraints"]] or ["none"]
    return {"type": "object", "properties": {
        "priorities_status": {"type": "array", "items": {"type": "object", "properties": {
            "requirement": {"type": "string", "enum": p_ids},
            "status": {"type": "string", "enum": PRIORITY_STATUS}}, "required": ["requirement", "status"]}},
        "constraints_status": {"type": "array", "items": {"type": "object", "properties": {
            "requirement": {"type": "string", "enum": c_ids},
            "status": {"type": "string", "enum": CONSTRAINT_STATUS}}, "required": ["requirement", "status"]}},
        "label_text_conflicts": {"type": "array", "items": {"type": "string"}},
        "score": {"type": "integer", "enum": [0, 1, 2, 3]},
        "rationale": {"type": "string"},
        "evidence": {"type": "string"}},
        "required": ["priorities_status", "constraints_status", "label_text_conflicts", "score",
                     "rationale", "evidence"]}


def implied_score(p_status: dict[str, str], c_status: dict[str, str]) -> int | None:
    """Rubric v3 rule; None when a needed status is missing."""
    if not p_status:
        return None
    best = min(p_status.values(), key=PRIORITY_STATUS.index)
    if best == "absent":
        return 0
    if best == "mentioned":
        return 1
    if any(s is None for s in c_status.values()):
        return None
    if any(s == "not_met" for s in c_status.values()):
        return 1
    if best == "main_topic":
        return 3 if all(s == "met" for s in c_status.values()) else 2
    return 2  # related_main_topic, no constraint not_met


def validate_rating(raw: dict, brief: dict, source: str) -> dict:
    out, problems = {}, []
    score = raw.get("score")
    if isinstance(score, bool) or not isinstance(score, int) or score not in (0, 1, 2, 3):
        problems.append(f"invalid score {score!r}")
        score = None
    out["score"] = score

    def statuses(field, ids, allowed):
        got = {}
        for it in raw.get(field) or []:
            if isinstance(it, dict) and it.get("requirement") in ids and it.get("status") in allowed:
                got.setdefault(it["requirement"], it["status"])
        missing = [i for i in ids if i not in got]
        if missing:
            problems.append(f"{field}: no status for {missing}")
        return {i: got.get(i) for i in ids}

    p = statuses("priorities_status", [it["id"] for it in brief["central_priorities"]], PRIORITY_STATUS)
    c = statuses("constraints_status", [it["id"] for it in brief["mandatory_constraints"]], CONSTRAINT_STATUS)
    p_known = {k: v for k, v in p.items() if v is not None}
    expected = implied_score(p_known, c) if len(p_known) == len(p) else None
    out.update({"priorities_status": p, "constraints_status": c, "score_implied_by_rule": expected,
                "score_consistent": None if expected is None or score is None else score == expected})
    if out["score_consistent"] is False:
        problems.append(f"score {score} differs from the rubric rule applied to the statuses ({expected})")
    out["label_text_conflicts"] = [str(x) for x in raw.get("label_text_conflicts") or [] if str(x).strip()]
    out["rationale"] = (raw.get("rationale") or "").strip()
    if not out["rationale"]:
        problems.append("empty rationale")
    elif not REQ_ID.search(out["rationale"]):
        problems.append("rationale names no requirement id")
    out["evidence"] = raw.get("evidence", "")
    found, joined = clf.evidence_found(out["evidence"], source)
    out["evidence_verified"], out["evidence_joined"] = found, joined
    out["problems"] = problems
    return out


def rating_user_prompt(headline: str, text: str, pred: dict | None, brief: dict, dims: dict[str, str],
                       text_chars: int) -> tuple[str, list[dict]]:
    """The per-article user prompt (text already prepared) and the label comparison it contains."""
    comparison = compare(brief, pred, dims)
    labels_txt = ("none saved" if pred is None else
                  "; ".join(f"{d}: {pred[d] or '[]'}" for d in DIMENSIONS) + f"; financial_scope: {pred['financial_scope']}")
    comp_txt = "\n".join(f"- {c['requirement']} {c['category']}: {c['status']}"
                         + (f" (article label {', '.join(c['article_labels'])})" if c["article_labels"] else "")
                         for c in comparison) or "- (no brief categories)"
    user = (f"Predicted labels of the article (signals only): {labels_txt}\n"
            f"Comparison of the brief's requirement categories with the predicted labels:\n{comp_txt}\n\n"
            f"Headline: {headline}\nText (first {text_chars} characters): {text}")
    return user, comparison


def rank_records(recs: list[dict]) -> list[dict]:
    """Ranking rule: score descending, failed ratings (score None) last, ties by article id ascending."""
    return sorted(recs, key=lambda r: (r.get("score") is None, -(r.get("score") or 0), r["article_id"]))


# --------------------------------------------------------------------------- main

def load_predictions(path: Path) -> dict[str, dict]:
    preds = {}
    for line in path.open(encoding="utf-8"):
        r = json.loads(line)
        if r.get("error"):
            continue
        key = r.get("article_id") or r.get("link")
        preds[key] = {"financial_scope": r.get("financial_scope"), **{d: r.get(d) or [] for d in DIMENSIONS}}
    return preds


def call_json(client, system: str, user: str, log: Path, meta: dict) -> tuple[dict | None, dict]:
    """Up to three attempts; every attempt is logged. Returns (parsed JSON or None, info)."""
    info = {"error": None}
    for attempt in (1, 2, 3):
        t = time.time()
        try:
            raw, usage = client.chat(system, user)
            err = None
        except (urllib.error.URLError, TimeoutError, KeyError, json.JSONDecodeError) as e:
            raw, usage, err = None, {}, f"{type(e).__name__}: {e}"
        parsed = None
        if raw is not None:
            try:
                parsed = json.loads(raw)
            except json.JSONDecodeError as e:
                err = f"output is not JSON: {e}"
        info = {"attempts": attempt, "raw_output": raw, "usage": usage, "latency_s": round(time.time() - t, 2),
                "error": err}
        with log.open("a", encoding="utf-8") as f:
            f.write(json.dumps({"time": now(), **meta, "attempt": attempt, "model": client.model, "api": client.api,
                                "params": client.params(), "user_prompt": user, "raw_output": raw,
                                "usage": usage, "latency_s": info["latency_s"], "error": err},
                               ensure_ascii=False) + "\n")
        if parsed is not None:
            return parsed, info
        time.sleep(2 ** attempt)
    return None, info


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--articles", type=Path, required=True)
    ap.add_argument("--labels", type=Path, required=True, help="labels.jsonl from 03_classifier.py")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--brief")
    g.add_argument("--brief-file", type=Path)
    ap.add_argument("--brief-id", help="Default: brief_<sha256 of the brief, 10 chars>")
    ap.add_argument("--top-k", type=int, default=6)
    ap.add_argument("--links-csv", type=Path, help="Rank only the articles whose id is in the 'link' column")
    ap.add_argument("--id-col", default="Link")
    ap.add_argument("--headline-col", default="Headline")
    ap.add_argument("--text-col", default="Article")
    ap.add_argument("--text-chars", type=int, default=500, help="Characters of article text shown (default 500)")
    ap.add_argument("--out-dir", type=Path)
    args = ap.parse_args(argv)

    brief_text = (args.brief if args.brief is not None else args.brief_file.read_text(encoding="utf-8")).strip()
    if not brief_text:
        print("The brief is empty.", file=sys.stderr)
        return 2
    brief_id = args.brief_id or "brief_" + hashlib.sha256(brief_text.encode()).hexdigest()[:10]
    out_dir = args.out_dir or Path("data/derived/rankings") / brief_id / "ai_ranker"
    if out_dir.resolve().is_relative_to(Path("data/raw").resolve()):
        print("Refusing to write into data/raw/.", file=sys.stderr)
        return 2

    base, model = os.environ.get("LLM_BASE_URL"), os.environ.get("LLM_MODEL")
    if not base or not model:
        print("Set LLM_BASE_URL and LLM_MODEL (see 03_classifier.py).", file=sys.stderr)
        return 2
    api = os.environ.get("LLM_API", "openai")
    num_ctx, think = int(os.environ.get("LLM_NUM_CTX", "8192")), os.environ.get("LLM_THINK", "false").lower() == "true"

    # ---- articles and saved predictions
    cols = [args.id_col, args.headline_col, args.text_col]
    df = pq.read_table(args.articles, columns=cols).to_pandas()
    df.columns = ["article_id", "headline", "text"]
    print(f"Loaded {len(df)} articles from {args.articles}")
    if args.links_csv:
        wanted = set(pd.read_csv(args.links_csv, usecols=["link"], encoding="utf-8-sig")["link"])
        df = df[df["article_id"].isin(wanted)]
        print(f"Kept {len(df)} articles listed in {args.links_csv}")
    dup = df["article_id"].duplicated().sum()
    if dup:
        print(f"{dup} duplicated article ids: run 02_cleaner.py first.", file=sys.stderr)
        return 1
    df["text"] = df["text"].fillna("").map(lambda a: prepare_text(a, args.text_chars))
    df["headline"] = df["headline"].fillna("")
    preds = load_predictions(args.labels)
    n_lab = df["article_id"].isin(preds).sum()
    print(f"Saved classifications found for {n_lab} of {len(df)} articles in {args.labels} "
          f"(the others are rated on their text only)")

    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "brief.txt").write_text(brief_text + "\n", encoding="utf-8")
    calls = out_dir / "calls.jsonl"
    cb = clf.load_codebook()
    dims = category_dimensions(cb)

    # ---- 1. brief analysis (reused if already made with the same brief and settings)
    bclient = clf.Client(base, model, api, os.environ.get("LLM_API_KEY"), num_ctx, brief_schema(cb), think)
    bsys = brief_prompt(cb)
    bsha = hashlib.sha256((bsys + brief_text + model + api + json.dumps(bclient.params(), sort_keys=True)).encode()).hexdigest()
    bpath = out_dir / "brief_interpretation.json"
    brief = None
    if bpath.exists():
        saved = json.loads(bpath.read_text(encoding="utf-8"))
        if saved.get("fingerprint") == bsha:
            brief = saved["interpretation"]
            print(f"Reusing brief analysis from {bpath}")
    if brief is None:
        raw, info = call_json(bclient, bsys, f"Brief: {brief_text}", calls, {"step": "brief", "brief_id": brief_id})
        if raw is None:
            print(f"Brief analysis failed: {info['error']}", file=sys.stderr)
            return 1
        brief = validate_brief(raw, cb, brief_text)
        bpath.write_text(json.dumps({"brief_id": brief_id, "brief": brief_text, "rubric": RUBRIC_VERSION,
                                     "fingerprint": bsha, "model": model, "api": api, "params": bclient.params(),
                                     "interpretation": brief, "raw_output": info["raw_output"],
                                     "usage": info["usage"], "created": now()}, indent=2, ensure_ascii=False),
                         encoding="utf-8")
    for name, _, _ in LISTS:
        print(f"{name}: " + ("; ".join(f"{it['id']} {it['description']} {it['categories']}"
                                       + ("" if it["quote_verified"] else " [quote not in brief]")
                                       for it in brief[name]) or "(none)"))
    if brief["problems"]:
        print(f"Brief analysis problems: {brief['problems']}")
    if not brief["central_priorities"]:
        print("No central priority: cannot rate articles.", file=sys.stderr)
        return 1

    # ---- 3. relevance rating, one call per article (resumable)
    rclient = clf.Client(base, model, api, os.environ.get("LLM_API_KEY"), num_ctx, rating_schema(brief), think)
    rsys = rating_prompt(brief_text, brief)
    rsha = hashlib.sha256((rsys + json.dumps(rating_schema(brief), sort_keys=True) + model + api
                           + json.dumps(rclient.params(), sort_keys=True) + str(args.text_chars)).encode()).hexdigest()
    pfile = out_dir / f"system_prompt_{rsha[:12]}.txt"
    if not pfile.exists():
        pfile.write_text(rsys, encoding="utf-8")
    scores_path = out_dir / "scores.jsonl"
    done = {}
    if scores_path.exists():
        for line in scores_path.open(encoding="utf-8"):
            r = json.loads(line)
            if r.get("fingerprint") != rsha:
                print(f"{scores_path} holds scores made with other settings; use another --out-dir.", file=sys.stderr)
                return 2
            if r.get("error") is None:
                done[r["article_id"]] = r
    todo = df[~df["article_id"].isin(done)]
    print(f"Skipped {len(df) - len(todo)} articles already rated: {len(todo)} to rate")

    t0, errors = time.time(), 0
    for i, row in enumerate(todo.itertuples(index=False), 1):
        pred = preds.get(row.article_id)
        user, comparison = rating_user_prompt(row.headline, row.text, pred, brief, dims, args.text_chars)
        raw, info = call_json(rclient, rsys, user, calls, {"step": "rating", "brief_id": brief_id,
                                                          "article_id": row.article_id})
        rec = {"article_id": row.article_id, "headline": row.headline, "predicted_labels": pred,
               "brief_category_comparison": comparison,
               "requirements_matched_by_labels": sorted({c["requirement"] for c in comparison if c["status"] == "match"}),
               "rubric": RUBRIC_VERSION, "fingerprint": rsha, "model": model, "api": api, "params": rclient.params(),
               "user_prompt": user, **{k: info.get(k) for k in ("raw_output", "usage", "latency_s", "attempts")},
               "rated_at": now()}
        if raw is None:
            rec.update({"score": None, "error": info["error"]})
            errors += 1
        else:
            rec.update(validate_rating(raw, brief, f"{row.headline}\n{row.text}"))
            rec["error"] = None if rec["score"] is not None else "invalid score"
            errors += rec["error"] is not None
        with scores_path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        done[row.article_id] = rec
        if i % 10 == 0 or i == len(todo):
            rate = (time.time() - t0) / i
            print(f"{i}/{len(todo)} rated, {rate:.1f} s/article, about {rate * (len(todo) - i) / 60:.0f} min left "
                  f"(failed {errors})", flush=True)

    # ---- 4. ranking (only the latest record per article)
    recs = [done[a] for a in df["article_id"] if a in done] + \
           [{"article_id": a, "score": None, "error": "not rated"} for a in df["article_id"] if a not in done]
    ranked = rank_records(recs)
    fmt = lambda d: ";".join(f"{k}={v}" for k, v in (d or {}).items())  # noqa: E731
    rows = [{"rank": k, "article_id": r["article_id"], "score": r.get("score"), "headline": r.get("headline", ""),
             "priorities_status": fmt(r.get("priorities_status")),
             "constraints_status": fmt(r.get("constraints_status")),
             "score_implied_by_rule": r.get("score_implied_by_rule"),
             "score_consistent": r.get("score_consistent"),
             "requirements_matched_by_labels": ";".join(r.get("requirements_matched_by_labels", [])),
             "label_text_conflicts": " | ".join(r.get("label_text_conflicts", [])),
             "rationale": r.get("rationale", ""), "evidence": r.get("evidence", ""),
             "evidence_verified": r.get("evidence_verified"), "problems": ";".join(r.get("problems", [])),
             "predicted_labels": json.dumps(r.get("predicted_labels"), ensure_ascii=False),
             "error": r.get("error")} for k, r in enumerate(ranked, 1)]
    full = pd.DataFrame(rows)
    full["score"] = full["score"].astype("Int64")  # integers, empty when the rating failed
    full["score_implied_by_rule"] = full["score_implied_by_rule"].astype("Int64")
    full.to_csv(out_dir / "ranking_full.csv", index=False)
    k = min(args.top_k, int(full["score"].notna().sum()))
    full.head(k).to_csv(out_dir / "top_k.csv", index=False)
    count = lambda col, val: int((full[col] == val).sum())  # noqa: E731
    stats = {"unverified_evidence": count("evidence_verified", False),
             "inconsistent_scores": count("score_consistent", False),
             "with_label_text_conflicts": int((full["label_text_conflicts"] != "").sum()),
             "rationale_without_requirement_id": int(full["problems"].str.contains("names no requirement id").sum())}
    with (out_dir / "runs.jsonl").open("a", encoding="utf-8") as f:
        f.write(json.dumps({"finished": now(), "brief_id": brief_id, "rubric": RUBRIC_VERSION, "articles": len(df),
                            "rated": int(full["score"].notna().sum()), "failed": int(full["score"].isna().sum()),
                            "top_k": args.top_k, "returned": k, **stats, "text_chars": args.text_chars,
                            "model": model, "api": api, "params": rclient.params(), "rating_fingerprint": rsha,
                            "brief_fingerprint": bsha, "labels_file": str(args.labels),
                            "articles_file": str(args.articles)}) + "\n")
    print(f"Ranked {len(full)} articles ({int(full['score'].notna().sum())} rated, {int(full['score'].isna().sum())} failed). "
          + ", ".join(f"{k}: {v}" for k, v in stats.items())
          + f". Top {k} -> {out_dir / 'top_k.csv'}; full -> {out_dir / 'ranking_full.csv'}")
    print(full.head(k)[["rank", "score", "headline"]].to_string(index=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
