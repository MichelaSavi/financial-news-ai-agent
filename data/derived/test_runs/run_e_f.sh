#!/bin/bash
# Full pipeline tests (e) small dataset without screening, (f) one week with screening.
cd /root/my-analysis
export LLM_BASE_URL=http://my-server:11434 LLM_MODEL=gemma4:12b PYTHONUNBUFFERED=1
T="--out data/derived/test_runs/results --work data/derived/test_runs/work"
B=data/derived/test_datasets/briefs/cee_first_week_sep_2012.txt
/root/.local/bin/uv run my-analysis --dataset data/derived/test_datasets/bloomberg_small_40.parquet --brief $B --run-id test_e_small $T > data/derived/test_runs/test_e_small.log 2>&1
/root/.local/bin/uv run my-analysis --dataset data/derived/test_datasets/bloomberg_2012_09.parquet --brief $B --run-id test_f_week $T > data/derived/test_runs/test_f_week.log 2>&1
echo done > data/derived/test_runs/run_e_f.done
