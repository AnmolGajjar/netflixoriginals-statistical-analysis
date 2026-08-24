#!/usr/bin/env python3
"""Run the complete configured analytics workflow."""

from __future__ import annotations

import argparse
import json

from netflix_analysis.config import load_config
from netflix_analysis.workflow import run_workflow


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="configs/sample.yaml")
    args = parser.parse_args()
    summary = run_workflow(load_config(args.config))
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
