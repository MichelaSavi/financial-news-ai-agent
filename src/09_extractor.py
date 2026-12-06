"""Extractor: extract source-grounded financial facts from the ranker's Top 6 (plan.md section 7.3).

What it does
- Reads the Top 6 of an AI ranker run (top_k.csv) in its original order, with its
  relevance scores, rationales and article ids. The ranking is never changed.
- Excludes articles with score 0 (and failed ratings, score empty) from
  extraction. Excluded articles are not replaced by articles from outside the
  Top 6. If fewer than six articles score above 0, only those are processed; if
  none does, the extraction is empty and says so. Counts of received, excluded
  (with reasons) and processed articles are recorded.
- For each processed article the COMPLETE text ("To contact..." boilerplate removed,
  whitespace collapsed) is sent in one model call when it fits the context. The
  context (num_ctx) is chosen once per run: LLM_NUM_CTX (default 8192, the value
  the other steps use, so the model is not reloaded) if the longest selected
  article fits, otherwise the smallest of 16384 / 32768 / ... up to --num-ctx-max
  (default 32768) that fits (one reload, no extra calls). Only an article longer
  than that maximum is split into parts at sentence boundaries (one call per
  part; items merged without duplicate quotes, summaries joined). Size is
  estimated as 4 characters per token (measured 4.2-4.4) plus 2048 tokens for
  the answer. --max-chars can still cap the text; capped or unanalysed characters
  are recorded. The call extracts, in English:
    central event, entities, dates, places, numbers, financial implications,
    each item marked fact / forecast / opinion / uncertain, each with an exact quote;
    a short factual summary with the quotes that support it;
    the kinds of information the article does not give (not_available).
  Only what the text explicitly supports; no outside knowledge.
- Validation in Python (flags, never silent corrections): every quote is checked
  against the COMPLETE original article - headline and full text as stored in the
  dataset (same matching rule as 03_classifier.py:
  case, quote marks and spacing ignored; fragments joined by "..." must all
  occur in order); unknown item types or kinds are removed and recorded; a type
  the model claims is not available while verified items of that type were
  extracted is flagged and left out of `not_available` (the model's list is kept
  as `not_available_claimed`); an empty
  summary or missing central event is flagged. Items with unverified quotes
  are kept with quote_verified = false; the Writer must not use them as facts.
- Writes extraction.json for the Writer and a readable top6_report.md that is
  always produced (no model call): every Top-6 row with rank, score, headline,
  date, ranker rationale and source; summary and key facts for articles above 0;
  "not relevant, not extracted" for score 0.
- Records per article the text coverage (characters in the article, sent, not
  analysed; parts) and warns if the server reports far fewer prompt tokens than
  were sent (a sign of truncation).
- Logs every model call (prompt, raw response, model, parameters, errors).

Model settings: same environment variables as 03_classifier.py (LLM_BASE_URL,
LLM_MODEL, LLM_API, LLM_API_KEY, LLM_NUM_CTX, LLM_THINK).

Usage (from the repository root)
    uv run --no-project --with pandas --with pyarrow python src/09_extractor.py \
        --ranking-dir data/derived/rankings/brief_328f7e8197/ai_ranker_rubric_v3 \
        --articles data/derived/sample_400_gaussian_dates.parquet

Output (default <ranking-dir>/extraction/)
    extraction.json, top6_report.md, calls.jsonl, system_prompt_<sha12>.txt, run.json
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import math
import os
import re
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

ITEM_TYPES = ["entity", "date", "place", "number", "financial_implication"]
KINDS = ["fact", "forecast", "opinion", "uncertain"]
NOT_AVAILABLE = ["entities", "dates", "places", "numbers", "financial_implications"]
TYPE_OF = dict(zip(NOT_AVAILABLE, ITEM_TYPES))

SYSTEM = """You extract financial facts from one news article for an analyst. Use ONLY the article text given.
Never use outside knowledge, never guess, never fill gaps. Write in English.

Return JSON with:
- central_event: the article's main event in one sentence, with kind and quote.
- items: the key information, each with
    type: entity (company, person, institution involved) | date | place | number (figures, amounts,
          percentages, with their unit and what they measure) | financial_implication (an effect on
          earnings, prices, markets, financing or the economy that the text itself states);
    kind: fact (reported as having happened or being true) | forecast (expected, planned, estimated,
          projected, "may", "will") | opinion (a view, judgment or recommendation attributed to someone) |
          uncertain (unconfirmed, "said to", "people familiar", rumours, disputed figures);
    text: the information in your words, faithful to the article;
    quote: a short phrase copied WORD FOR WORD from the article that shows it (at most about 25 words).
  Prefer the most important items (usually 3 to 10). Do not invent items the text does not support.
- summary: two or three factual sentences preserving the article's meaning; no evaluation, no outside facts.
- summary_quotes: the exact phrases from the article that support the summary.
- not_available: the kinds of information the article does NOT give, from: entities, dates, places,
  numbers, financial_implications. List each one that is missing.
"""


def schema() -> dict:
    quoted = {"type": "object", "properties": {"text": {"type": "string"}, "kind": {"type": "string", "enum": KINDS},
                                               "quote": {"type": "string"}}, "required": ["text", "kind", "quote"]}
    item = {"type": "object", "properties": {"type": {"type": "string", "enum": ITEM_TYPES},
                                             **quoted["properties"]}, "required": ["type", "text", "kind", "quote"]}
    return {"type": "object", "properties": {
        "central_event": quoted,
        "items": {"type": "array", "items": item},
        "summary": {"type": "string"},
        "summary_quotes": {"type": "array", "items": {"type": "string"}},
        "not_available": {"type": "array", "items": {"type": "string", "enum": NOT_AVAILABLE}}},
        "required": ["central_event", "items", "summary", "summary_quotes", "not_available"]}


CHARS_PER_TOKEN = 4.0      # conservative; measured 4.2-4.4 on these articles
OUTPUT_RESERVE = 2048      # tokens kept for the answer (measured answers: 640-950)
CTX_STEPS = (8192, 16384, 32768, 65536, 131072, 262144)


def needed_ctx(prompt_chars: int) -> int:
    return math.ceil(prompt_chars / CHARS_PER_TOKEN) + OUTPUT_RESERVE


def split_text(text: str, max_chars: int) -> list[str]:
    """Split at sentence boundaries into parts of at most max_chars, repeating the last sentence as overlap."""
    if max_chars < 1000:
        raise ValueError(f"context too small: only {max_chars} characters of text per part")
    sents = [x for x in re.split(r"(?<=[.!?])\s+", text) if x]
    parts, cur = [], []
    for snt in sents:
        while len(snt) > max_chars:  # a single overlong "sentence" (e.g. a table): hard split
            if cur:
                parts.append(" ".join(cur))
                cur = []
            parts.append(snt[:max_chars])
            snt = snt[max_chars:]
        if cur and len(" ".join(cur + [snt])) > max_chars:
            parts.append(" ".join(cur))
            cur = [cur[-1]] if len(cur[-1]) + len(snt) < max_chars else []
        cur.append(snt)
    if cur:
        parts.append(" ".join(cur))
    return parts


def merge_parts(raws: list[dict]) -> dict:
    """Merge per-part answers: first central event, items without duplicate quotes, joined summaries,
    and as 'not available' only what every part says is missing."""
    items, seen = [], set()
    for r in raws:
        for it in r.get("items") or []:
            key = clf._norm(it.get("quote", "")) if isinstance(it, dict) else None
            if key not in seen:
                seen.add(key)
                items.append(it)
    na = set(raws[0].get("not_available") or [])
    for r in raws[1:]:
        na &= set(r.get("not_available") or [])
    return {"central_event": next((r["central_event"] for r in raws if r.get("central_event")), {}),
            "items": items, "summary": " ".join((r.get("summary") or "").strip() for r in raws).strip(),
            "summary_quotes": [q for r in raws for q in r.get("summary_quotes") or []],
            "not_available": sorted(na)}


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def validate(raw: dict, source: str) -> dict:
    """Check types, kinds and quotes; flag problems without correcting content."""
    problems = []

    def check(entry: dict, where: str) -> dict:
        kind = entry.get("kind")
        if kind not in KINDS:
            problems.append(f"{where}: invalid kind {kind!r}")
            kind = None
        ok, joined = clf.evidence_found(entry.get("quote", ""), source)
        if not ok:
            problems.append(f"{where}: quote not found in the article text")
        return {"text": (entry.get("text") or "").strip(), "kind": kind, "quote": entry.get("quote", ""),
                "quote_verified": ok, "quote_joined_fragments": joined}

    ce = raw.get("central_event") or {}
    central = check(ce, "central_event") if isinstance(ce, dict) and ce.get("text") else None
    if central is None:
        problems.append("no central event")
    items = []
    for i, it in enumerate(raw.get("items") or [], 1):
        if not isinstance(it, dict) or it.get("type") not in ITEM_TYPES:
            problems.append(f"item {i}: invalid type {it.get('type') if isinstance(it, dict) else it!r}, removed")
            continue
        items.append({"type": it["type"], **check(it, f"item {i} ({it['type']})")})
    summary = (raw.get("summary") or "").strip()
    if not summary:
        problems.append("empty summary")
    sq = [{"quote": q, "quote_verified": clf.evidence_found(q, source)[0]} for q in raw.get("summary_quotes") or []]
    if summary and not any(q["quote_verified"] for q in sq):
        problems.append("summary has no verified supporting quote")
    # The model's own "not available" list is kept as claimed; a type it claims is missing but for which a
    # verified item was extracted is flagged and left out of `not_available` (the list the report and Writer use).
    claimed = [x for x in raw.get("not_available") or [] if x in NOT_AVAILABLE]
    na = []
    for x in claimed:
        if any(it["type"] == TYPE_OF[x] and it["quote_verified"] for it in items):
            problems.append(f"'{x}' claimed not available but verified {TYPE_OF[x]} items were extracted")
        else:
            na.append(x)
    return {"central_event": central, "items": items, "summary": summary, "summary_quotes": sq,
            "not_available_claimed": claimed, "not_available": na, "problems": problems,
            "unverified_quotes": sum(not e["quote_verified"] for e in ([central] if central else []) + items)}


def write_report(out: Path, res: dict) -> None:
    L = ["# Top-6 report", "", f"**Brief:** {res['brief']}", "",
         f"Ranking run: `{res['ranking_dir']}`. Articles received {res['counts']['received']}, "
         f"excluded {res['counts']['excluded']}, processed {res['counts']['processed']}"
         + (f", extraction failed {res['counts']['failed']}" if res['counts']['failed'] else "") + ".", ""]
    if res["status"] == "no_relevant_articles":
        L += ["**No article in the Top 6 has a relevance score above 0: nothing was extracted.**", ""]
    by_id = {a["article_id"]: a for a in res["articles"]}
    for row in res["top6"]:
        L += [f"## {row['rank']}. {row['headline']}", "",
              f"- Relevance score: **{row['score'] if row['score'] is not None else 'rating failed'}**"
              f" · Date: {row['date']} · Source: {row['article_id']}",
              f"- Ranker rationale: {row['rationale']}", ""]
        a = by_id.get(row["article_id"])
        if a is None:
            L += [f"*{row['excluded_reason']}*", ""]
            continue
        if a.get("error"):
            L += [f"*Extraction failed: {a['error']}*", ""]
            continue
        x = a["extraction"]
        cov = a.get("coverage", {})
        L += [f"*Text analysed: {cov.get('chars_sent')} of {cov.get('chars_total')} characters"
              + (f" in {cov['parts']} parts" if cov.get("parts", 1) > 1 else "")
              + (f"; {cov['chars_not_analysed']} characters NOT analysed" if cov.get("chars_not_analysed") else "") + ".*", "",
              f"**Summary.** {x['summary']}", ""]
        if x["central_event"]:
            ce = x["central_event"]
            L += [f"**Central event** ({ce['kind']}): {ce['text']} — \"{ce['quote']}\""
                  + ("" if ce["quote_verified"] else " ⚠ quote not verified"), ""]
        if x["items"]:
            L += ["| Type | Kind | Information | Quote |", "|---|---|---|---|"]
            for it in x["items"]:
                q = it["quote"].replace("|", "/") + ("" if it["quote_verified"] else " ⚠ not verified")
                L += [f"| {it['type']} | {it['kind']} | {it['text'].replace('|', '/')} | \"{q}\" |"]
            L += [""]
        if x["not_available"]:
            L += [f"Not available in the article: {', '.join(x['not_available'])}.", ""]
        if x["problems"]:
            L += [f"Checks: {'; '.join(x['problems'])}.", ""]
    L += ["---", "Facts are taken only from the article texts "
          + ("(complete texts)" if not res.get("max_chars") else f"(at most {res['max_chars']} characters each)")
          + ". Quotes are checked against the complete original article; unverified quotes are marked ⚠ and are not facts."]
    (out / "top6_report.md").write_text("\n".join(L) + "\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ranking-dir", type=Path, required=True, help="AI ranker output folder (top_k.csv, brief.txt)")
    ap.add_argument("--articles", type=Path, required=True)
    ap.add_argument("--id-col", default="Link")
    ap.add_argument("--headline-col", default="Headline")
    ap.add_argument("--text-col", default="Article")
    ap.add_argument("--date-col", default="Date")
    ap.add_argument("--max-chars", type=int, help="Optional cap on the text characters sent (default: complete text)")
    ap.add_argument("--num-ctx-max", type=int, default=32768, help="Largest context to request (default 32768)")
    ap.add_argument("--out-dir", type=Path)
    args = ap.parse_args(argv)
    rd = args.ranking_dir
    out = args.out_dir or rd / "extraction"
    out.mkdir(parents=True, exist_ok=True)

    top = pd.read_csv(rd / "top_k.csv")
    brief = (rd / "brief.txt").read_text(encoding="utf-8").strip()
    cols = [args.id_col, args.headline_col, args.text_col] + ([args.date_col] if args.date_col else [])
    art = pq.read_table(args.articles, columns=cols).to_pandas()
    art.columns = ["article_id", "headline", "text"] + (["date"] if args.date_col else [])
    art = art.drop_duplicates("article_id").set_index("article_id")
    missing = [a for a in top["article_id"] if a not in art.index]
    if missing:
        print(f"{len(missing)} Top-6 articles are not in {args.articles}", file=sys.stderr)
        return 1

    top6, todo = [], []
    for _, r in top.iterrows():
        score = None if pd.isna(r["score"]) else int(r["score"])
        reason = None if score and score > 0 else \
            ("rating failed: not extracted" if score is None else "not relevant (score 0): not extracted")
        row = {"rank": int(r["rank"]), "article_id": r["article_id"], "score": score, "headline": r["headline"],
               "date": str(art.at[r["article_id"], "date"])[:10] if args.date_col else "",
               "rationale": r.get("rationale", ""), "ranker_evidence": r.get("evidence", ""), "excluded_reason": reason}
        top6.append(row)
        if reason is None:
            todo.append(row)
    counts = {"received": len(top6), "excluded": len(top6) - len(todo), "processed": len(todo), "failed": 0}
    excluded = [{"rank": r["rank"], "article_id": r["article_id"], "score": r["score"], "reason": r["excluded_reason"]}
                for r in top6 if r["excluded_reason"]]
    print(f"Received {counts['received']} Top-6 articles; excluded {counts['excluded']} "
          f"(score 0 or failed rating, not replaced); {counts['processed']} to extract")

    res = {"brief": brief, "ranking_dir": str(rd), "max_chars": args.max_chars, "created": now(),
           "status": "no_relevant_articles" if not todo else "ok", "counts": counts,
           "excluded": excluded, "top6": top6, "articles": []}
    if todo:
        base, model = os.environ.get("LLM_BASE_URL"), os.environ.get("LLM_MODEL")
        if not base or not model:
            print("Set LLM_BASE_URL and LLM_MODEL (see 03_classifier.py).", file=sys.stderr)
            return 2
        api = os.environ.get("LLM_API", "openai")
        base_ctx = int(os.environ.get("LLM_NUM_CTX", "8192"))
        texts = {}
        for row in todo:
            a = row["article_id"]
            full = rk.prepare_text(art.at[a, "text"] or "", 10 ** 9)
            texts[a] = (full, full[:args.max_chars] if args.max_chars else full)
        user_of = lambda a, header, t: f"Headline: {art.at[a, 'headline']}\n{header}: {t}"  # noqa: E731
        need = max(needed_ctx(len(SYSTEM) + len(user_of(a, "Text (complete, 00000 characters)", sent)))
                   for a, (_, sent) in texts.items())
        steps = [base_ctx] + [c for c in CTX_STEPS if base_ctx < c < args.num_ctx_max]
        if args.num_ctx_max > base_ctx:
            steps.append(args.num_ctx_max)
        run_ctx = next((c for c in steps if c >= need), steps[-1])
        print(f"Context for this run: num_ctx {run_ctx} (longest selected article needs about {need} tokens; "
              f"base {base_ctx}, maximum {args.num_ctx_max})")
        client = clf.Client(base, model, api, os.environ.get("LLM_API_KEY"), run_ctx,
                            schema(), os.environ.get("LLM_THINK", "false").lower() == "true")
        part_chars = int((run_ctx - OUTPUT_RESERVE) * CHARS_PER_TOKEN) - len(SYSTEM) - 400
        sha = hashlib.sha256((SYSTEM + json.dumps(schema(), sort_keys=True)).encode()).hexdigest()
        (out / f"system_prompt_{sha[:12]}.txt").write_text(SYSTEM, encoding="utf-8")
        res.update({"model": model, "api": api, "params": client.params(), "prompt_sha256": sha,
                    "num_ctx_choice": {"base": base_ctx, "max": args.num_ctx_max, "needed_tokens_longest": need,
                                       "used": run_ctx, "chars_per_token_estimate": CHARS_PER_TOKEN,
                                       "output_reserve_tokens": OUTPUT_RESERVE}})
        for row in todo:
            a = row["article_id"]
            full, sent = texts[a]
            if needed_ctx(len(SYSTEM) + len(user_of(a, "Text (complete, 00000 characters)", sent))) <= run_ctx:
                chunks = [sent]
            else:
                try:
                    chunks = split_text(sent, part_chars)
                except ValueError as e:  # record and move on instead of failing the whole run
                    res["articles"].append({**{k: row[k] for k in ("rank", "article_id", "score", "headline", "date",
                                                                    "rationale")}, "error": str(e),
                                            "coverage": {"chars_total": len(full), "chars_sent": 0, "parts": 0,
                                                         "chars_not_analysed": len(full), "warnings": []}})
                    counts["failed"] += 1
                    print(f"  rank {row['rank']}: FAILED ({e}); raise --num-ctx-max", flush=True)
                    continue
            t = time.time()
            raws, infos, users, warnings = [], [], [], []
            for i, chunk in enumerate(chunks, 1):
                if len(chunks) > 1:
                    header = f"Text (part {i} of {len(chunks)} of the article)"
                elif len(sent) < len(full):
                    header = f"Text (first {len(sent)} of {len(full)} characters)"
                else:
                    header = f"Text (complete, {len(full)} characters)"
                user = user_of(a, header, chunk)
                raw, info = rk.call_json(client, SYSTEM, user, out / "calls.jsonl",
                                         {"step": "extraction", "article_id": a, "part": i, "parts": len(chunks)})
                users.append(user)
                infos.append(info)
                pt = (info.get("usage") or {}).get("prompt_tokens")
                if pt and pt < 0.6 * (len(SYSTEM) + len(user)) / CHARS_PER_TOKEN:
                    warnings.append(f"part {i}: server read {pt} prompt tokens, far fewer than sent - possible truncation")
                if raw is not None:
                    raws.append(raw)
            entry = {k: row[k] for k in ("rank", "article_id", "score", "headline", "date", "rationale")}
            covered = len(sent) if len(raws) == len(chunks) else sum(len(c) for c, i in zip(chunks, infos) if i.get("raw_output"))
            entry.update({"source_url": a, "user_prompt": users[0] if len(users) == 1 else users,
                          "raw_output": [i.get("raw_output") for i in infos] if len(infos) > 1 else infos[0].get("raw_output"),
                          "usage": [i.get("usage") for i in infos] if len(infos) > 1 else infos[0].get("usage"),
                          "attempts": sum(i.get("attempts") or 0 for i in infos), "latency_s": round(time.time() - t, 1),
                          "coverage": {"chars_total": len(full), "chars_sent": len(sent), "parts": len(chunks),
                                       "capped_by_max_chars": len(sent) < len(full),
                                       "chars_not_analysed": len(full) - covered, "warnings": warnings}})
            if not raws:
                entry["error"] = infos[-1]["error"]
                counts["failed"] += 1
            else:
                entry["error"] = None if len(raws) == len(chunks) else f"{len(chunks) - len(raws)} of {len(chunks)} parts failed"
                merged = raws[0] if len(raws) == 1 else merge_parts(raws)
                original = f"{art.at[a, 'headline']}\n{art.at[a, 'text'] or ''}"  # complete original article
                entry["extraction"] = validate(merged, original)
            res["articles"].append(entry)
            x = entry.get("extraction") or {}
            cov = entry["coverage"]
            print(f"  rank {row['rank']}: {cov['chars_sent']}/{cov['chars_total']} chars in {cov['parts']} part(s); "
                  f"{len(x.get('items', []))} items, {x.get('unverified_quotes', '-')} unverified quotes, "
                  f"{len(x.get('problems', []))} problems{' (FAILED: ' + entry['error'] + ')' if entry['error'] else ''}"
                  + ("; " + "; ".join(warnings) if warnings else ""), flush=True)
    (out / "extraction.json").write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
    write_report(out, res)
    (out / "run.json").write_text(json.dumps({"finished": now(), "status": res["status"], "counts": counts,
                                              "max_chars": args.max_chars, "num_ctx": res.get("num_ctx_choice"),
                                              "model": res.get("model"),
                                              "params": res.get("params"), "prompt_sha256": res.get("prompt_sha256")},
                                             indent=2), encoding="utf-8")
    if res["status"] == "no_relevant_articles":
        print("No Top-6 article has a relevance score above 0: extraction is empty (stated in the report).")
    print(f"Wrote {out / 'extraction.json'} and {out / 'top6_report.md'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
