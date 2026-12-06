"""Profile the raw Bloomberg news dataset (read-only) and write results/raw_profile.json.

Run from the repository root:
    uv run --no-project --with pyarrow python src/01_profile_raw.py

No rows are filtered, merged or dropped: every statistic is computed on the full file.
"""

import json
from pathlib import Path

import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

RAW = Path("data/raw/bloomberg_financial_data.parquet.gzip")
OUT = Path("results/raw_profile.json")


def length_stats(arr: pa.ChunkedArray) -> dict:
    lengths = pc.utf8_length(arr)
    return {
        "min_chars": pc.min(lengths).as_py(),
        "approx_median_chars": round(pc.approximate_median(lengths).as_py(), 1),
        "mean_chars": round(pc.mean(lengths).as_py(), 1),
        "max_chars": pc.max(lengths).as_py(),
        "empty_strings": pc.sum(pc.equal(lengths, 0)).as_py(),
    }


def counts(arr) -> dict:
    vc = pc.value_counts(arr).to_pylist()
    return {str(v["values"]): v["counts"] for v in sorted(vc, key=lambda x: x["values"])}


def main() -> None:
    pf = pq.ParquetFile(RAW)
    meta = pf.metadata
    table = pq.read_table(RAW)
    n = table.num_rows
    print(f"Loaded {n} rows from {RAW} (no filtering applied)")

    profile: dict = {
        "file": str(RAW),
        "file_bytes": RAW.stat().st_size,
        "format": "Apache Parquet",
        "created_by": meta.created_by,
        "compression": sorted({meta.row_group(0).column(i).compression for i in range(meta.num_columns)}),
        "num_rows": n,
        "num_columns": table.num_columns,
        "schema": {f.name: str(f.type) for f in table.schema},
        "nulls": {name: table[name].null_count for name in table.column_names},
    }

    # Headline
    profile["Headline"] = {**length_stats(table["Headline"]), "distinct": pc.count_distinct(table["Headline"]).as_py()}

    # Journalists
    j = table["Journalists"]
    flat = pc.list_flatten(j)
    vc = sorted(pc.value_counts(flat).to_pylist(), key=lambda x: -x["counts"])
    profile["Journalists"] = {
        "list_length_counts": counts(pc.list_value_length(j)),
        "distinct_names": pc.count_distinct(flat).as_py(),
        "empty_string_names": pc.sum(pc.equal(pc.utf8_length(flat), 0)).as_py(),
        "top_10_names": [[x["values"], x["counts"]] for x in vc[:10]],
    }

    # Date
    d = table["Date"]
    link_day = pc.strptime(
        pc.struct_field(pc.extract_regex(table["Link"], r"/news/(?P<d>\d{4}-\d{2}-\d{2})/"), "d"),
        format="%Y-%m-%d",
        unit="ns",
    )
    diff = pc.days_between(link_day, pc.floor_temporal(d, unit="day"))
    profile["Date"] = {
        "min": str(pc.min(d).as_py()),
        "max": str(pc.max(d).as_py()),
        "timezone_in_schema": d.type.tz,
        "rows_per_year": counts(pc.year(d)),
        "sorted_ascending": pc.all(pc.greater_equal(d[1:], d[:-1])).as_py(),
        "link_date_missing": link_day.null_count,
        "days_Date_minus_link_date": {
            "equal_0": pc.sum(pc.equal(diff, 0)).as_py(),
            "equal_1": pc.sum(pc.equal(diff, 1)).as_py(),
            "greater_1": pc.sum(pc.greater(diff, 1)).as_py(),
            "negative": pc.sum(pc.less(diff, 0)).as_py(),
            "max": pc.max(diff).as_py(),
        },
    }

    # Link
    link = table["Link"]
    link_vc = pc.value_counts(link)
    dup = pc.filter(link_vc, pc.greater(pc.struct_field(link_vc, "counts"), 1))
    profile["Link"] = {
        **length_stats(link),
        "distinct": pc.count_distinct(link).as_py(),
        "starts_with_bloomberg_news": pc.sum(pc.starts_with(link, "http://www.bloomberg.com/news/")).as_py(),
        "ends_with_html": pc.sum(pc.ends_with(link, ".html")).as_py(),
        "links_appearing_more_than_once": len(dup),
        "extra_rows_from_duplicate_links": pc.sum(pc.subtract(pc.struct_field(dup, "counts"), 1)).as_py() or 0,
    }

    # Article
    a = table["Article"]
    profile["Article"] = {
        **length_stats(a),
        "distinct": pc.count_distinct(a).as_py(),
        "shorter_than_200_chars": pc.sum(pc.less(pc.utf8_length(a), 200)).as_py(),
    }

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(profile, indent=2, ensure_ascii=False) + "\n")
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    main()
