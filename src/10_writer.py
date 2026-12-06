"""Writer: an English, source-grounded newsletter from the Extractor's output (plan.md section 7.3).

Input: extraction.json written by 09_extractor.py. Only the articles the
Extractor actually processed (score above 0, extraction without error) are
used: from 0 to 6, in the ranker's order. No article is added, recovered or
reordered.

How traceability is enforced
- The model receives only the extracted items whose quote was verified against
  the article (the central event first), numbered per article: A1-F1, A1-F2, ...
  Unverified items never reach the model.
- One model call writes the newsletter as JSON, sentence by sentence; every
  sentence lists the fact ids that support it.
- Python then checks, and flags without silently fixing:
    the sections cover exactly the processed articles, in ranker order
      (a missing article gets a section built only from its verified facts, marked);
    every fact id exists; every article-section sentence cites facts of its own
      article; a sentence without facts is marked unsupported;
    every number in a sentence (digits, percentages, years) appears in the cited facts;
    a sentence that cites a forecast, opinion or uncertain fact uses hedging or
      attribution wording (review flag);
    investment-advice or sensational wording (review flag);
    introduction/conclusion sentences linking several articles (review flag).
  Problem sentences stay visible in the Markdown, marked with a warning sign.
- An appendix lists every cited fact with its kind, its exact quote and the source.

Special cases
- 0 processed articles: no model call; newsletter.md states that there is no
  relevant news for the brief.
- Model call or output failure: fallback_report.md lists the available articles
  with scores, ranker rationales, extracted summaries and sources (no model call).

Model settings: same environment variables as the other steps (LLM_BASE_URL,
LLM_MODEL, LLM_API, LLM_API_KEY, LLM_NUM_CTX, LLM_THINK); the context grows
like in 09_extractor.py if the prompt needs it.

Usage (from the repository root)
    uv run --no-project --with pandas --with pyarrow python src/10_writer.py \
        --extraction-dir data/derived/rankings/brief_328f7e8197/ai_ranker_rubric_v3/extraction

Output (default results/newsletters/<brief-id>/, brief-id = brief_<sha256 of the brief, 10 chars>,
the same id as the ranker's; the newsletter is a user-facing result, so it goes to results/)
    newsletter.md, newsletter.json (sentences, fact ids, checks, sources),
    fallback_report.md (only on failure), calls.jsonl, system_prompt_<sha12>.txt, run.json
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

SRC = Path(__file__).parent


def _load(name: str, file: str):
    spec = importlib.util.spec_from_file_location(name, SRC / file)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


clf = _load("classifier", "03_classifier.py")
rk = _load("ranker", "04_ranker.py")
ex = _load("extractor", "09_extractor.py")

SYSTEM = """You write a short, professional financial newsletter in English for an analyst, from numbered facts.

Strict rules:
- Use ONLY the numbered facts given. Do not add figures, dates, names, causes, implications or links between
  articles that the facts do not state. No outside knowledge.
- Every sentence must list in "facts" the ids of the facts that support it (e.g. ["A1-F2", "A1-F4"]).
  Put the ids ONLY in "facts", never inside the sentence text.
  In an article section, cite only that article's facts.
- Keep the kind of each fact: report forecasts as expectations ("expects", "plans", "forecasts", "may"),
  opinions with attribution ("X said", "according to"), uncertain items as unconfirmed ("reportedly",
  "people familiar with the matter said"). State facts plainly.
- No investment advice or recommendations (never "buy", "sell", "investors should"), no sensational tone,
  no repetition. Be concise: 2-4 sentences per article.
- Keep the articles in the order given (A1 first). Write one section per article, no more, no fewer.
- introduction: 1-2 sentences saying what the edition covers for the brief; cite facts if you state any.
- conclusion: optional, at most 2 sentences, only if the facts support it; otherwise return an empty list.
- headline of each section: an informative title based on the facts (not a copy of the original headline).
"""


def schema(ids_by_article: dict[str, list[str]]) -> dict:
    all_ids = [i for ids in ids_by_article.values() for i in ids] or ["none"]
    sent = {"type": "object", "properties": {"sentence": {"type": "string"},
                                             "facts": {"type": "array", "items": {"type": "string", "enum": all_ids}}},
            "required": ["sentence", "facts"]}
    return {"type": "object", "properties": {
        "title": {"type": "string"},
        "introduction": {"type": "array", "items": sent},
        "sections": {"type": "array", "items": {"type": "object", "properties": {
            "article": {"type": "string", "enum": list(ids_by_article) or ["none"]},
            "headline": {"type": "string"},
            "sentences": {"type": "array", "items": sent}}, "required": ["article", "headline", "sentences"]}},
        "conclusion": {"type": "array", "items": sent}},
        "required": ["title", "introduction", "sections", "conclusion"]}


HEDGE = re.compile(r"\b(expect\w*|forecast\w*|plan\w*|may|might|could|would|will|estimat\w*|project\w*|aim\w*|"
                   r"target\w*|said|says|say|according|reported\w*|believ\w*|view\w*|argu\w*|suggest\w*|"
                   r"likely|unconfirmed|people familiar|consider\w*|seek\w*|intend\w*|propos\w*)\b", re.I)
ADVICE = re.compile(r"\b(buy|sell|investors should|we recommend|recommend\w*|must-own|undervalued|overvalued)\b", re.I)
SENSATIONAL = re.compile(r"\b(shocking|stunning|massive|explosive|skyrocket\w*|catastroph\w*|panic|bombshell|"
                         r"incredible|huge)\b", re.I)
NUMBER = re.compile(r"\d[\d,]*(?:\.\d+)?")
INLINE_IDS = re.compile(r"\s*\[\s*(A\d+-F\d+(?:\s*,\s*A\d+-F\d+)*)\s*\]")


def clean_sentence(s: dict) -> dict:
    """Move fact ids written inside the sentence text (e.g. '... [A1-F2, A1-F3]') into its fact list."""
    text = s.get("sentence", "")
    inline = [i.strip() for m in INLINE_IDS.findall(text) for i in m.split(",")]
    facts = list(dict.fromkeys((s.get("facts") or []) + inline))
    return {"sentence": INLINE_IDS.sub("", text).strip(), "facts": facts, "had_inline_ids": bool(inline)}


def numbers_in(text: str) -> set[str]:
    return {n.replace(",", "").rstrip(".") for n in NUMBER.findall(text)}


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def build_facts(articles: list[dict]) -> tuple[dict, dict]:
    """Number the verified facts per article: A{k}-F{j}. Returns (facts by id, article meta by A-id)."""
    facts, meta = {}, {}
    for k, a in enumerate(articles, 1):
        aid = f"A{k}"
        x = a["extraction"]
        items = ([{"type": "central_event", **x["central_event"]}] if x.get("central_event") else []) + x["items"]
        j = 0
        for it in items:
            if not it.get("quote_verified"):
                continue
            j += 1
            facts[f"{aid}-F{j}"] = {"article": aid, "type": it["type"], "kind": it["kind"], "text": it["text"],
                                    "quote": it["quote"]}
        meta[aid] = {"article_id": a["article_id"], "rank": a["rank"], "score": a["score"],
                     "headline": a["headline"], "date": a["date"], "rationale": a.get("rationale", "")}
    return facts, meta


def check_sentence(s: dict, facts: dict, own: str | None) -> list[str]:
    """Flags for one sentence. own = article id for section sentences, None for introduction/conclusion."""
    flags = []
    ids = s.get("facts") or []
    bad = [i for i in ids if i not in facts]
    good = [i for i in ids if i in facts]
    if bad:
        flags.append(f"unknown fact ids {bad}")
    if own and any(facts[i]["article"] != own for i in good):
        flags.append("cites facts of another article")
    text = s.get("sentence", "")
    if not good:
        if NUMBER.search(text) or own:
            flags.append("no supporting fact")
    else:
        support = " ".join(facts[i]["text"] + " " + facts[i]["quote"] for i in good)
        missing = numbers_in(text) - numbers_in(support)
        if missing:
            flags.append(f"numbers not in the cited facts: {sorted(missing)}")
        if any(facts[i]["kind"] in ("forecast", "opinion", "uncertain") for i in good) and \
                all(facts[i]["kind"] != "fact" for i in good) and not HEDGE.search(text):
            flags.append("review: cites a forecast/opinion/uncertain fact without hedging or attribution")
        if own is None and len({facts[i]["article"] for i in good}) > 1:
            flags.append("review: links several articles")
    if ADVICE.search(text):
        flags.append("review: investment-advice wording")
    if SENSATIONAL.search(text):
        flags.append("review: sensational wording")
    return flags


def validate(raw: dict, facts: dict, meta: dict) -> dict:
    problems = []
    order = list(meta)
    sections = []
    seen = []
    for sec in raw.get("sections") or []:
        aid = sec.get("article")
        if aid not in meta:
            problems.append(f"section for unknown article {aid!r} removed")
            continue
        if aid in seen:
            problems.append(f"duplicate section for {aid} removed")
            continue
        seen.append(aid)
        sents = [{**(c := clean_sentence(s)), "flags": check_sentence(c, facts, aid)} for s in sec.get("sentences") or []]
        sections.append({"article": aid, "headline": sec.get("headline", "").strip(), "sentences": sents,
                         "auto_filled": False})
    if seen != [a for a in order if a in seen]:
        problems.append("sections were not in ranker order: reordered")
    for aid in order:
        if aid not in seen:
            problems.append(f"no section for {aid}: built from its verified facts only")
            sections.append({"article": aid, "headline": meta[aid]["headline"], "auto_filled": True,
                             "sentences": [{"sentence": f["text"].rstrip(".") + ".", "facts": [fid], "flags": []}
                                           for fid, f in facts.items() if f["article"] == aid][:4]})
    sections.sort(key=lambda s: order.index(s["article"]))
    intro = [{**(c := clean_sentence(s)), "flags": check_sentence(c, facts, None)} for s in raw.get("introduction") or []]
    concl = [{**(c := clean_sentence(s)), "flags": check_sentence(c, facts, None)} for s in raw.get("conclusion") or []]
    for part in (intro, concl, *[s["sentences"] for s in sections]):
        for s in part:
            if not s["sentence"].strip():
                s["flags"].append("empty sentence")
    inline = sum(s.get("had_inline_ids", False) for part in (intro, concl, *[x["sentences"] for x in sections]) for s in part)
    if inline:
        problems.append(f"{inline} sentences had fact ids inside the text: moved to their fact lists")
    flagged = sum(bool(s["flags"]) for part in (intro, concl, *[x["sentences"] for x in sections]) for s in part)
    return {"title": (raw.get("title") or "").strip() or "News brief", "introduction": intro, "sections": sections,
            "conclusion": concl, "problems": problems, "flagged_sentences": flagged}


def render(news: dict, facts: dict, meta: dict, brief: str) -> str:
    cited = []

    def line(s: dict) -> str:
        for f in s["facts"]:
            if f in facts and f not in cited:
                cited.append(f)
        refs = " ".join(f"[{f}]" for f in s["facts"] if f in facts)
        warn = f" ⚠ *({'; '.join(s['flags'])})*" if s["flags"] else ""
        return f"{s['sentence'].strip()} {refs}".rstrip() + warn

    L = [f"# {news['title']}", "", f"*Brief: {brief}*", ""]
    if news["introduction"]:
        L += [" ".join(line(s) for s in news["introduction"]), ""]
    for sec in news["sections"]:
        m = meta[sec["article"]]
        L += [f"## {sec['headline']}", ""]
        if sec["auto_filled"]:
            L += ["*⚠ The model wrote no section for this article; these lines are its verified facts.*", ""]
        L += [" ".join(line(s) for s in sec["sentences"]), "",
              f"*Source [{sec['article']}]: \"{m['headline']}\", {m['date']}, relevance score {m['score']}/3 — "
              f"{m['article_id']}*", ""]
    if news["conclusion"]:
        L += ["## In brief", "", " ".join(line(s) for s in news["conclusion"]), ""]
    L += ["---", "## Evidence", "",
          "Each reference points to a fact extracted from the article, with its exact quote "
          "(checked against the original text). Kind: fact, forecast, opinion or uncertain.", ""]
    for f in cited:
        x = facts[f]
        L += [f"- **[{f}]** ({x['kind']}) {x['text']} — \"{x['quote']}\" — {meta[x['article']]['article_id']}"]
    L += ["", "*Generated from extracted, source-verified facts only. Not investment advice.*"]
    return "\n".join(L) + "\n"


def fallback_report(articles: list[dict], brief: str, reason: str) -> str:
    L = ["# News brief — fallback report", "", f"*Brief: {brief}*", "",
         f"The newsletter could not be generated ({reason}). The articles selected and extracted are listed below "
         "with their scores, the ranker's rationale and the extracted summary.", ""]
    for a in articles:
        L += [f"## {a['rank']}. {a['headline']}", "",
              f"- Relevance score: {a['score']}/3 · Date: {a['date']} · Source: {a['article_id']}",
              f"- Ranker rationale: {a.get('rationale', '')}",
              f"- Extracted summary: {a['extraction'].get('summary', '')}", ""]
    return "\n".join(L) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--extraction-dir", type=Path, required=True)
    ap.add_argument("--out-dir", type=Path)
    ap.add_argument("--num-ctx-max", type=int, default=32768)
    args = ap.parse_args(argv)
    X = json.loads((args.extraction_dir / "extraction.json").read_text(encoding="utf-8"))
    brief_id = "brief_" + hashlib.sha256(X["brief"].strip().encode()).hexdigest()[:10]
    out = args.out_dir or Path("results/newsletters") / brief_id
    out.mkdir(parents=True, exist_ok=True)
    brief = X["brief"]

    # only articles the Extractor processed successfully, in ranker order; checked against its top6/excluded lists
    top6_ids = [r["article_id"] for r in X["top6"]]
    excluded_ids = {r["article_id"] for r in X["excluded"]}
    articles, dropped = [], []
    for a in sorted(X["articles"], key=lambda a: a["rank"]):
        if a["article_id"] not in top6_ids or a["article_id"] in excluded_ids:
            dropped.append({"article_id": a["article_id"], "reason": "not a processed Top-6 article"})
        elif a.get("error") or not a.get("extraction"):
            dropped.append({"article_id": a["article_id"], "reason": f"extraction failed: {a.get('error')}"})
        else:
            articles.append(a)
    counts = {"top6": len(top6_ids), "excluded_by_extractor": len(excluded_ids),
              "extracted": len(X["articles"]), "used": len(articles), "dropped": dropped}
    print(f"Top 6: {len(top6_ids)}; excluded by the Extractor: {len(excluded_ids)}; extracted: {len(X['articles'])}; "
          f"used in the newsletter: {len(articles)}" + (f"; dropped {dropped}" if dropped else ""))
    result = {"brief": brief, "extraction_dir": str(args.extraction_dir), "created": now(), "counts": counts}

    if not articles:  # nothing relevant: no model call
        msg = (f"# News brief\n\n*Brief: {brief}*\n\n**No relevant news was found for this brief.** None of the "
               f"Top-{len(top6_ids)} articles of the ranking scored above 0 (or could be extracted), so no newsletter "
               "was written. See the Top-6 report for the articles that were considered.\n")
        (out / "newsletter.md").write_text(msg, encoding="utf-8")
        result.update({"status": "no_relevant_articles"})
        (out / "newsletter.json").write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
        print("No processed article: no model call; newsletter.md states that there is no relevant news.")
        return 0

    facts, meta = build_facts(articles)
    ids_by_article = {aid: [f for f in facts if facts[f]["article"] == aid] for aid in meta}
    for aid, ids in ids_by_article.items():
        if not ids:
            print(f"WARNING: {aid} has no verified fact", file=sys.stderr)
    blocks = []
    for aid, m in meta.items():
        lines = [f"### {aid} (rank {m['rank']}, relevance score {m['score']}/3) — {m['headline']} ({m['date']})"]
        lines += [f"- {fid} [{facts[fid]['kind']}, {facts[fid]['type']}]: {facts[fid]['text']}" for fid in ids_by_article[aid]]
        blocks.append("\n".join(lines))
    user = f"Brief: {brief}\n\nArticles in ranker order, with their numbered facts:\n\n" + "\n\n".join(blocks)

    base, model = os.environ.get("LLM_BASE_URL"), os.environ.get("LLM_MODEL")
    raw, info = None, {"error": "LLM_BASE_URL or LLM_MODEL not set"}
    sch = schema(ids_by_article)
    sha = hashlib.sha256((SYSTEM + json.dumps(sch, sort_keys=True)).encode()).hexdigest()
    (out / f"system_prompt_{sha[:12]}.txt").write_text(SYSTEM, encoding="utf-8")
    if base and model:
        base_ctx = int(os.environ.get("LLM_NUM_CTX", "8192"))
        need = ex.needed_ctx(len(SYSTEM) + len(user))
        steps = [base_ctx] + [c for c in ex.CTX_STEPS if base_ctx < c < args.num_ctx_max] + \
                ([args.num_ctx_max] if args.num_ctx_max > base_ctx else [])
        ctx = next((c for c in steps if c >= need), steps[-1])
        client = clf.Client(base, model, os.environ.get("LLM_API", "openai"), os.environ.get("LLM_API_KEY"), ctx, sch,
                            os.environ.get("LLM_THINK", "false").lower() == "true")
        result.update({"model": model, "api": client.api, "params": client.params(), "prompt_sha256": sha})
        raw, info = rk.call_json(client, SYSTEM, user, out / "calls.jsonl", {"step": "newsletter"})
    result.update({"user_prompt": user, "raw_output": info.get("raw_output"), "usage": info.get("usage"),
                   "facts": facts, "articles": meta})

    if raw is None or not (raw.get("sections") or raw.get("introduction")):
        reason = info.get("error") or "the model returned no sections"
        (out / "fallback_report.md").write_text(fallback_report(articles, brief, reason), encoding="utf-8")
        result.update({"status": "failed", "error": reason})
        (out / "newsletter.json").write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"Newsletter generation failed ({reason}); wrote {out / 'fallback_report.md'}")
        return 1
    news = validate(raw, facts, meta)
    (out / "newsletter.md").write_text(render(news, facts, meta, brief), encoding="utf-8")
    result.update({"status": "ok", "newsletter": news})
    (out / "newsletter.json").write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    (out / "run.json").write_text(json.dumps({"finished": now(), "status": "ok", "counts": counts,
                                              "flagged_sentences": news["flagged_sentences"],
                                              "problems": news["problems"], "model": result.get("model"),
                                              "params": result.get("params"), "prompt_sha256": sha}, indent=2),
                                  encoding="utf-8")
    print(f"Newsletter: {len(news['sections'])} sections, {news['flagged_sentences']} flagged sentences, "
          f"problems: {news['problems'] or 'none'} -> {out / 'newsletter.md'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
