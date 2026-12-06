"""Entry point of the `my-analysis` command: runs the whole pipeline (src/12_run_pipeline.py)."""

import importlib.util
import sys
from pathlib import Path


def main() -> None:
    script = Path(__file__).resolve().parents[1] / "12_run_pipeline.py"
    spec = importlib.util.spec_from_file_location("run_pipeline", script)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    sys.exit(module.main(sys.argv[1:]))
