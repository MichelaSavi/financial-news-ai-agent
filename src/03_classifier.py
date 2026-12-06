"""Classifier: label each article with the taxonomy in codebook.md, using an LLM served by Ollama.

What it does
- Reads the label ids, definitions and rules from codebook.md, so the labels
  always match the codebook. Changing the codebook changes the prompt; the
  prompt's SHA-256 is recorded with every label.
- For each article sends the headline and the first 500 characters of the
  article text (after removing the "To contact the reporter/editor..."
  boilerplate) to the model, with temperature 0 and seed 42.
- Asks for JSON constrained by a JSON schema (label ids as enums). Every label,
  and the financial scope, must come with `evidence`: a phrase copied word for
  word from the headline or text. The answer is then checked again in Python:
    * each evidence phrase is searched in the headline and text sent to the
      model (case, quotes and spacing normalised). A phrase made of fragments
      joined by "..." or "\u2026" counts as found when every fragment is in the
      text, in the same order (user decision, 2026-12-06); such labels are also
      listed in `joined_evidence`. Labels whose evidence is missing or not
      found are kept but listed in `unverified_evidence` (plan section 4:
      flag, do not silently correct);
    * unknown labels are removed and recorded in `invalid_labels`;
    * a parent is removed when one of its children is also present (rule 4);
    * an `out_of_scope` article gets no labels (codebook choice A);
    * an empty dimension without a reason gets `missing_reason`.
- `--reverify` re-runs these Python checks on an existing labels.jsonl, from
  the saved model responses, without calling the model.
- Logs the prompt, the raw output and the model name of every call
  (AGENTS.md): calls.jsonl plus the system prompt saved once per prompt hash.
  Each line of labels.jsonl also holds the article id, labels, evidence,
  user prompt, raw response, model, parameters and timing of the final call.
- Can be stopped and restarted: articles already labelled with the same
  prompt are skipped.

Configuration (environment variables; nothing secret is written to disk)
    LLM_BASE_URL   server root, e.g. http://my-server:11434   (required)
    LLM_MODEL      model name as the server knows it          (required)
    LLM_API        "openai" (/v1/chat/completions, default) or "ollama" (/api/chat)
    LLM_API_KEY    optional bearer token
    LLM_NUM_CTX    context length to request (native "ollama" API only; default 8192)
    LLM_THINK      "true" to let the model reason before answering (native "ollama" API only; default "false")

Usage (from the repository root)
    uv run --no-project --with pandas --with pyarrow \
        python src/03_classifier.py data/derived/training_clean.parquet --sample 1000
    # --dry-run prints the prompt for the first article without calling the model.

Output (default directory data/derived/classifications/<input-stem>/)
    labels.jsonl                 one line per article
    calls.jsonl                  one line per model call (prompt, raw output, model, usage, time)
    system_prompt_<sha12>.txt    the system prompt used
    runs.jsonl                   one line per run (settings, counts, timing)
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from threading import Lock

import pandas as pd
import pyarrow.parquet as pq

CODEBOOK = Path("codebook.md")
SEED = 42
TEXT_CHARS = 500
DIMENSIONS = ("topics", "geographies", "sectors", "structural_themes")
# Official ISO 3166-1 alpha-2 codes (249), generated once with pycountry 26.2.16.
# "EU", "UK" and other non-country codes are not valid geographies (codebook section 5).
ISO2 = frozenset("""
    AD AE AF AG AI AL AM AO AQ AR AS AT AU AW AX AZ BA BB BD BE BF BG BH BI BJ BL BM BN BO BQ BR BS
    BT BV BW BY BZ CA CC CD CF CG CH CI CK CL CM CN CO CR CU CV CW CX CY CZ DE DJ DK DM DO DZ EC EE
    EG EH ER ES ET FI FJ FK FM FO FR GA GB GD GE GF GG GH GI GL GM GN GP GQ GR GS GT GU GW GY HK HM
    HN HR HT HU ID IE IL IM IN IO IQ IR IS IT JE JM JO JP KE KG KH KI KM KN KP KR KW KY KZ LA LB LC
    LI LK LR LS LT LU LV LY MA MC MD ME MF MG MH MK ML MM MN MO MP MQ MR MS MT MU MV MW MX MY MZ NA
    NC NE NF NG NI NL NO NP NR NU NZ OM PA PE PF PG PH PK PL PM PN PR PS PT PW PY QA RE RO RS RU RW
    SA SB SC SD SE SG SH SI SJ SK SL SM SN SO SR SS ST SV SX SY SZ TC TD TF TG TH TJ TK TL TM TN TO
    TR TT TV TW TZ UA UG UM US UY UZ VA VC VE VG VI VN VU WF WS YE YT ZA ZM ZW
""".split())

# Reminders added to the prompt after the 100-article test of 2026-12-06 (see mistakes.md).
# They restate codebook rules the model broke most often; they do not add new rules.
REMINDERS = """
- out_of_scope: sports of any kind (athletes, teams, matches, transfers, league labour talks and lockouts),
  arts, entertainment, lifestyle, auctions of collectibles and cars, scientific or medical studies, ordinary
  crime and accidents. general.public_policy_and_society is only for laws and government policy.
- sectors: leave empty unless the text itself says what industry the company is in and that industry matters
  to the story. Never infer an industry from a company name. Macro data, stock indices, bond, currency and
  money-market items, central banks and governments have no sector.
- structural_themes: leave empty unless the text itself talks about a long-term trend or persistent mechanism
  (see the explicit cues). A single event, result or price move never qualifies. Most articles have no theme.
- topics: usually one or two. Add a topic only if the text discusses it, not if it is merely mentioned.
- geographies: ISO 3166-1 alpha-2 country codes only (GB, not UK). For the European Union use european_union,
  for the euro area use euro_area. Never "EU".
"""
ID_CELL = re.compile(r"^`([a-z][a-z0-9_]*(?:\.[a-z0-9_]+)*)`$")


# --------------------------------------------------------------------------- codebook

def _sections(text: str) -> dict[str, str]:
    """Split the codebook into {section number: body} on '## N.' headings."""
    parts = re.split(r"(?m)^## (\d+)\. ", text)
    return {parts[i]: parts[i + 1] for i in range(1, len(parts), 2)}


def _subsection(body: str, title_start: str) -> str:
    m = re.search(rf"(?m)^### {re.escape(title_start)}.*$", body)
    if not m:
        raise ValueError(f"codebook: subsection '{title_start}' not found")
    rest = body[m.end():]
    nxt = re.search(r"(?m)^### ", rest)
    return rest[: nxt.start()] if nxt else rest


def _rows(body: str) -> list[list[str]]:
    """Table rows as lists of stripped cells, without header and separator rows."""
    rows = []
    for line in body.splitlines():
        if not line.startswith("|") or re.match(r"^\|\s*-", line):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if cells and cells[0] in ("Id", "Label", "Code", "Parent", "#"):
            continue
        rows.append(cells)
    return rows


def _id(cell: str) -> str | None:
    m = ID_CELL.match(cell)
    return m.group(1) if m else None


def _with_parents(ids: list[str]) -> list[str]:
    out = list(ids)
    for i in ids:
        parts = i.split(".")
        for k in range(1, len(parts)):
            p = ".".join(parts[:k])
            if p not in out:
                out.append(p)
    return out


def load_codebook(path: Path = CODEBOOK) -> dict:
    """Parse label ids, definitions and rule text from codebook.md."""
    text = path.read_text(encoding="utf-8")
    s = _sections(text)

    scope = {}
    for r in _rows(s["3"]):
        if (i := _id(r[0])):
            scope[i] = f"{r[1]} Include: {r[2]} Boundary: {r[3]}"

    topics = {i: r[1] for r in _rows(s["4"]) if (i := _id(r[0]))}

    geo_regions = {i: r[1] for r in _rows(s["5"]) if (i := _id(r[0]))}

    sectors = {}
    sector_parents = []
    for r in _rows(s["6"]):
        if (p := _id(r[0])):
            sector_parents.append(p)
        if len(r) > 2 and (c := _id(r[1])):
            sectors[c] = r[2]

    themes = {i: f"{r[1]} Explicit cues: {r[2]}" for r in _rows(s["7"]) if (i := _id(r[0]))}

    reasons = [i for r in _rows(_subsection(s["2"], "2.3")) if (i := _id(r[0]))]
    examples = s["8"].split("\n\n", 2)[2].split("\n---")[0].strip()  # worked examples, without the intro

    geo_intro = s["5"].split("|")[0].split("\n", 1)[1].strip()  # drop the heading line
    rules = "\n\n".join([
        _subsection(s["2"], "2.1").strip(),
        _subsection(s["2"], "2.2").strip(),
    ])
    return {
        "scope": scope,
        "topics": topics,
        "topic_ids": _with_parents(list(topics)),
        "geo_regions": geo_regions,
        "sectors": sectors,
        "sector_ids": list(dict.fromkeys(_with_parents(list(sectors)) + sector_parents)),
        "themes": themes,
        "reasons": reasons,
        "rules": rules,
        "geo_intro": geo_intro,
        "examples": examples,
    }


def build_system_prompt(cb: dict) -> str:
    def block(d: dict) -> str:
        return "\n".join(f"- {k}: {v}" for k, v in d.items())
    parents = [t for t in cb["topic_ids"] if t not in cb["topics"]]
    return f"""You classify Bloomberg News articles (2006-2013) using the codebook below.
Answer with one JSON object only, following the schema you are given. Use only the label ids listed here.

# General rules
{cb["rules"]}

# Reasons for an empty dimension (put one in empty_reasons for every empty dimension)
{", ".join(cb["reasons"])}

# financial_scope (exactly one)
{block(cb["scope"])}

# topics (zero or more; most specific id; never a parent together with its child)
{block(cb["topics"])}
Parent ids, only when no child fits: {", ".join(parents)}

# geographies (zero or more)
{cb["geo_intro"]}
Region and supranational ids:
{block(cb["geo_regions"])}

# sectors (zero or more; only when the industry is materially relevant and stated in the text)
{block(cb["sectors"])}

# structural_themes (zero or more; only when the text explicitly discusses a long-term trend)
{block(cb["themes"])}

# Key reminders (the rules most often broken)
{REMINDERS.strip()}

# Worked examples from the codebook
{cb["examples"]}

# Output
- financial_scope, and scope_evidence: a phrase from the headline or text that shows the article's subject.
- topics, geographies, sectors, structural_themes: each a list of objects {{"label": <id>, "evidence": <phrase>}}.
- evidence: copy a short phrase (at most about 20 words) WORD FOR WORD from the headline or text above, which
  supports that label. Do not paraphrase, translate or summarise. If you cannot find such a phrase, do not
  assign the label. (The worked examples show only the labels; in your answer every label has its evidence.)
- empty_reasons: an object with a reason for each empty dimension.
- note: one short sentence, may be empty.
"""


def json_schema(cb: dict) -> dict:
    arr = lambda ids: {"type": "array", "items": {
        "type": "object",
        "properties": {"label": {"type": "string", "enum": ids}, "evidence": {"type": "string"}},
        "required": ["label", "evidence"]}}
    geo_enum = list(cb["geo_regions"])
    return {
        "type": "object",
        "properties": {
            "financial_scope": {"type": "string", "enum": list(cb["scope"])},
            "scope_evidence": {"type": "string"},
            "topics": arr(cb["topic_ids"]),
            "geographies": arr(sorted(ISO2) + geo_enum),
            "sectors": arr(cb["sector_ids"]),
            "structural_themes": arr(list(cb["themes"])),
            "empty_reasons": {"type": "object",
                              "properties": {d: {"type": "string", "enum": cb["reasons"]} for d in DIMENSIONS}},
            "note": {"type": "string"},
        },
        "required": ["financial_scope", "scope_evidence", *DIMENSIONS, "empty_reasons", "note"],
    }


# --------------------------------------------------------------------------- articles

def article_text(article: str) -> str:
    i = article.find("To contact the")
    if i >= 0:
        article = article[:i]
    return " ".join(article.split())[:TEXT_CHARS]


def user_prompt(headline: str, article: str) -> str:
    return f"Headline: {headline}\nText (first {TEXT_CHARS} characters): {article_text(article)}"


# --------------------------------------------------------------------------- validation

def _norm(text: str) -> str:
    """Normalise for evidence matching: case, spacing, quote marks (incl. Bloomberg's "Sweden 's", "interest- rates")."""
    for a, b in (("\u2019", "'"), ("\u2018", "'"), ("\u201c", '"'), ("\u201d", '"'), ("``", '"'), ("''", '"')):
        text = text.replace(a, b)
    text = re.sub(r"\s+'", "'", " ".join(text.lower().split()))
    text = re.sub(r"-\s+", "-", text)          # Bloomberg line-break hyphens: "interest- rates"
    text = re.sub(r"[\"']", "", text)          # quote marks are ignored, not only their type
    return text.strip(" .,;:\u2026")


ELLIPSIS = re.compile(r"\s*(?:\.\s?\.\s?\.|\u2026)\s*")


def evidence_found(evidence: str, source: str) -> tuple[bool, bool]:
    """Return (found, joined). Fragments joined by an ellipsis must all occur in order."""
    src = _norm(source)
    fragments = [_norm(f) for f in ELLIPSIS.split(evidence or "")]
    fragments = [f for f in fragments if f]
    if not fragments:
        return False, False
    pos = 0
    for f in fragments:
        i = src.find(f, pos)
        if i < 0:
            return False, len(fragments) > 1
        pos = i + len(f)
    return True, len(fragments) > 1


def clean_labels(raw: dict, cb: dict, source: str = "") -> dict:
    allowed = {
        "topics": set(cb["topic_ids"]),
        "sectors": set(cb["sector_ids"]),
        "structural_themes": set(cb["themes"]),
    }
    geo_ids = set(cb["geo_regions"])
    invalid, fixes = {}, []

    scope = raw.get("financial_scope")
    if scope not in cb["scope"]:
        invalid["financial_scope"] = scope
        scope = None

    out = {"financial_scope": scope}
    evidence = {"financial_scope": raw.get("scope_evidence", "")}
    for d in DIMENSIONS:
        vals = raw.get(d) or []
        if not isinstance(vals, list):
            vals = [vals]
        ev_d = {}
        labels = []
        for item in vals:  # {"label": id, "evidence": phrase}, or a bare id
            if isinstance(item, dict):
                lab = item.get("label")
                ev_d.setdefault(lab, item.get("evidence", ""))
            else:
                lab = item
            labels.append(lab)
        keep, bad = [], []
        for v in labels:
            ok = (v in ISO2 or v in geo_ids) if d == "geographies" else v in allowed[d]
            (keep if ok and v not in keep else bad if not ok else []).append(v)
        # rule 4: drop a parent when one of its children is present
        parents = {k for k in keep if any(o.startswith(k + ".") for o in keep)}
        if parents:
            fixes.append(f"{d}: removed parent(s) {sorted(parents)}")
            keep = [k for k in keep if k not in parents]
        if bad:
            invalid[d] = bad
        out[d] = keep
        evidence[d] = {k: ev_d.get(k, "") for k in keep}

    reasons = raw.get("empty_reasons") or {}
    if not isinstance(reasons, dict):
        reasons = {}
    if scope == "out_of_scope":
        if any(out[d] for d in DIMENSIONS):
            fixes.append("out_of_scope: labels removed")
        for d in DIMENSIONS:
            out[d] = []
            evidence[d] = {}
        reasons = {d: "out_of_scope_article" for d in DIMENSIONS}
    out["empty_reasons"] = {}
    for d in DIMENSIONS:
        if not out[d]:
            r = reasons.get(d)
            out["empty_reasons"][d] = r if r in cb["reasons"] else "missing_reason"
    unverified, joined = [], []
    checks = [("financial_scope", scope, evidence["financial_scope"])] if scope else []
    checks += [(d, lab, ev) for d in DIMENSIONS for lab, ev in evidence[d].items()]
    for d, lab, ev in checks:
        found, was_joined = evidence_found(ev, source)
        item = {"dimension": d, "label": lab, "evidence": ev}
        (unverified if not found else joined if was_joined else []).append(item)
    out["evidence"] = evidence
    out["unverified_evidence"] = unverified
    out["joined_evidence"] = joined
    out["note"] = raw.get("note", "")
    out["invalid_labels"] = invalid
    out["fixes"] = fixes
    return out


# --------------------------------------------------------------------------- model call

class Client:
    def __init__(self, base_url: str, model: str, api: str, key: str | None, num_ctx: int, schema: dict,
                 think: bool = False):
        self.base, self.model, self.api, self.key = base_url.rstrip("/"), model, api, key
        self.num_ctx, self.schema, self.think = num_ctx, schema, think

    def params(self) -> dict:
        p = {"temperature": 0, "seed": SEED}
        if self.api == "ollama":
            p.update({"num_ctx": self.num_ctx, "think": self.think})
        return p

    def chat(self, system: str, user: str, timeout: float = 600) -> tuple[str, dict]:
        msgs = [{"role": "system", "content": system}, {"role": "user", "content": user}]
        if self.api == "ollama":
            url = f"{self.base}/api/chat"
            body = {"model": self.model, "messages": msgs, "stream": False, "format": self.schema,
                    "think": self.think,
                    "options": {"temperature": 0, "seed": SEED, "num_ctx": self.num_ctx}}
        else:
            url = f"{self.base}/v1/chat/completions"
            body = {"model": self.model, "messages": msgs, "temperature": 0, "seed": SEED,
                    "response_format": {"type": "json_schema",
                                        "json_schema": {"name": "classification", "schema": self.schema}}}
        headers = {"Content-Type": "application/json"}
        if self.key:
            headers["Authorization"] = f"Bearer {self.key}"
        req = urllib.request.Request(url, data=json.dumps(body).encode(), headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                data = json.loads(r.read())
        except urllib.error.HTTPError as e:  # keep the server's explanation
            raise urllib.error.URLError(f"HTTP {e.code}: {e.read()[:300].decode(errors='replace')}") from None
        if self.api == "ollama":
            content = data["message"]["content"]
            usage = {"prompt_tokens": data.get("prompt_eval_count"), "completion_tokens": data.get("eval_count")}
        else:
            content = data["choices"][0]["message"]["content"]
            usage = data.get("usage") or {}
        return content, {"prompt_tokens": usage.get("prompt_tokens"), "completion_tokens": usage.get("completion_tokens"),
                         "model_reported": data.get("model")}


# --------------------------------------------------------------------------- main

def reverify(labels_path: Path, cb: dict) -> int:
    """Recompute validation and evidence checks from the saved raw responses (deterministic, no model calls)."""
    recs = [json.loads(l) for l in labels_path.open(encoding="utf-8")]
    before = sum(bool(r.get("unverified_evidence")) for r in recs)
    done = 0
    for r in recs:
        if r.get("error") or not r.get("raw_output") or "user_prompt" not in r:
            continue
        head, _, text = r["user_prompt"].partition("\n")
        source = head.removeprefix("Headline: ") + "\n" + text.split(": ", 1)[1]
        r.update(clean_labels(json.loads(r["raw_output"]), cb, source))
        r["reverified_at"] = now()
        done += 1
    tmp = labels_path.with_suffix(".jsonl.tmp")
    with tmp.open("w", encoding="utf-8") as f:
        for r in recs:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    tmp.replace(labels_path)
    after = sum(bool(r.get("unverified_evidence")) for r in recs)
    joined = sum(bool(r.get("joined_evidence")) for r in recs)
    print(f"Re-verified {done} of {len(recs)} records in {labels_path}: articles with unverified evidence "
          f"{before} -> {after}; articles with evidence verified as ordered fragments: {joined}")
    return 0


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("input", type=Path, help="Parquet file with the raw schema (e.g. output of 02_cleaner.py)")
    ap.add_argument("--out-dir", type=Path, help="Default: data/derived/classifications/<input-stem>/")
    ap.add_argument("--links-csv", type=Path,
                    help="Classify only the articles whose Link is in the 'link' column of this CSV")
    ap.add_argument("--sample", type=int, help=f"Classify a random sample of N articles (seed {SEED})")
    ap.add_argument("--limit", type=int, help="Stop after N articles in this run")
    ap.add_argument("--workers", type=int, default=1, help="Parallel requests (default 1)")
    ap.add_argument("--dry-run", action="store_true", help="Print the prompt for the first article and exit")
    ap.add_argument("--reverify", action="store_true",
                    help="Re-run the Python checks on <out-dir>/labels.jsonl from the saved responses; no model calls")
    args = ap.parse_args(argv)

    cb = load_codebook()
    system = build_system_prompt(cb)
    schema = json_schema(cb)
    sha = hashlib.sha256((system + json.dumps(schema, sort_keys=True)).encode()).hexdigest()

    stem = args.input.name.split(".")[0]
    out_dir = args.out_dir or Path("data/derived/classifications") / stem
    if args.reverify:
        return reverify(out_dir / "labels.jsonl", cb)
    if out_dir.resolve().is_relative_to(Path("data/raw").resolve()):
        print("Refusing to write into data/raw/.", file=sys.stderr)
        return 2

    cols = ["Link", "Date", "Headline", "Article"]
    if "raw_row_index" in pq.read_schema(args.input).names:
        cols.append("raw_row_index")
    df = pq.read_table(args.input, columns=cols).to_pandas()
    df["Article"] = df["Article"].map(lambda a: a[:4000])  # only the start is used
    print(f"Loaded {len(df)} articles from {args.input}")
    if args.links_csv:
        wanted = set(pd.read_csv(args.links_csv, usecols=["link"], encoding="utf-8-sig")["link"])
        df = df[df["Link"].isin(wanted)]
        print(f"Kept {len(df)} articles listed in {args.links_csv} ({len(wanted)} links in the file)")
        if len(df) != len(wanted):
            print(f"WARNING: {len(wanted) - len(df)} links of {args.links_csv} are not in {args.input}", file=sys.stderr)
    if args.sample:
        df = df.sample(n=min(args.sample, len(df)), random_state=SEED).sort_values("Date", kind="stable")
        print(f"Random sample of {len(df)} articles (seed {SEED})")

    if args.dry_run:
        r = df.iloc[0]
        print(f"--- system prompt ({len(system)} characters, sha256 {sha[:12]}) ---\n{system}")
        print(f"--- user prompt ---\n{user_prompt(r.Headline, r.Article)}")
        print(f"--- {len(cb['topic_ids'])} topic ids, {len(cb['sector_ids'])} sector ids, "
              f"{len(cb['themes'])} themes, {len(cb['geo_regions'])} region ids, reasons {cb['reasons']}")
        return 0

    base, model = os.environ.get("LLM_BASE_URL"), os.environ.get("LLM_MODEL")
    if not base or not model:
        print("Set LLM_BASE_URL and LLM_MODEL (see the docstring).", file=sys.stderr)
        return 2
    api = os.environ.get("LLM_API", "openai")
    client = Client(base, model, api, os.environ.get("LLM_API_KEY"),
                    int(os.environ.get("LLM_NUM_CTX", "8192")), schema,
                    think=os.environ.get("LLM_THINK", "false").lower() == "true")

    # Labels are comparable only with the same prompt, model and parameters: fingerprint all of them.
    sha = hashlib.sha256((sha + model + api + json.dumps(client.params(), sort_keys=True)).encode()).hexdigest()
    out_dir.mkdir(parents=True, exist_ok=True)
    labels_path, calls_path = out_dir / "labels.jsonl", out_dir / "calls.jsonl"
    prompt_file = out_dir / f"system_prompt_{sha[:12]}.txt"
    if not prompt_file.exists():
        prompt_file.write_text(system + "\n\n# JSON schema\n" + json.dumps(schema, indent=2), encoding="utf-8")

    done = set()
    if labels_path.exists():
        for line in labels_path.open(encoding="utf-8"):
            rec = json.loads(line)
            if rec.get("prompt_sha256") != sha:
                print(f"{labels_path} contains labels made with another prompt, codebook, model or parameters "
                      f"({rec.get('prompt_sha256', '?')[:12]} vs {sha[:12]}). Use another --out-dir.", file=sys.stderr)
                return 2
            if not rec.get("error"):
                done.add(rec["link"])
    before = len(df)
    df = df[~df["Link"].isin(done)]
    print(f"Skipped {before - len(df)} articles already labelled in {labels_path}: {len(df)} to do")
    if args.limit:
        df = df.iloc[: args.limit]
        print(f"--limit {args.limit}: {len(df)} articles in this run")

    lock = Lock()
    stats = {"ok": 0, "error": 0, "invalid": 0, "fixed": 0, "truncated": 0, "unverified": 0}
    expected_tokens = len(system) / 4  # rough: ~4 characters per token
    t0 = time.time()

    def work(row) -> None:
        user = user_prompt(row.Headline, row.Article)
        source = f"{row.Headline}\n{article_text(row.Article)}"  # exactly what the model saw
        rec = {"article_id": row.Link, "link": row.Link, "date": str(row.Date), "headline": row.Headline}
        if hasattr(row, "raw_row_index"):
            rec["raw_row_index"] = int(row.raw_row_index)
        raw_out, err, parsed = None, None, None
        for attempt in (1, 2, 3):
            t = time.time()
            try:
                raw_out, usage = client.chat(system, user)
                err = None
            except (urllib.error.URLError, TimeoutError, KeyError, json.JSONDecodeError) as e:
                raw_out, usage, err = None, {}, f"{type(e).__name__}: {e}"
            call = {"time": now(), "link": row.Link, "attempt": attempt, "model": model, "api": api,
                    "params": client.params(), "prompt_sha256": sha, "user_prompt": user,
                    "raw_output": raw_out, "usage": usage, "latency_s": round(time.time() - t, 2), "error": err}
            with lock:
                with calls_path.open("a", encoding="utf-8") as f:
                    f.write(json.dumps(call, ensure_ascii=False) + "\n")
            if raw_out is not None and (usage.get("prompt_tokens") or 1e9) < 0.6 * expected_tokens:
                # The server read far fewer tokens than the prompt has: its context window cut the prompt.
                with lock:
                    stats["truncated"] += 1
                    if stats["truncated"] == 1:
                        print(f"WARNING: the server reports {usage['prompt_tokens']} prompt tokens, but the prompt has "
                              f"about {expected_tokens:.0f}: it is probably truncated. Raise the context length "
                              f"(LLM_API=ollama with LLM_NUM_CTX, or the server's OLLAMA_CONTEXT_LENGTH).",
                              file=sys.stderr, flush=True)
                rec["possible_truncation"] = True
            if raw_out is not None:
                try:
                    parsed = json.loads(raw_out)
                    break
                except json.JSONDecodeError as e:
                    err = f"output is not JSON: {e}"
            time.sleep(2 ** attempt)
        if parsed is None:
            rec.update({"error": err})
        else:
            rec.update(clean_labels(parsed, cb, source))
        rec.update({"model": model, "api": api, "params": client.params(), "prompt_sha256": sha,
                    "user_prompt": user, "raw_output": raw_out, "usage": usage,
                    "latency_s": round(time.time() - t, 2), "attempts": attempt, "labelled_at": now()})
        with lock:
            with labels_path.open("a", encoding="utf-8") as f:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            stats["error" if parsed is None else "ok"] += 1
            stats["invalid"] += bool(rec.get("invalid_labels"))
            stats["fixed"] += bool(rec.get("fixes"))
            stats["unverified"] += bool(rec.get("unverified_evidence"))
            n = stats["ok"] + stats["error"]
            if n % 25 == 0 or n == len(df):
                rate = (time.time() - t0) / n
                print(f"{n}/{len(df)} done, {rate:.1f} s/article, about {rate * (len(df) - n) / 3600:.1f} h left "
                      f"(errors {stats['error']}, with invalid labels {stats['invalid']})", flush=True)

    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        list(pool.map(work, df.itertuples(index=False)))

    run = {"finished": now(), "input": str(args.input), "sample": args.sample, "limit": args.limit,
           "model": model, "api": api, "params": client.params(), "prompt_sha256": sha, "text_chars": TEXT_CHARS,
           "articles": len(df), **stats, "seconds": round(time.time() - t0, 1)}
    with (out_dir / "runs.jsonl").open("a", encoding="utf-8") as f:
        f.write(json.dumps(run) + "\n")
    print(f"Run finished: {stats['ok']} labelled, {stats['error']} errors, "
          f"{stats['invalid']} with invalid labels removed, {stats['fixed']} with rule fixes, "
          f"{stats['truncated']} calls with a possibly truncated prompt, "
          f"{stats['unverified']} with unverified evidence. Output: {out_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
