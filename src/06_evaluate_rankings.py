"""Experimental evaluation only: compare complete rankings with independent human relevance judgments.

Not part of normal use: the AI ranker and the baseline run without it and
without any human labels (plan.md sections 6 and 8).

Inputs
    --judgments  CSV with columns article_id, relevance (0-3, the plan's rubric),
                 made by a person before seeing AI or baseline scores.
    --ranking NAME=PATH   one or more ranking_full.csv files (from 04_ranker.py or
                 05_baseline_tfidf.py), all for the same brief and candidates.

Metrics (fixed here, before any evaluation is run)
- NDCG@k (default k=10), the primary metric when at least k candidates are judged:
  gain = human relevance (linear, 0-3), discount = log2(rank + 1);
  ideal DCG from all judged articles sorted by relevance.
- Precision@k: share of the top k with human relevance 2 or 3; the denominator is
  min(k, number of ranked articles).
- Unjudged articles in a top k count as relevance 0; how many there are is reported.
- Spearman correlation between system order and human relevance over the judged
  articles (average ranks for ties), optional.

Usage
    uv run --no-project --with pandas --with scipy python src/06_evaluate_rankings.py \
        --judgments relevance_judgments.csv \
        --ranking ai=data/derived/rankings/<brief>/ai_ranker/ranking_full.csv \
        --ranking baseline=data/derived/rankings/<brief>/baseline_tfidf/ranking_full.csv \
        --out results/ranking_eval_<brief>.csv
"""

from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

import pandas as pd


def dcg(gains: list[float]) -> float:
    return sum(g / math.log2(i + 2) for i, g in enumerate(gains))


def evaluate(ranking: pd.DataFrame, rel: dict[str, int], k: int) -> dict:
    order = list(ranking.sort_values("rank")["article_id"])
    top = order[:k]
    gains = [rel.get(a, 0) for a in top]
    ideal = sorted(rel.values(), reverse=True)[:k]
    idcg = dcg(ideal)
    judged_ranked = [a for a in order if a in rel]
    spearman = None
    if len(judged_ranked) >= 3:
        s = pd.DataFrame({"sys": range(len(judged_ranked)), "hum": [rel[a] for a in judged_ranked]})
        spearman = round(float((-s["sys"]).corr(s["hum"], method="spearman")), 3)
    return {"candidates_ranked": len(order), "judged_in_ranking": len(judged_ranked),
            f"unjudged_in_top{k}": sum(a not in rel for a in top),
            f"ndcg@{k}": round(dcg(gains) / idcg, 3) if idcg > 0 else None,
            f"precision@{k}": round(sum(g >= 2 for g in gains) / min(k, len(order)), 3) if order else None,
            "spearman": spearman}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--judgments", type=Path, required=True)
    ap.add_argument("--ranking", action="append", required=True, help="NAME=PATH to a ranking_full.csv")
    ap.add_argument("--k", type=int, default=10)
    ap.add_argument("--out", type=Path, help="CSV to write (e.g. results/ranking_eval_<brief>.csv)")
    args = ap.parse_args(argv)

    j = pd.read_csv(args.judgments, encoding="utf-8-sig")
    if not {"article_id", "relevance"} <= set(j.columns):
        print("The judgments need columns article_id and relevance.", file=sys.stderr)
        return 2
    j = j.dropna(subset=["relevance"])
    bad = j[~j["relevance"].isin([0, 1, 2, 3])]
    if len(bad):
        print(f"{len(bad)} judgments are not 0-3: {bad['relevance'].unique().tolist()}", file=sys.stderr)
        return 2
    if j["article_id"].duplicated().any():
        print("Duplicated article_id in the judgments.", file=sys.stderr)
        return 2
    rel = dict(zip(j["article_id"], j["relevance"].astype(int)))
    print(f"Loaded {len(rel)} human relevance judgments from {args.judgments}")
    if len(rel) < args.k:
        print(f"WARNING: fewer than {args.k} judged articles: NDCG@{args.k} is not the primary metric (plan section 8).")

    rows = []
    for spec in args.ranking:
        name, _, path = spec.partition("=")
        r = pd.read_csv(path)
        rows.append({"ranking": name, "file": path, **evaluate(r, rel, args.k)})
    out = pd.DataFrame(rows)
    print(out.drop(columns="file").to_string(index=False))
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        out.to_csv(args.out, index=False)
        print(f"Wrote {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
