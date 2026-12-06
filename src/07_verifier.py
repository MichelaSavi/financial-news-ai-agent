"""Verifier: deterministic checks on all processed articles (plan.md section 7.1).

Reads the outputs of 03_classifier.py, 04_ranker.py and (optionally)
05_baseline_tfidf.py for one brief and checks them in Python, with no model
calls and no human labels. It never changes the files it checks: every
problem is recorded, nothing is corrected.

Checks
- Input: required columns present; columns and types compared with
  data/README.md (via 02_cleaner.py); unique article ids; empty headline/text.
- Row counts and reasons: candidates, classified, rated, ranked, top k, baseline.
- Classifier: labels valid in the current codebook.md; scope valid; out_of_scope
  with labels; parent and child together; failed calls; duplicate records;
  evidence present in the article text; input text traceable to the article;
  labels made with another codebook/prompt version.
- Ranker: brief analysis (quotes in the brief, valid categories, at least one
  central priority); scores 0-3; failed or missing ratings; duplicate records;
  scores in ranking_full.csv equal to scores.jsonl; ranks 1..n in the required
  order (score descending, article id ascending, failures last); top_k.csv equal
  to the first k rows; evidence present in the article text; input traceable;
  one model and one set of parameters per run; every rating has a logged call.
- Baseline (if given): same candidates as the AI ranker; unique ids; ranks 1..n
  ordered by similarity descending then id; similarity within [0, 1]; top k.
- Flags for closer review (severity "review"): score different from the rubric
  rule applied to the recorded statuses; rationale whose leading score differs
  from the score; rationale naming unknown requirement ids or describing a
  requirement status different from the recorded one ("P2 ... main topic",
  "C1 ... not met"); rationale without requirement ids; label-text conflicts
  reported by the ranker; score of 2 or 3 with unverified evidence.

Severities: error (output wrong or untraceable), warning (suspect, to check),
review (apparent conflict for a person to look at), info.

Usage (from the repository root)
    uv run --no-project --with pandas --with pyarrow python src/07_verifier.py \
        --articles data/derived/sample_400_gaussian_dates.parquet \
        --links-csv annotazioni_manuali_50.csv \
        --labels data/derived/classifications/annotazioni_manuali_50/labels.jsonl \
        --ranking-dir data/derived/rankings/brief_328f7e8197/ai_ranker_rubric_v3 \
        --baseline-dir data/derived/rankings/brief_328f7e8197/baseline_tfidf

Output (default <ranking-dir>/verification/)
    issues.csv     one row per problem: severity, component, check, article_id, detail
    summary.json   row counts with reasons, issue counts by check and severity, verdict
Exit code 1 if there is at least one error, else 0.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import re
import sys
from collections import Counter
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
cln = _load("cleaner", "02_cleaner.py")
DIMS = clf.DIMENSIONS


class Issues:
    def __init__(self):
        self.rows = []

    def add(self, severity, component, check, detail, article_id=""):
        self.rows.append({"severity": severity, "component": component, "check": check,
                          "article_id": article_id, "detail": detail})


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(l) for l in path.open(encoding="utf-8") if l.strip()] if path.exists() else []


def text_in_prompt(user_prompt: str) -> tuple[str, str]:
    """(headline, text) as sent to the model, from a classifier or ranker user prompt."""
    head = re.search(r"^Headline: (.*)$", user_prompt, re.M)
    text = re.search(r"^Text \(first \d+ characters\): (.*)$", user_prompt, re.M)
    return (head.group(1) if head else None, text.group(1) if text else None)


def classifier_fingerprint(cb: dict, rec: dict) -> str:
    """Recompute 03_classifier.py's run fingerprint for the current codebook and the record's settings."""
    system, schema = clf.build_system_prompt(cb), clf.json_schema(cb)
    sha = hashlib.sha256((system + json.dumps(schema, sort_keys=True)).encode()).hexdigest()
    return hashlib.sha256((sha + rec.get("model", "") + rec.get("api", "")
                           + json.dumps(rec.get("params", {}), sort_keys=True)).encode()).hexdigest()


def check_order(df: pd.DataFrame, key: str, issues: Issues, component: str) -> None:
    """Ranks 1..n and order: key descending (missing last), article id ascending."""
    if list(df["rank"]) != list(range(1, len(df) + 1)):
        issues.add("error", component, "ranks_not_1_to_n", "rank column is not 1..n in file order")
    exp = df.assign(_missing=df[key].isna(), _k=df[key].fillna(0)).sort_values(
        ["_missing", "_k", "article_id"], ascending=[True, False, True], kind="stable")
    if list(exp["article_id"]) != list(df["article_id"]):
        first = next(i for i, (a, b) in enumerate(zip(exp["article_id"], df["article_id"])) if a != b)
        issues.add("error", component, "ranking_order", f"order differs from {key} desc / id asc from rank {first + 1}",
                   df["article_id"].iloc[first])


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--articles", type=Path, required=True)
    ap.add_argument("--links-csv", type=Path, help="Candidate list used for the run (column 'link')")
    ap.add_argument("--labels", type=Path, required=True, help="labels.jsonl from 03_classifier.py")
    ap.add_argument("--ranking-dir", type=Path, required=True, help="Output folder of 04_ranker.py")
    ap.add_argument("--baseline-dir", type=Path, help="Output folder of 05_baseline_tfidf.py (optional)")
    ap.add_argument("--id-col", default="Link")
    ap.add_argument("--headline-col", default="Headline")
    ap.add_argument("--text-col", default="Article")
    ap.add_argument("--out-dir", type=Path)
    args = ap.parse_args(argv)
    issues, counts = Issues(), {}
    out_dir = args.out_dir or args.ranking_dir / "verification"

    # ------------------------------------------------------------------ input
    table = pq.read_table(args.articles)
    need = [args.id_col, args.headline_col, args.text_col]
    missing = [c for c in need if c not in table.column_names]
    if missing:
        print(f"Required columns missing from {args.articles}: {missing}", file=sys.stderr)
        return 1
    for p in cln.check_columns(table, cln.expected_schema()):
        issues.add("error" if p.startswith(("missing", "type")) else "warning", "input", "schema_vs_readme", p)
    df = table.select(need).to_pandas()
    df.columns = ["article_id", "headline", "text"]
    counts["input_rows"] = {"n": len(df), "reason": f"rows in {args.articles}"}
    if args.links_csv:
        wanted = set(pd.read_csv(args.links_csv, usecols=["link"], encoding="utf-8-sig")["link"])
        df = df[df["article_id"].isin(wanted)]
        counts["candidates"] = {"n": len(df), "reason": f"kept because listed in {args.links_csv}"}
        if len(df) < len(wanted):
            issues.add("error", "input", "candidate_not_in_input", f"{len(wanted) - len(df)} listed ids not in {args.articles}")
    else:
        counts["candidates"] = {"n": len(df), "reason": "all input rows"}
    for a in df.loc[df["article_id"].duplicated(), "article_id"]:
        issues.add("error", "input", "duplicate_article_id", "article id appears more than once", a)
    for col in ("headline", "text"):
        for a in df.loc[df[col].fillna("").str.strip() == "", "article_id"]:
            issues.add("warning", "input", f"empty_{col}", f"{col} is empty", a)
    cand = set(df["article_id"])
    art = df.drop_duplicates("article_id").set_index("article_id")

    cb = clf.load_codebook()
    allowed = {"topics": set(cb["topic_ids"]), "sectors": set(cb["sector_ids"]),
               "structural_themes": set(cb["themes"]), "geographies": set(clf.ISO2) | set(cb["geo_regions"])}

    # ------------------------------------------------------------------ classifier
    lab_recs = read_jsonl(args.labels)
    by_id = {}
    for r in lab_recs:
        by_id.setdefault(r.get("article_id") or r.get("link"), []).append(r)
    for a, recs in by_id.items():
        if len(recs) > 1:
            issues.add("warning", "classifier", "duplicate_records", f"{len(recs)} records; the last is used", a)
    labels = {a: recs[-1] for a, recs in by_id.items()}
    current_fp = {}
    n_lab_ok = 0
    for a in sorted(cand):
        r = labels.get(a)
        if r is None:
            issues.add("warning", "classifier", "missing_classification", "no saved classification: ranked on text only", a)
            continue
        if r.get("error"):
            issues.add("error", "classifier", "failed_model_call", str(r["error"])[:200], a)
            continue
        n_lab_ok += 1
        if r.get("financial_scope") not in cb["scope"]:
            issues.add("error", "classifier", "invalid_scope", f"financial_scope {r.get('financial_scope')!r}", a)
        for d in DIMS:
            labs = r.get(d) or []
            for x in labs:
                if x not in allowed[d]:
                    issues.add("error", "classifier", "label_not_in_codebook", f"{d}: {x}", a)
            for x in labs:
                if any(o.startswith(x + ".") for o in labs):
                    issues.add("warning", "classifier", "parent_with_child", f"{d}: {x}", a)
        if r.get("financial_scope") == "out_of_scope" and any(r.get(d) for d in DIMS):
            issues.add("error", "classifier", "out_of_scope_with_labels", "out_of_scope article has labels", a)
        # evidence against the article text and traceability of the input
        src = f"{art.at[a, 'headline']}\n{clf.article_text(art.at[a, 'text'] or '')}"
        ph, pt = text_in_prompt(r.get("user_prompt", ""))
        if ph is None or (ph, pt) != (art.at[a, "headline"], clf.article_text(art.at[a, "text"] or "")):
            issues.add("warning", "classifier", "input_not_traceable", "text sent to the model differs from the article", a)
        ev = r.get("evidence") or {}
        if "evidence" not in r:
            issues.add("warning", "classifier", "no_evidence_field", "record has no evidence (older prompt)", a)
        else:
            checks = [("financial_scope", r.get("financial_scope"), ev.get("financial_scope", ""))]
            checks += [(d, x, (ev.get(d) or {}).get(x, "")) for d in DIMS for x in r.get(d) or []]
            for d, x, e in checks:
                if not clf.evidence_found(e, src)[0]:
                    issues.add("warning", "classifier", "evidence_not_in_text", f"{d}={x}: {e[:120]!r}", a)
        key = json.dumps([r.get("model"), r.get("api"), r.get("params")], sort_keys=True)
        if key not in current_fp:
            current_fp[key] = classifier_fingerprint(cb, r)
        if r.get("prompt_sha256") and r["prompt_sha256"] != current_fp[key]:
            issues.add("warning", "classifier", "made_with_other_codebook",
                       "labels were made with a prompt/codebook different from the current codebook.md", a)
    counts["classified"] = {"n": n_lab_ok, "reason": f"candidates with an error-free record in {args.labels}"}

    # ------------------------------------------------------------------ ranker: brief analysis
    rd = args.ranking_dir
    bi = json.loads((rd / "brief_interpretation.json").read_text(encoding="utf-8"))
    brief_text = (rd / "brief.txt").read_text(encoding="utf-8").strip()
    brief = bi["interpretation"]
    if bi.get("brief", "").strip() != brief_text:
        issues.add("error", "ranker", "brief_mismatch", "brief.txt differs from the brief in brief_interpretation.json")
    if bi.get("rubric") != "v3" or "central_priorities" not in brief:
        issues.add("error", "ranker", "rubric_version", f"rubric {bi.get('rubric')!r}: this verifier checks rubric v3 output")
        return finish(issues, counts, out_dir)
    dims_of = rk.category_dimensions(cb)
    req_ids = set()
    for name, _, _ in rk.LISTS:
        for it in brief[name]:
            req_ids.add(it["id"])
            if not clf.evidence_found(it.get("brief_quote", ""), brief_text)[0]:
                issues.add("warning", "ranker", "brief_quote_not_in_brief", f"{it['id']}: {it.get('brief_quote', '')!r}")
            for c in it.get("categories", []):
                if c not in dims_of:
                    issues.add("error", "ranker", "brief_category_not_in_codebook", f"{it['id']}: {c}")
    if not brief["central_priorities"]:
        issues.add("error", "ranker", "no_central_priority", "the brief analysis has no central priority")

    # ------------------------------------------------------------------ ranker: scores
    sc_by = {}
    for r in read_jsonl(rd / "scores.jsonl"):
        sc_by.setdefault(r["article_id"], []).append(r)
    for a, recs in sc_by.items():
        if len(recs) > 1:
            issues.add("info", "ranker", "duplicate_records", f"{len(recs)} records (retries); the last is used", a)
        if a not in cand:
            issues.add("error", "ranker", "rated_article_not_candidate", "rated article is not among the candidates", a)
    scores = {a: recs[-1] for a, recs in sc_by.items()}
    runs = read_jsonl(rd / "runs.jsonl")
    run = runs[-1] if runs else {}
    settings = {json.dumps([r.get("model"), r.get("api"), r.get("params"), r.get("fingerprint")], sort_keys=True)
                for r in scores.values()}
    if len(settings) > 1:
        issues.add("error", "ranker", "mixed_settings", f"{len(settings)} different model/parameter/prompt settings in one run")
    called = {c.get("article_id") for c in read_jsonl(rd / "calls.jsonl") if c.get("step") == "rating"}
    failed_attempts = Counter(c.get("article_id") for c in read_jsonl(rd / "calls.jsonl")
                              if c.get("step") == "rating" and c.get("error"))
    n_rated = 0
    for a in sorted(cand):
        r = scores.get(a)
        if r is None:
            issues.add("error", "ranker", "missing_rating", "candidate has no rating record", a)
            continue
        if a not in called:
            issues.add("error", "ranker", "rating_without_logged_call", "no model call logged for this article", a)
        if failed_attempts[a]:
            issues.add("info", "ranker", "failed_attempts", f"{failed_attempts[a]} failed call attempt(s) logged", a)
        if r.get("error"):
            issues.add("error", "ranker", "failed_model_call", str(r["error"])[:200], a)
            continue
        s = r.get("score")
        if isinstance(s, bool) or not isinstance(s, int) or s not in (0, 1, 2, 3):
            issues.add("error", "ranker", "score_out_of_range", f"score {s!r}", a)
            continue
        n_rated += 1
        chars = run.get("text_chars", 500)
        src = f"{art.at[a, 'headline']}\n{rk.prepare_text(art.at[a, 'text'] or '', chars)}"
        ph, pt = text_in_prompt(r.get("user_prompt", ""))
        if ph is None or (ph, pt) != (art.at[a, "headline"], rk.prepare_text(art.at[a, "text"] or "", chars)):
            issues.add("warning", "ranker", "input_not_traceable", "text sent to the model differs from the article", a)
        ev_ok = clf.evidence_found(r.get("evidence", ""), src)[0]
        if not ev_ok:
            issues.add("warning", "ranker", "evidence_not_in_text", repr(r.get("evidence", ""))[:150], a)
        # ---- conflicts for closer review
        p_st = {k: v for k, v in (r.get("priorities_status") or {}).items()}
        c_st = r.get("constraints_status") or {}
        if None in p_st.values() or None in c_st.values():
            issues.add("warning", "ranker", "missing_status", f"priorities {p_st}; constraints {c_st}", a)
        else:
            implied = rk.implied_score(p_st, c_st)
            if implied is not None and implied != s:
                issues.add("review", "ranker", "score_vs_rule", f"score {s}, rubric rule on the statuses gives {implied}", a)
        rat = r.get("rationale", "")
        lead = re.match(r"\s*([0-3])\s*:", rat)
        if lead and int(lead.group(1)) != s:
            issues.add("review", "ranker", "rationale_score_mismatch", f"rationale starts with {lead.group(1)}, score is {s}", a)
        ids = set(rk.REQ_ID.findall(rat))
        if not ids:
            issues.add("review", "ranker", "rationale_without_requirement", "rationale names no requirement id", a)
        for x in sorted(ids - req_ids):
            issues.add("review", "ranker", "rationale_unknown_requirement", f"rationale cites {x}, not in the brief analysis", a)
        for clause in re.split(r"[;.]", rat):
            m = re.search(r"\b(P\d+)\b", clause)
            if m and re.search(r"\bmain topic\b", clause) and not re.search(r"\bnot\b", clause) \
                    and p_st.get(m.group(1)) not in (None, "main_topic"):
                issues.add("review", "ranker", "rationale_status_mismatch",
                           f"rationale says {m.group(1)} is the main topic; recorded status {p_st.get(m.group(1))}", a)
            m = re.search(r"\b(C\d+)\b", clause)
            if m and re.search(r"\bnot (?:been )?met\b", clause) and c_st.get(m.group(1)) not in (None, "not_met", "partly_met", "unclear"):
                issues.add("review", "ranker", "rationale_status_mismatch",
                           f"rationale says {m.group(1)} is not met; recorded status {c_st.get(m.group(1))}", a)
        if r.get("label_text_conflicts"):
            issues.add("review", "ranker", "label_text_conflict", " | ".join(r["label_text_conflicts"])[:200], a)
        if s >= 2 and not ev_ok:
            issues.add("review", "ranker", "high_score_unverified_evidence", f"score {s} with evidence not found in the text", a)
    counts["rated"] = {"n": n_rated, "reason": "candidates with a valid 0-3 score"}

    # ------------------------------------------------------------------ ranker: ranking files
    full = pd.read_csv(rd / "ranking_full.csv")
    counts["ranked"] = {"n": len(full), "reason": "rows in ranking_full.csv"}
    for a in full.loc[full["article_id"].duplicated(), "article_id"]:
        issues.add("error", "ranker", "duplicate_in_ranking", "article appears twice in ranking_full.csv", a)
    if set(full["article_id"]) != cand:
        issues.add("error", "ranker", "ranking_vs_candidates",
                   f"{len(cand - set(full['article_id']))} candidates missing, {len(set(full['article_id']) - cand)} extra")
    for a, s in zip(full["article_id"], full["score"]):
        r = scores.get(a)
        want = None if r is None or r.get("error") else r.get("score")
        got = None if pd.isna(s) else int(s)
        if got != want:
            issues.add("error", "ranker", "ranking_score_mismatch", f"ranking_full.csv {got} vs scores.jsonl {want}", a)
    check_order(full, "score", issues, "ranker")
    top = pd.read_csv(rd / "top_k.csv")
    k = min(run.get("top_k", 6), int(full["score"].notna().sum()))
    counts["top_k"] = {"n": len(top), "reason": f"top_k={run.get('top_k')} (returned min(top_k, rated) = {k})"}
    if list(top["article_id"]) != list(full["article_id"].head(k)):
        issues.add("error", "ranker", "top_k_mismatch", f"top_k.csv is not the first {k} rows of ranking_full.csv")

    # ------------------------------------------------------------------ baseline
    if args.baseline_dir:
        bd = args.baseline_dir
        bl = pd.read_csv(bd / "ranking_full.csv")
        cfg = json.loads((bd / "config.json").read_text(encoding="utf-8"))
        counts["baseline_ranked"] = {"n": len(bl), "reason": f"rows in {bd / 'ranking_full.csv'}"}
        if (bd / "brief.txt").read_text(encoding="utf-8").strip() != brief_text:
            issues.add("error", "baseline", "brief_mismatch", "baseline brief differs from the AI ranker brief")
        for a in bl.loc[bl["article_id"].duplicated(), "article_id"]:
            issues.add("error", "baseline", "duplicate_in_ranking", "article appears twice", a)
        if set(bl["article_id"]) != cand:
            issues.add("error", "baseline", "candidates_differ_from_ai",
                       f"{len(cand - set(bl['article_id']))} AI candidates missing, {len(set(bl['article_id']) - cand)} extra")
        bad = bl[(bl["similarity"] < -1e-9) | (bl["similarity"] > 1 + 1e-9)]
        for a, s in zip(bad["article_id"], bad["similarity"]):
            issues.add("error", "baseline", "similarity_out_of_range", f"similarity {s}", a)
        check_order(bl, "similarity", issues, "baseline")
        btop = pd.read_csv(bd / "top_k.csv")
        bk = min(cfg.get("top_k", 6), len(bl))
        if list(btop["article_id"]) != list(bl["article_id"].head(bk)):
            issues.add("error", "baseline", "top_k_mismatch", f"top_k.csv is not the first {bk} rows")

    return finish(issues, counts, out_dir)


def finish(issues: Issues, counts: dict, out_dir: Path) -> int:
    out_dir.mkdir(parents=True, exist_ok=True)
    cols = ["severity", "component", "check", "article_id", "detail"]
    pd.DataFrame(issues.rows, columns=cols).to_csv(out_dir / "issues.csv", index=False)
    by_sev = Counter(r["severity"] for r in issues.rows)
    by_check = Counter(f"{r['severity']}:{r['component']}:{r['check']}" for r in issues.rows)
    verdict = "fail" if by_sev["error"] else "pass_with_warnings" if (by_sev["warning"] or by_sev["review"]) else "pass"
    summary = {"verified_at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "verdict": verdict,
               "counts": counts, "issues_by_severity": dict(by_sev), "issues_by_check": dict(sorted(by_check.items()))}
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    for name, c in counts.items():
        print(f"{name}: {c['n']} ({c['reason']})")
    print(f"Verdict: {verdict}. Issues by severity: {dict(by_sev) or 'none'}")
    for k, v in sorted(by_check.items()):
        print(f"  {v:3}  {k}")
    print(f"Details: {out_dir / 'issues.csv'}; summary: {out_dir / 'summary.json'}")
    return 1 if by_sev["error"] else 0


if __name__ == "__main__":
    sys.exit(main())
