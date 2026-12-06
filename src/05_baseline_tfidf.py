"""Keyword baseline: rank articles against a brief with TF-IDF and cosine similarity (plan.md section 6).

Deterministic and independent of the AI: no model calls, no AI labels, no brief
interpretation, no human judgments. It does not read or change the classifier
or the AI ranker outputs.

Method (all settings are saved in config.json)
- Document per article: headline + " " + the first --text-chars characters of
  the article text, prepared like the AI ranker's input ("To contact..."
  boilerplate removed, whitespace collapsed). Default 500 characters, so both
  rankers see the same text. Missing headline or text -> empty string.
- TfidfVectorizer: lowercase, accents stripped (unicode), English stop words,
  default word tokens (2+ alphanumeric characters), unigrams, sublinear TF,
  smooth IDF, L2 normalisation.
- Fitting scope: the vectorizer is fitted on the candidate articles only; the
  brief is then transformed with that vocabulary.
- Score: cosine similarity between the brief and each article. Ranking by
  score descending, ties broken by article id ascending.
- Note: the brief must be in the language of the articles (English) for
  keyword overlap to work.

Usage (from the repository root)
    uv run --no-project --with pandas --with pyarrow --with scikit-learn python src/05_baseline_tfidf.py \
        --articles data/derived/sample_400_gaussian_dates.parquet --links-csv annotazioni_manuali_50.csv \
        --brief "European carmakers' earnings and strategy" --top-k 6

Output (default data/derived/rankings/<brief-id>/baseline_tfidf/)
    brief.txt, ranking_full.csv (rank, article_id, similarity, headline), top_k.csv, config.json
The default brief id is the same as the AI ranker's (brief_<sha256[:10]>), so both
rankings of one brief sit side by side.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import pyarrow.parquet as pq
import sklearn
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

VECTORIZER = dict(lowercase=True, strip_accents="unicode", stop_words="english", ngram_range=(1, 1),
                  sublinear_tf=True, smooth_idf=True, norm="l2")


def prepare_text(article: str, chars: int) -> str:
    i = article.find("To contact the")
    if i >= 0:
        article = article[:i]
    return " ".join(article.split())[:chars]


def rank(df: pd.DataFrame, brief: str) -> tuple[pd.DataFrame, int]:
    """df has article_id and document; returns the full ranking and the vocabulary size."""
    vec = TfidfVectorizer(**VECTORIZER)
    X = vec.fit_transform(df["document"])
    sims = cosine_similarity(vec.transform([brief]), X).ravel()
    out = df[["article_id", "headline"]].copy()
    out["similarity"] = sims.round(10)  # rounding makes ties exact and reproducible
    out = out.sort_values(["similarity", "article_id"], ascending=[False, True], kind="stable").reset_index(drop=True)
    out.insert(0, "rank", range(1, len(out) + 1))
    return out[["rank", "article_id", "similarity", "headline"]], len(vec.vocabulary_)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--articles", type=Path, required=True)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--brief")
    g.add_argument("--brief-file", type=Path)
    ap.add_argument("--brief-id")
    ap.add_argument("--top-k", type=int, default=6)
    ap.add_argument("--links-csv", type=Path, help="Rank only the articles whose id is in the 'link' column")
    ap.add_argument("--id-col", default="Link")
    ap.add_argument("--headline-col", default="Headline")
    ap.add_argument("--text-col", default="Article")
    ap.add_argument("--text-chars", type=int, default=500)
    ap.add_argument("--out-dir", type=Path)
    args = ap.parse_args(argv)

    brief = (args.brief if args.brief is not None else args.brief_file.read_text(encoding="utf-8")).strip()
    if not brief:
        print("The brief is empty.", file=sys.stderr)
        return 2
    brief_id = args.brief_id or "brief_" + hashlib.sha256(brief.encode()).hexdigest()[:10]
    out_dir = args.out_dir or Path("data/derived/rankings") / brief_id / "baseline_tfidf"
    if out_dir.resolve().is_relative_to(Path("data/raw").resolve()):
        print("Refusing to write into data/raw/.", file=sys.stderr)
        return 2

    df = pq.read_table(args.articles, columns=[args.id_col, args.headline_col, args.text_col]).to_pandas()
    df.columns = ["article_id", "headline", "text"]
    print(f"Loaded {len(df)} articles from {args.articles}")
    if args.links_csv:
        wanted = set(pd.read_csv(args.links_csv, usecols=["link"], encoding="utf-8-sig")["link"])
        df = df[df["article_id"].isin(wanted)]
        print(f"Kept {len(df)} articles listed in {args.links_csv}")
    if df["article_id"].duplicated().any():
        print("Duplicated article ids: run 02_cleaner.py first.", file=sys.stderr)
        return 1
    if df.empty:
        print("No candidate articles.", file=sys.stderr)
        return 1
    df["headline"] = df["headline"].fillna("")
    df["document"] = df["headline"] + " " + df["text"].fillna("").map(lambda a: prepare_text(a, args.text_chars))

    full, vocab = rank(df, brief)
    k = min(args.top_k, len(full))
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "brief.txt").write_text(brief + "\n", encoding="utf-8")
    full.to_csv(out_dir / "ranking_full.csv", index=False)
    full.head(k).to_csv(out_dir / "top_k.csv", index=False)
    config = {"created": datetime.now(timezone.utc).isoformat(timespec="seconds"), "brief_id": brief_id,
              "brief": brief, "articles_file": str(args.articles), "links_csv": str(args.links_csv or ""),
              "candidates": len(full), "top_k": args.top_k, "returned": k, "text_chars": args.text_chars,
              "document": "headline + ' ' + first text_chars of text (boilerplate removed, whitespace collapsed)",
              "vectorizer": {**VECTORIZER, "ngram_range": list(VECTORIZER["ngram_range"])},
              "fit_scope": "candidate articles only; brief transformed with that vocabulary",
              "vocabulary_size": vocab, "similarity": "cosine", "tie_break": "article_id ascending",
              "scikit_learn": sklearn.__version__,
              "articles_with_zero_similarity": int((full["similarity"] == 0).sum())}
    (out_dir / "config.json").write_text(json.dumps(config, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Ranked {len(full)} articles; {config['articles_with_zero_similarity']} share no term with the brief. "
          f"Top {k} -> {out_dir / 'top_k.csv'}")
    print(full.head(k)[["rank", "similarity", "headline"]].to_string(index=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
