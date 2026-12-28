#!/bin/bash
# Rerun everything: the headline flip, then the full 4,800-flip sweep and its table.
# About 15 minutes on a 12 GB GPU; downloads Qwen3-1.7B (~4 GB) on first run.
set -e
cd "$(dirname "$0")"
python live.py
python sweep.py --weights 300 --out results/sweep_rerun.jsonl
python analyze.py results/sweep_rerun.jsonl
