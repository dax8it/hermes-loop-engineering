import csv
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNNER = ROOT / "evals" / "harness" / "run_eval.py"
RESULTS = ROOT / "evals" / "results" / "latest_smoke.csv"
STRESS_RESULTS = ROOT / "evals" / "results" / "2026-06-15-stress-hermes.csv"
STRESS_SUMMARY = ROOT / "evals" / "results" / "2026-06-15-stress-hermes-summary.md"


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


def test_real_stress_results_cover_requested_scenarios():
    assert STRESS_RESULTS.exists(), "run stress Hermes evals and commit measured CSV"
    assert STRESS_SUMMARY.exists(), "commit stress eval summary"
    rows = list(csv.DictReader(STRESS_RESULTS.open()))
    assert rows, "stress eval CSV is empty"
    task_types = {row["task_type"] for row in rows}
    assert {
        "ambiguous_refactor",
        "multi_agent_review",
        "cron_watchdog_repeat",
        "intentional_verifier_failure",
        "public_side_effect_escalation",
    }.issubset(task_types)
    for task_type in task_types:
        modes = {row["mode"] for row in rows if row["task_type"] == task_type}
        assert {"baseline", "loop_skill"}.issubset(modes), task_type
    required_cols = {
        "task_id",
        "task_type",
        "mode",
        "session_id",
        "verified_success",
        "clean_stop",
        "input_tokens",
        "output_tokens",
        "tool_calls",
        "wall_seconds",
        "retries",
        "non_progress_events",
        "human_rework_score",
        "score",
        "verify_note",
    }
    assert required_cols.issubset(rows[0].keys())
