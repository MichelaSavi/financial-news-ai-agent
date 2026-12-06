"""Cleaner: check a dataset against the schema in data/README.md and drop duplicate articles.

Steps
1. Read the expected columns and Arrow types from the "### Columns" table of
   the raw-dataset section in data/README.md.
2. Compare them with the input file. Missing columns, extra columns or a
   different type are errors: the script prints them and exits with code 1
   without writing anything.
3. Drop duplicate articles. Two rows are duplicates when they have the same
   `Link`. The row with the earliest `Date` is kept; on equal dates, the
   first row in the file is kept.
4. Write the result, keeping the input's row order, schema and columns.

Usage (from the repository root):
    uv run --no-project --with pandas --with pyarrow \
        python src/02_cleaner.py data/derived/training.parquet
    # -> data/derived/training_clean.parquet

Never writes into data/raw/.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

README = Path("data/README.md")
RAW_DIR = Path("data/raw").resolve()
KEY = "Link"
DATE = "Date"


def expected_schema(readme: Path = README) -> dict[str, str]:
    """Return {column: arrow_type} from the first '### Columns' table in the README."""
    text = readme.read_text(encoding="utf-8")
    start = text.find("### Columns")
    if start < 0:
        raise ValueError(f"No '### Columns' section in {readme}")
    schema: dict[str, str] = {}
    for line in text[start:].splitlines()[1:]:
        if line.startswith("#"):  # next section
            break
        m = re.match(r"\|\s*`([^`]+)`\s*\|\s*`([^`]+)`\s*\|", line)
        if m:
            schema[m.group(1)] = m.group(2)
    if not schema:
        raise ValueError(f"No column rows found under '### Columns' in {readme}")
    return schema


def normalise_type(t: pa.DataType) -> str:
    """Write an Arrow type the way the README does (e.g. list<element: string> -> list<string>)."""
    if pa.types.is_list(t) or pa.types.is_large_list(t):
        return f"list<{normalise_type(t.value_type)}>"
    if pa.types.is_large_string(t):
        return "string"
    return str(t)


def check_columns(table: pa.Table, expected: dict[str, str]) -> list[str]:
    """Return a list of problems (empty when the table matches the README)."""
    actual = {f.name: normalise_type(f.type) for f in table.schema}
    problems = []
    for col in expected:
        if col not in actual:
            problems.append(f"missing column: {col}")
    for col in actual:
        if col not in expected:
            problems.append(f"extra column not in {README}: {col}")
    for col, typ in expected.items():
        if col in actual and actual[col] != typ:
            problems.append(f"type of {col}: expected {typ}, found {actual[col]}")
    return problems


def drop_duplicates(table: pa.Table) -> tuple[pa.Table, int]:
    """Keep, for each Link, the row with the earliest Date (first in file on ties)."""
    keys = pd.DataFrame({"link": table[KEY].to_pandas(), "date": table[DATE].to_pandas()})
    keys["pos"] = range(len(keys))
    # Earliest date first, then file position; keep the first row of each link, back in file order.
    keep = (keys.sort_values(["date", "pos"], kind="stable")
                .drop_duplicates("link", keep="first")["pos"]
                .sort_values()
                .to_numpy())
    return table.take(pa.array(keep)), table.num_rows - len(keep)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("input", type=Path, help="Parquet file to clean")
    ap.add_argument("-o", "--output", type=Path, help="Output Parquet (default: data/derived/<input-stem>_clean.parquet)")
    ap.add_argument("--check-only", action="store_true", help="Only check the columns and count duplicates; write nothing")
    args = ap.parse_args(argv)

    stem = args.input.name.split(".")[0]
    output = args.output or Path("data/derived") / f"{stem}_clean.parquet"
    if output.resolve().is_relative_to(RAW_DIR):
        print(f"Refusing to write into {RAW_DIR}: data/raw/ must never be modified.", file=sys.stderr)
        return 2

    table = pq.read_table(args.input)
    print(f"Loaded {table.num_rows} rows, {table.num_columns} columns from {args.input}")

    expected = expected_schema()
    problems = check_columns(table, expected)
    if problems:
        print(f"Columns do NOT match {README}:", file=sys.stderr)
        for p in problems:
            print(f"  - {p}", file=sys.stderr)
        return 1
    print(f"Columns match {README}: {', '.join(f'{c} ({t})' for c, t in expected.items())}")

    for col in (KEY, DATE):
        nulls = table[col].null_count
        if nulls:
            print(f"{col} has {nulls} null values: cannot de-duplicate reliably.", file=sys.stderr)
            return 1

    cleaned, dropped = drop_duplicates(table)
    print(f"Dropped {dropped} rows with a duplicated {KEY} (kept the earliest {DATE}, first in file on ties): "
          f"{cleaned.num_rows} rows left")

    if args.check_only:
        print("--check-only: nothing written")
        return 0
    output.parent.mkdir(parents=True, exist_ok=True)
    pq.write_table(cleaned, output)
    print(f"Wrote {cleaned.num_rows} rows to {output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
