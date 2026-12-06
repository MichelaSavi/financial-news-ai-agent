"""Evaluator: consistency and robustness checks without human annotations (plan.md section 7.2).

Runs automatically on the saved outputs of one brief (classifier labels, AI
ranker run v3) and makes only a small, bounded number of new model calls.
Human annotations are never read; the experimental evaluation with human
relevance judgments (NDCG@10, Precision@10) stays in 06_evaluate_rankings.py.
Stability measures robustness, not semantic correctness: a model can repeat the
same wrong judgment.

Sample (shared by checks 1 and 2): at most --sample-size articles (default 10),
drawn with a fixed seed (default 42) from the candidates that have both a saved
classification and a saved score. Stratified so the ranking check is informative:
up to half are drawn from articles with a saved score above 0, the rest from
articles scored 0 (random.Random(seed).sample on article ids sorted
alphabetically, each stratum separately). The selection is saved in sample.csv.

Checks
1. Classification consistency (one new classifier call per sampled article):
   the article is classified again with the same model, parameters, prompt and
   codebook as the saved labels (checked by fingerprint), and the two label sets
   are compared per dimension with Jaccard similarity. A pair where both sets are
   empty is counted separately (agreement on absence, not evidence of accuracy)
   and left out of the mean. Labels present in only one run are listed as
   unstable; the financial scope is compared too.
2. Ranking robustness to a paraphrase (1 paraphrase call unless --paraphrase is
   given, 1 brief-analysis call, one rating call per sampled article): the brief
   is rewritten once with the same meaning and conditions. The paraphrase's brief
   analysis is compared with the original's (categories of constraints and
   priorities); if they differ, the comparison is flagged, because differences
   would then not be evidence of instability. The sampled articles are rated
   under the paraphrase, ranked with the ranker's own rule, and compared with the
   saved ranking of the same articles: Top-k overlap (k = min(6, sample size)),
   entries and exits, rank changes, score changes.
3. Input-order stability:
   a. Python ordering (no model calls, all candidates): the saved scores are
      shuffled with the seed and reversed, re-ranked with the ranker's rule, and
      compared with ranking_full.csv. This checks the sorting and tie rule only.
   b. Model sensitivity to input order: not run by default. In 04_ranker.py each
      article is rated in its own call, so the model never sees the other
      articles or their order; a re-run in another order would measure repeat
      stability of the calls, not order sensitivity. --order-model-test re-rates
      the sample in shuffled order (one call per article) if wanted.
4. Evidence and output verification (no model calls, all candidates): runs
   07_verifier.py - valid codebook categories, scores 0-3, quotes present in the
   original texts, ids and outputs complete and correctly ordered - and reports
   its errors, warnings and review flags. Review flags are doubtful explanations
   to look at, not certain errors.

Model settings: the base URL comes from LLM_BASE_URL; model, API and parameters
are taken from the saved records, so repeats use exactly the original settings.
Without LLM_BASE_URL, or if the server fails, checks 1-2 are reported as not run.

Usage (from the repository root)
    LLM_BASE_URL=http://<server>:11434 uv run --no-project --with pandas --with pyarrow \
        python src/08_evaluator.py --articles data/derived/sample_400_gaussian_dates.parquet \
        --links-csv annotazioni_manuali_50.csv \
        --labels data/derived/classifications/annotazioni_manuali_50/labels.jsonl \
        --ranking-dir data/derived/rankings/brief_328f7e8197/ai_ranker_rubric_v3 \
        --baseline-dir data/derived/rankings/brief_328f7e8197/baseline_tfidf

Output (default <ranking-dir>/evaluation/)
    report.md, summary.json, sample.csv, classification_repeat.csv, unstable_labels.csv,
    paraphrase.json, paraphrase_ranking.csv, order_check.json, calls.jsonl (every new
    model call: prompt, raw output, model, parameters), verification/ (07_verifier.py output)
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import random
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
vf = _load("verifier", "07_verifier.py")
DIMS = clf.DIMENSIONS


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def jaccard(a: set, b: set) -> float | None:
    return None if not a and not b else len(a & b) / len(a | b)


def latest(path: Path, key: str) -> dict[str, dict]:
    out = {}
    for r in vf.read_jsonl(path):
        out[r.get(key) or r.get("link")] = r
    return out


def client_from(rec: dict, schema: dict, base: str):
    p = rec.get("params") or {}
    return clf.Client(base, rec["model"], rec.get("api", "ollama"), os.environ.get("LLM_API_KEY"),
                      p.get("num_ctx", 8192), schema, p.get("think", False))


PARAPHRASE_PROMPT = """Rewrite the analyst's news brief below with different words but exactly the same meaning.
Keep every condition and information need: the same regions, sectors, types of entities, time frame and topics.
Do not add, remove, narrow or broaden anything. Answer with JSON {"paraphrase": "..."}."""


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--articles", type=Path, required=True)
    ap.add_argument("--links-csv", type=Path)
    ap.add_argument("--labels", type=Path, required=True)
    ap.add_argument("--ranking-dir", type=Path, required=True, help="An AI ranker (rubric v3) output folder")
    ap.add_argument("--baseline-dir", type=Path, help="Passed to the verifier (optional)")
    ap.add_argument("--sample-size", type=int, default=10)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--top-k", type=int, default=6)
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--paraphrase", help="Use this paraphrase instead of generating one")
    g.add_argument("--paraphrase-file", type=Path)
    ap.add_argument("--skip-classification-repeat", action="store_true")
    ap.add_argument("--skip-paraphrase", action="store_true")
    ap.add_argument("--order-model-test", action="store_true", help="Also re-rate the sample in shuffled order")
    ap.add_argument("--id-col", default="Link")
    ap.add_argument("--headline-col", default="Headline")
    ap.add_argument("--text-col", default="Article")
    ap.add_argument("--out-dir", type=Path)
    args = ap.parse_args(argv)

    rd = args.ranking_dir
    out = args.out_dir or rd / "evaluation"
    out.mkdir(parents=True, exist_ok=True)
    calls_log = out / "calls.jsonl"
    summary = {"started": now(), "ranking_dir": str(rd), "seed": args.seed, "sample_size_max": args.sample_size,
               "checks": {}, "not_run": []}
    t0 = time.time()

    # ------------------------------------------------------------------ saved outputs
    df = pq.read_table(args.articles, columns=[args.id_col, args.headline_col, args.text_col]).to_pandas()
    df.columns = ["article_id", "headline", "text"]
    if args.links_csv:
        df = df[df["article_id"].isin(set(pd.read_csv(args.links_csv, usecols=["link"], encoding="utf-8-sig")["link"]))]
    art = df.drop_duplicates("article_id").set_index("article_id")
    labels = {a: r for a, r in latest(args.labels, "article_id").items() if not r.get("error")}
    scores = {a: r for a, r in latest(rd / "scores.jsonl", "article_id").items()
              if not r.get("error") and r.get("score") in (0, 1, 2, 3)}
    bi = json.loads((rd / "brief_interpretation.json").read_text(encoding="utf-8"))
    brief_text = (rd / "brief.txt").read_text(encoding="utf-8").strip()
    brief = bi["interpretation"]
    if bi.get("rubric") != "v3":
        print("The evaluator works on rubric v3 ranker runs only.", file=sys.stderr)
        return 2
    run = (vf.read_jsonl(rd / "runs.jsonl") or [{}])[-1]
    text_chars = run.get("text_chars", 500)
    cb = clf.load_codebook()
    dims = rk.category_dimensions(cb)

    # ------------------------------------------------------------------ sample
    eligible = sorted(a for a in art.index if a in labels and a in scores)
    pos = [a for a in eligible if scores[a]["score"] > 0]
    zero = [a for a in eligible if scores[a]["score"] == 0]
    rng = random.Random(args.seed)
    n = min(args.sample_size, len(eligible))
    n_pos = min(len(pos), n // 2)
    sample = sorted(rng.sample(pos, n_pos) + rng.sample(zero, min(len(zero), n - n_pos)))
    pd.DataFrame({"article_id": sample, "saved_score": [scores[a]["score"] for a in sample],
                  "headline": [art.at[a, "headline"] for a in sample]}).to_csv(out / "sample.csv", index=False)
    summary["sample"] = {"n": len(sample), "eligible": len(eligible), "with_saved_score_above_0": n_pos,
                         "rule": f"stratified: up to half from saved score > 0, rest from score 0; "
                                 f"random.Random({args.seed}).sample on sorted ids"}
    print(f"Candidates {len(art)}; eligible (saved labels and score) {len(eligible)}; "
          f"sample {len(sample)} ({n_pos} with saved score > 0), seed {args.seed}")

    base = os.environ.get("LLM_BASE_URL")
    n_calls = {"classification_repeat": 0, "paraphrase": 0, "brief_analysis": 0, "rating": 0, "order_rating": 0}

    def calls_made(step: str) -> int:
        return sum(1 for c in vf.read_jsonl(calls_log) if c.get("step") == step)

    # ------------------------------------------------------------------ 1. classification consistency
    if args.skip_classification_repeat:
        summary["not_run"].append({"check": "classification_repeat", "reason": "skipped by option"})
    elif not base:
        summary["not_run"].append({"check": "classification_repeat", "reason": "LLM_BASE_URL not set"})
    else:
        ref = labels[sample[0]]
        fp_now = vf.classifier_fingerprint(cb, ref)
        if ref.get("prompt_sha256") != fp_now:
            summary["not_run"].append({"check": "classification_repeat",
                                       "reason": "saved labels were made with another codebook/prompt version"})
        else:
            system, schema = clf.build_system_prompt(cb), clf.json_schema(cb)
            cc = client_from(ref, schema, base)
            rows, unstable = [], []
            for a in sample:
                user = clf.user_prompt(art.at[a, "headline"], art.at[a, "text"])
                raw, info = rk.call_json(cc, system, user, calls_log, {"step": "classification_repeat", "article_id": a})
                if raw is None:
                    rows.append({"article_id": a, "error": info["error"]})
                    continue
                new = clf.clean_labels(raw, cb, f"{art.at[a, 'headline']}\n{clf.article_text(art.at[a, 'text'])}")
                old = labels[a]
                row = {"article_id": a, "headline": art.at[a, "headline"][:90],
                       "same_prompt_as_saved": user == old.get("user_prompt"),
                       "scope_saved": old["financial_scope"], "scope_repeat": new["financial_scope"],
                       "scope_equal": old["financial_scope"] == new["financial_scope"]}
                for d in DIMS:
                    o, nw = set(old.get(d) or []), set(new.get(d) or [])
                    row[f"jaccard_{d}"] = jaccard(o, nw)
                    row[f"both_empty_{d}"] = not o and not nw
                    for x in sorted(o - nw):
                        unstable.append({"article_id": a, "dimension": d, "label": x, "present_in": "saved only"})
                    for x in sorted(nw - o):
                        unstable.append({"article_id": a, "dimension": d, "label": x, "present_in": "repeat only"})
                if old["financial_scope"] != new["financial_scope"]:
                    unstable.append({"article_id": a, "dimension": "financial_scope",
                                     "label": f"{old['financial_scope']} -> {new['financial_scope']}", "present_in": "both"})
                rows.append(row)
            cr = pd.DataFrame(rows)
            cr.to_csv(out / "classification_repeat.csv", index=False)
            pd.DataFrame(unstable, columns=["article_id", "dimension", "label", "present_in"]).to_csv(
                out / "unstable_labels.csv", index=False)
            ok = cr[cr.get("error").isna()] if "error" in cr else cr
            res = {"articles": len(sample), "failed_calls": int(cr["error"].notna().sum()) if "error" in cr else 0,
                   "scope_agreement": round(float(ok["scope_equal"].mean()), 3) if len(ok) else None,
                   "unstable_labels": len(unstable), "per_dimension": {}}
            for d in DIMS:
                vals = ok[f"jaccard_{d}"].dropna()
                res["per_dimension"][d] = {"mean_jaccard": round(float(vals.mean()), 3) if len(vals) else None,
                                           "articles_compared": int(len(vals)),
                                           "both_empty": int(ok[f"both_empty_{d}"].sum()),
                                           "identical": int((vals == 1).sum())}
            res["articles_identical_in_all_dimensions"] = int(sum(
                r["scope_equal"] and all(pd.isna(r[f"jaccard_{d}"]) or r[f"jaccard_{d}"] == 1.0 for d in DIMS)
                for _, r in ok.iterrows()))
            summary["checks"]["classification_repeat"] = res
        n_calls["classification_repeat"] = calls_made("classification_repeat")

    # ------------------------------------------------------------------ 2. paraphrase robustness
    k = min(args.top_k, len(sample))
    saved_sample = [scores[a] for a in sample]
    saved_rank = {r["article_id"]: i for i, r in enumerate(rk.rank_records(saved_sample), 1)}
    if args.skip_paraphrase:
        summary["not_run"].append({"check": "paraphrase", "reason": "skipped by option"})
    elif not base:
        summary["not_run"].append({"check": "paraphrase", "reason": "LLM_BASE_URL not set"})
    else:
        ref = scores[sample[0]]
        para = args.paraphrase or (args.paraphrase_file.read_text(encoding="utf-8").strip() if args.paraphrase_file else None)
        source = "given by the user" if para else "generated by the model"
        if not para:
            pc = client_from(ref, {"type": "object", "properties": {"paraphrase": {"type": "string"}},
                                   "required": ["paraphrase"]}, base)
            raw, info = rk.call_json(pc, PARAPHRASE_PROMPT, f"Brief: {brief_text}", calls_log, {"step": "paraphrase"})
            para = (raw or {}).get("paraphrase", "").strip()
        n_calls["paraphrase"] = calls_made("paraphrase")
        if not para:
            summary["not_run"].append({"check": "paraphrase", "reason": "no paraphrase could be generated"})
        else:
            bc = client_from(ref, rk.brief_schema(cb), base)
            raw, info = rk.call_json(bc, rk.brief_prompt(cb), f"Brief: {para}", calls_log, {"step": "brief_analysis"})
            n_calls["brief_analysis"] = calls_made("brief_analysis")
            if raw is None:
                summary["not_run"].append({"check": "paraphrase", "reason": f"brief analysis failed: {info['error']}"})
            else:
                pbrief = rk.validate_brief(raw, cb, para)
                cats = lambda b, name: sorted({c for it in b[name] for c in it["categories"]})  # noqa: E731
                equivalence = {name: {"original": cats(brief, name), "paraphrase": cats(pbrief, name),
                                      "items_original": len(brief[name]), "items_paraphrase": len(pbrief[name])}
                               for name, _, _ in rk.LISTS}
                equivalent = all(v["original"] == v["paraphrase"] for name, v in equivalence.items()
                                 if name != "preferred_aspects")
                rc = client_from(ref, rk.rating_schema(pbrief), base)
                rsys = rk.rating_prompt(para, pbrief)
                new = []
                for a in sample:
                    text = rk.prepare_text(art.at[a, "text"] or "", text_chars)
                    user, _ = rk.rating_user_prompt(art.at[a, "headline"], text, labels.get(a), pbrief, dims, text_chars)
                    raw, info = rk.call_json(rc, rsys, user, calls_log, {"step": "rating", "article_id": a})
                    rec = {"article_id": a, "score": None, "error": info["error"]} if raw is None else \
                        {"article_id": a, **rk.validate_rating(raw, pbrief, f"{art.at[a, 'headline']}\n{text}")}
                    new.append(rec)
                n_calls["rating"] = calls_made("rating")
                para_rank = {r["article_id"]: i for i, r in enumerate(rk.rank_records(new), 1)}
                newd = {r["article_id"]: r for r in new}
                top_o = {a for a, i in saved_rank.items() if i <= k}
                top_p = {a for a, i in para_rank.items() if i <= k}
                pos_union = {a for a in sample if scores[a]["score"] > 0 or (newd[a].get("score") or 0) > 0}
                rows = [{"article_id": a, "headline": art.at[a, "headline"][:90],
                         "score_original": scores[a]["score"], "score_paraphrase": newd[a].get("score"),
                         "rank_original": saved_rank[a], "rank_paraphrase": para_rank[a],
                         "rank_change": para_rank[a] - saved_rank[a],
                         "in_top_k_original": a in top_o, "in_top_k_paraphrase": a in top_p,
                         "rationale_paraphrase": newd[a].get("rationale", ""), "problems": ";".join(newd[a].get("problems", []))}
                        for a in sample]
                pr = pd.DataFrame(rows).sort_values("rank_original")
                pr.to_csv(out / "paraphrase_ranking.csv", index=False)
                (out / "paraphrase.json").write_text(json.dumps(
                    {"original_brief": brief_text, "paraphrase": para, "source": source,
                     "identical_to_original": " ".join(para.lower().split()) == " ".join(brief_text.lower().split()),
                     "brief_analysis_paraphrase": pbrief, "equivalence": equivalence,
                     "constraints_and_priorities_equivalent": equivalent}, indent=2, ensure_ascii=False), encoding="utf-8")
                summary["checks"]["paraphrase"] = {
                    "paraphrase": para, "source": source, "brief_analysis_equivalent": equivalent,
                    "k": k, f"overlap_at_{k}": round(len(top_o & top_p) / k, 3) if k else None,
                    "entered_top_k": sorted(top_p - top_o), "left_top_k": sorted(top_o - top_p),
                    "articles_with_rank_change": int((pr["rank_change"] != 0).sum()),
                    "mean_abs_rank_change": round(float(pr["rank_change"].abs().mean()), 3),
                    "articles_with_score_change": int((pr["score_original"] != pr["score_paraphrase"]).sum()),
                    "failed_ratings": int(pr["score_paraphrase"].isna().sum()),
                    "articles_scored_above_0_in_either": len(pos_union),
                    "note": "ties at the same score are ordered by article id, so overlap among score-0 articles "
                            "says little; see articles_scored_above_0_in_either"}
                if not equivalent:
                    summary["checks"]["paraphrase"]["warning"] = (
                        "the paraphrase's brief analysis has different constraint or priority categories: "
                        "differences in ranking are not evidence of instability")

    # ------------------------------------------------------------------ 3. input order
    all_recs = list(scores.values())
    saved_order = list(pd.read_csv(rd / "ranking_full.csv")["article_id"])
    rule_order = [r["article_id"] for r in rk.rank_records(all_recs)]
    shuffled = list(all_recs)
    random.Random(args.seed).shuffle(shuffled)
    order = {"python_ordering": {
        "articles": len(all_recs), "model_calls": 0,
        "saved_ranking_matches_rule": rule_order == [a for a in saved_order if a in scores],
        "same_ranking_after_shuffle": [r["article_id"] for r in rk.rank_records(shuffled)] == rule_order,
        "same_ranking_after_reverse": [r["article_id"] for r in rk.rank_records(all_recs[::-1])] == rule_order,
        "what_it_shows": "the sorting and tie rule are deterministic; not a test of the model"}}
    if args.order_model_test and base:
        ref = scores[sample[0]]
        rc = client_from(ref, rk.rating_schema(brief), base)
        rsys = rk.rating_prompt(brief_text, brief)
        sh = list(sample)
        random.Random(args.seed + 1).shuffle(sh)
        changed = []
        for a in sh:
            text = rk.prepare_text(art.at[a, "text"] or "", text_chars)
            user, _ = rk.rating_user_prompt(art.at[a, "headline"], text, labels.get(a), brief, dims, text_chars)
            raw, _ = rk.call_json(rc, rsys, user, calls_log, {"step": "order_rating", "article_id": a})
            s = (raw or {}).get("score")
            if s != scores[a]["score"]:
                changed.append({"article_id": a, "saved": scores[a]["score"], "reordered": s})
        n_calls["order_rating"] = calls_made("order_rating")
        order["model_order_test"] = {"articles": len(sh), "order": sh, "score_changes": changed}
    else:
        summary["not_run"].append({"check": "model_order_sensitivity", "reason":
                                   "not run by default: each article is rated in its own call and the model never sees "
                                   "other articles, so input order cannot reach the model; use --order-model-test to "
                                   "re-rate the sample in shuffled order" + ("" if base else " (LLM_BASE_URL not set)")})
    (out / "order_check.json").write_text(json.dumps(order, indent=2), encoding="utf-8")
    summary["checks"]["input_order"] = order

    # ------------------------------------------------------------------ 4. evidence and output verification
    vargs = ["--articles", str(args.articles), "--labels", str(args.labels), "--ranking-dir", str(rd),
             "--out-dir", str(out / "verification"), "--id-col", args.id_col, "--headline-col", args.headline_col,
             "--text-col", args.text_col]
    if args.links_csv:
        vargs += ["--links-csv", str(args.links_csv)]
    if args.baseline_dir:
        vargs += ["--baseline-dir", str(args.baseline_dir)]
    print("--- verification (07_verifier.py) ---")
    vf.main(vargs)
    vsum = json.loads((out / "verification" / "summary.json").read_text(encoding="utf-8"))
    vis = pd.read_csv(out / "verification" / "issues.csv")
    summary["checks"]["verification"] = {"verdict": vsum["verdict"], "issues_by_severity": vsum["issues_by_severity"],
                                         "articles_verified": vsum["counts"].get("candidates", {}).get("n")}

    # ------------------------------------------------------------------ report
    summary["model_calls"] = {**n_calls, "total": sum(n_calls.values())}
    summary["finished"], summary["seconds"] = now(), round(time.time() - t0, 1)
    (out / "summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    write_report(out, summary, vis, art)
    print(f"Report: {out / 'report.md'}")
    return 0


def write_report(out: Path, s: dict, vis: pd.DataFrame, art: pd.DataFrame) -> None:
    L = ["# Evaluator report", "",
         f"Ranking run: `{s['ranking_dir']}`. Started {s['started']}, {s['seconds']} s.", "",
         "> Stability measures robustness, not semantic correctness: a model can repeat the same wrong judgment. "
         "None of these numbers is an accuracy.", "",
         f"**Sample:** {s['sample']['n']} of {s['sample']['eligible']} eligible articles "
         f"({s['sample']['with_saved_score_above_0']} with a saved score above 0). Rule: {s['sample']['rule']}.", ""]
    c = s["checks"].get("classification_repeat")
    L += ["## 1. Classification consistency (Jaccard, saved vs one repeat)", ""]
    if c:
        L += ["| Dimension | Mean Jaccard | Articles compared | Both empty | Identical |", "|---|---|---|---|---|"]
        L += [f"| {d} | {v['mean_jaccard']} | {v['articles_compared']} | {v['both_empty']} | {v['identical']} |"
              for d, v in c["per_dimension"].items()]
        L += ["", f"Financial scope agreement: {c['scope_agreement']}. Articles identical in every dimension: "
              f"{c['articles_identical_in_all_dimensions']} of {c['articles']}. Unstable labels: {c['unstable_labels']} "
              f"(`unstable_labels.csv`). Failed calls: {c['failed_calls']}.", ""]
    else:
        L += ["Not run (see the last section).", ""]
    p = s["checks"].get("paraphrase")
    L += ["## 2. Ranking robustness to a paraphrase", ""]
    if p:
        k = p["k"]
        L += [f"Paraphrase ({p['source']}): \"{p['paraphrase']}\"", "",
              f"Brief analysis equivalent to the original (constraints and priorities): **{p['brief_analysis_equivalent']}**"
              + (f" - {p['warning']}" if "warning" in p else ""), "",
              f"- Top-{k} overlap: **{p[f'overlap_at_{k}']}**; entered: {len(p['entered_top_k'])}, left: {len(p['left_top_k'])}",
              f"- Articles with a rank change: {p['articles_with_rank_change']}; mean absolute rank change: {p['mean_abs_rank_change']}",
              f"- Articles with a score change: {p['articles_with_score_change']}; failed ratings: {p['failed_ratings']}",
              f"- Articles scored above 0 in either run: {p['articles_scored_above_0_in_either']} ({p['note']})", "",
              "Details: `paraphrase_ranking.csv`.", ""]
    else:
        L += ["Not run (see the last section).", ""]
    o = s["checks"]["input_order"]
    L += ["## 3. Input-order stability", "",
          f"- Python ordering (no model calls, {o['python_ordering']['articles']} articles): saved ranking follows the rule: "
          f"{o['python_ordering']['saved_ranking_matches_rule']}; same after shuffle: {o['python_ordering']['same_ranking_after_shuffle']}; "
          f"same after reverse: {o['python_ordering']['same_ranking_after_reverse']}. This checks the sorting only, not the model."]
    if "model_order_test" in o:
        m = o["model_order_test"]
        L += [f"- Model test: {m['articles']} articles re-rated in shuffled order; score changes: {len(m['score_changes'])}."]
    else:
        L += ["- Model sensitivity to input order: not run (see the last section)."]
    v = s["checks"]["verification"]
    L += ["", "## 4. Evidence and output verification (07_verifier.py, all candidates)", "",
          f"Articles verified: {v['articles_verified']}. Verdict: **{v['verdict']}**. Issues: {v['issues_by_severity'] or 'none'}.", "",
          "Review flags are doubtful explanations or conflicts to look at, not certain errors. Full list: `verification/issues.csv`.", ""]
    # articles needing attention
    att = {}
    for _, r in vis.iterrows():
        if isinstance(r["article_id"], str) and r["severity"] in ("error", "warning", "review"):
            att.setdefault(r["article_id"], []).append(f"{r['severity']}: {r['check']}")
    if p:
        pr = pd.read_csv(out / "paraphrase_ranking.csv")
        for _, r in pr[pr["score_original"] != pr["score_paraphrase"]].iterrows():
            att.setdefault(r["article_id"], []).append(f"robustness: score {r['score_original']} -> {r['score_paraphrase']} under the paraphrase")
    if c:
        ul = pd.read_csv(out / "unstable_labels.csv")
        for a, grp in ul.groupby("article_id"):
            att.setdefault(a, []).append(f"robustness: {len(grp)} unstable label(s) in the classification repeat")
    L += ["## Articles that need attention", ""]
    if att:
        L += ["| Article | Reasons |", "|---|---|"]
        for a, reasons in sorted(att.items()):
            head = art.at[a, "headline"][:80] if a in art.index else a
            L += [f"| {head} | {'; '.join(sorted(set(reasons)))} |"]
    else:
        L += ["None."]
    mc = s["model_calls"]
    L += ["", "## Effort", "",
          f"New model calls: **{mc['total']}** (classification repeat {mc['classification_repeat']}, paraphrase "
          f"{mc['paraphrase']}, brief analysis {mc['brief_analysis']}, ratings {mc['rating']}, order test {mc['order_rating']}; "
          "failed attempts included). Every call is logged in `calls.jsonl`.", "",
          "## Checks not run", ""]
    L += [f"- {x['check']}: {x['reason']}" for x in s["not_run"]] or ["- None."]
    (out / "report.md").write_text("\n".join(L) + "\n", encoding="utf-8")


if __name__ == "__main__":
    sys.exit(main())
