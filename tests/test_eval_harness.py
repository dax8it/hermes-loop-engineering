import csv
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNNER = ROOT / "evals" / "harness" / "run_eval.py"
RESULTS = ROOT / "evals" / "results" / "latest_smoke.csv"


def test_eval_harness_runs_and_writes_comparable_results():
    completed = subprocess.run(
        [sys.executable, str(RUNNER), "--tasks", "evals/fixtures/tasks.yaml", "--out", str(RESULTS)],
        cwd=ROOT,
        text=True,
        capture_output=True,
        timeout=30,
    )
    assert completed.returncode == 0, completed.stderr + completed.stdout
    rows = list(csv.DictReader(RESULTS.open()))
    assert rows, "eval harness wrote no rows"
    modes = {row["mode"] for row in rows}
    assert {"baseline", "loop_skill"}.issubset(modes)
    required_cols = {
        "task_id", "task_type", "mode", "verified_success", "token_estimate",
        "tool_calls", "retries", "non_progress_events", "clean_stop", "score"
    }
    assert required_cols.issubset(rows[0].keys())


def test_loop_skill_beats_baseline_on_synthetic_smoke_score():
    subprocess.run(
        [sys.executable, str(RUNNER), "--tasks", "evals/fixtures/tasks.yaml", "--out", str(RESULTS)],
        cwd=ROOT,
        text=True,
        capture_output=True,
        timeout=30,
        check=True,
    )
    rows = list(csv.DictReader(RESULTS.open()))
    by_mode = {}
    for row in rows:
        by_mode.setdefault(row["mode"], []).append(float(row["score"]))
    baseline = sum(by_mode["baseline"]) / len(by_mode["baseline"])
    loop_skill = sum(by_mode["loop_skill"]) / len(by_mode["loop_skill"])
    assert loop_skill > baseline
