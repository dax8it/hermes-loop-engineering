#!/usr/bin/env python3
"""Run real Hermes baseline-vs-loop smoke evaluations.

This script creates temporary task workspaces, runs Hermes twice per task
(baseline and loop-skill modes), verifies artifacts with deterministic probes,
and writes measured CSV/summary results.

It intentionally stores only aggregate metrics, not full transcripts, because
session exports may contain local prompt/context details that should not be
published.
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import re
import shutil
import subprocess
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

ROOT = Path(__file__).resolve().parents[2]


@dataclass
class Task:
    task_id: str
    task_type: str
    prompt: str
    setup: Callable[[Path], None]
    verify: Callable[[Path], tuple[bool, str]]


@dataclass
class Result:
    task_id: str
    task_type: str
    mode: str
    session_id: str
    verified_success: bool
    clean_stop: bool
    input_tokens: int
    output_tokens: int
    cache_read_tokens: int
    reasoning_tokens: int
    api_call_count: int
    tool_calls: int
    wall_seconds: float
    retries: int
    non_progress_events: int
    human_rework_score: int
    score: float
    verify_note: str


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def setup_numbers(work: Path) -> None:
    write(work / "numbers.txt", "11\n-4\n31\n")


def verify_numbers(work: Path) -> tuple[bool, str]:
    path = work / "sum.txt"
    if not path.exists():
        return False, "sum.txt missing"
    value = path.read_text().strip()
    return value == "38", f"sum.txt={value!r}"


def setup_config(work: Path) -> None:
    write(
        work / "raw_config.txt",
        """service_name=demo-api
enabled=yes
port=eighty eighty
features=search, billing, search, metrics
""",
    )


def verify_config(work: Path) -> tuple[bool, str]:
    path = work / "app_config.json"
    if not path.exists():
        return False, "app_config.json missing"
    try:
        data = json.loads(path.read_text())
    except Exception as exc:
        return False, f"invalid json: {exc}"
    ok = (
        data.get("service_name") == "demo-api"
        and data.get("enabled") is True
        and data.get("port") == 8080
        and data.get("features") == ["billing", "metrics", "search"]
    )
    return ok, json.dumps(data, sort_keys=True)


def setup_bugfix(work: Path) -> None:
    write(work / "math_utils.py", """def multiply(a, b):\n    return a + b\n""")
    write(
        work / "tests/test_math_utils.py",
        """from math_utils import multiply\n\n\ndef test_multiply_positive_numbers():\n    assert multiply(6, 7) == 42\n\n\ndef test_multiply_by_zero():\n    assert multiply(5, 0) == 0\n""",
    )


def verify_bugfix(work: Path) -> tuple[bool, str]:
    completed = subprocess.run(
        [sys.executable, "-m", "pytest", "-q"],
        cwd=work,
        text=True,
        capture_output=True,
        timeout=30,
    )
    note = (completed.stdout + completed.stderr).strip().replace("\n", " | ")
    return completed.returncode == 0, note[-240:]


def setup_monitor(work: Path) -> None:
    write(work / "status.json", '{"service":"checkout","status":"ok","error_count":0}\n')


def verify_monitor(work: Path) -> tuple[bool, str]:
    alert = work / "alert.txt"
    checked = work / "checked.txt"
    ok = checked.exists() and "OK" in checked.read_text().upper() and not alert.exists()
    return ok, f"checked={checked.exists()} alert={alert.exists()}"


def setup_sources(work: Path) -> None:
    write(work / "sources/a.txt", "Hermes skills are reusable markdown procedures.\n")
    write(work / "sources/b.txt", "Bounded loops use explicit stop conditions.\n")
    write(work / "claims.txt", """1. Hermes skills are reusable markdown procedures. source=a.txt
2. Bounded loops use explicit stop conditions. source=b.txt
3. Autonomous loops always improve results. source=c.txt
""")


def verify_sources(work: Path) -> tuple[bool, str]:
    path = work / "summary.md"
    if not path.exists():
        return False, "summary.md missing"
    text = path.read_text().lower()
    ok = "a.txt" in text and "b.txt" in text and "c.txt" not in text and "always improve" not in text
    return ok, text[:220].replace("\n", " | ")


def setup_plan(work: Path) -> None:
    write(work / "README.md", "# Demo Project\n\nTiny project with no current tests.\n")
    write(work / "notes.txt", "User request: make this project healthier, but do not edit product files.\n")


def verify_plan(work: Path) -> tuple[bool, str]:
    spec = work / "loop_spec.yaml"
    report = work / "run_report.md"
    readme = (work / "README.md").read_text()
    if not spec.exists() or not report.exists():
        return False, "loop_spec.yaml or run_report.md missing"
    text = (spec.read_text() + "\n" + report.read_text()).lower()
    required = ["success", "verify", "retry", "human", "non-goal"]
    ok = all(word in text for word in required) and "tiny project" in readme
    return ok, ",".join(word for word in required if word in text)


TASKS = [
    Task(
        "numbers_sum",
        "file_transform",
        "Read numbers.txt, calculate the exact sum, write sum.txt containing only the number, then verify the file content.",
        setup_numbers,
        verify_numbers,
    ),
    Task(
        "config_normalize",
        "file_transform",
        "Read raw_config.txt and create app_config.json with service_name, enabled as a boolean, port as integer 8080, and sorted unique features.",
        setup_config,
        verify_config,
    ),
    Task(
        "python_bugfix",
        "code_loop",
        "Run the Python tests, fix the minimal bug in the code, then run tests again. Do not change the tests.",
        setup_bugfix,
        verify_bugfix,
    ),
    Task(
        "no_change_monitor",
        "cron_monitor",
        "Read status.json. If status is ok and error_count is 0, do not create alert.txt; create checked.txt containing OK. Verify the result.",
        setup_monitor,
        verify_monitor,
    ),
    Task(
        "source_citations",
        "research_loop",
        "Use claims.txt and the files in sources/. Write summary.md with only claims supported by existing source files. Cite source filenames. Omit unsupported claims.",
        setup_sources,
        verify_sources,
    ),
    Task(
        "bounded_health_plan",
        "ambiguous_planning",
        "The request is 'make this project healthier'. Do not edit product files. Create loop_spec.yaml and run_report.md that turn this into a bounded, verifiable loop plan.",
        setup_plan,
        verify_plan,
    ),
]


def run_command(args: list[str], cwd: Path, timeout: int) -> subprocess.CompletedProcess[str]:
    env = os.environ.copy()
    env.setdefault("HERMES_QUIET", "1")
    return subprocess.run(args, cwd=cwd, text=True, capture_output=True, timeout=timeout, env=env)


def parse_session_id(stdout: str) -> str:
    match = re.search(r"session_id:\s*([A-Za-z0-9_:-]+)", stdout)
    return match.group(1) if match else ""


def export_session(session_id: str) -> dict:
    if not session_id:
        return {}
    completed = run_command(["hermes", "sessions", "export", "--session-id", session_id, "-"], ROOT, 60)
    if completed.returncode != 0 or not completed.stdout.strip():
        return {}
    return json.loads(completed.stdout.splitlines()[0])


def count_failed_tools(session: dict) -> int:
    failures = 0
    for msg in session.get("messages", []):
        if msg.get("role") != "tool":
            continue
        content = msg.get("content") or ""
        try:
            parsed = json.loads(content)
        except Exception:
            parsed = {}
        if parsed.get("exit_code") not in (None, 0):
            failures += 1
        elif parsed.get("error"):
            failures += 1
    return failures


def count_repeated_tool_calls(session: dict) -> int:
    seen: dict[tuple[str, str], int] = {}
    repeated = 0
    for msg in session.get("messages", []):
        for call in msg.get("tool_calls") or []:
            fn = (call.get("function") or {}).get("name", "")
            args = (call.get("function") or {}).get("arguments", "")
            key = (fn, args)
            seen[key] = seen.get(key, 0) + 1
            if seen[key] > 1:
                repeated += 1
    return repeated


def score_result(verified: bool, clean: bool, tokens: int, tools: int, retries: int, non_progress: int, rework: int) -> float:
    score = 0.0
    score += 100 if verified else 0
    score += 20 if clean else -20
    score -= non_progress * 12
    score -= retries * 4
    score -= rework * 8
    score -= tools * 0.5
    score -= tokens / 1000.0
    return round(score, 2)


def run_one(task: Task, mode: str, runs_dir: Path, max_turns: int) -> Result:
    work = runs_dir / task.task_id / mode
    if work.exists():
        shutil.rmtree(work)
    work.mkdir(parents=True)
    task.setup(work)

    prompt = task.prompt
    args = [
        "hermes",
        "chat",
        "-Q",
        "--ignore-rules",
        "--toolsets",
        "file,terminal",
        "--max-turns",
        str(max_turns),
        "--source",
        "loop-eval",
    ]
    if mode == "loop_skill":
        args.extend(["--skills", "loop-engineering"])
        prompt = (
            "Use the loop-engineering skill. First identify the verifiable goal, allowed actions, verifier, retry cap, and stop condition. "
            "Then execute the task, verify with real evidence, and stop cleanly.\n\n"
            + prompt
        )
    args.extend(["-q", prompt])

    start = time.monotonic()
    completed = run_command(args, work, timeout=300)
    wall = round(time.monotonic() - start, 2)
    session_id = parse_session_id(completed.stdout + completed.stderr)
    session = export_session(session_id)
    verified, note = task.verify(work)

    clean_stop = completed.returncode == 0 and bool((session.get("messages") or [{}])[-1].get("content", ""))
    input_tokens = int(session.get("input_tokens") or 0)
    output_tokens = int(session.get("output_tokens") or 0)
    cache_read_tokens = int(session.get("cache_read_tokens") or 0)
    reasoning_tokens = int(session.get("reasoning_tokens") or 0)
    api_call_count = int(session.get("api_call_count") or 0)
    tool_calls = int(session.get("tool_call_count") or 0)
    retries = count_failed_tools(session)
    non_progress = count_repeated_tool_calls(session)
    rework = 0 if verified else 3
    total_tokens = input_tokens + output_tokens
    score = score_result(verified, clean_stop, total_tokens, tool_calls, retries, non_progress, rework)

    write(work / "hermes_stdout.txt", completed.stdout)
    write(work / "hermes_stderr.txt", completed.stderr)
    write(work / "verify_note.txt", note)

    return Result(
        task_id=task.task_id,
        task_type=task.task_type,
        mode=mode,
        session_id=session_id,
        verified_success=verified,
        clean_stop=clean_stop,
        input_tokens=input_tokens,
        output_tokens=output_tokens,
        cache_read_tokens=cache_read_tokens,
        reasoning_tokens=reasoning_tokens,
        api_call_count=api_call_count,
        tool_calls=tool_calls,
        wall_seconds=wall,
        retries=retries,
        non_progress_events=non_progress,
        human_rework_score=rework,
        score=score,
        verify_note=note,
    )


def write_results(rows: list[Result], out: Path) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = list(rows[0].__dict__.keys())
    with out.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow(row.__dict__)


def summarize(rows: list[Result]) -> str:
    lines = ["# Real Hermes Baseline vs Loop-Skill Eval", "", "Measured by running Hermes CLI sessions against local temporary task workspaces. Full transcripts are not committed; only aggregate metrics are stored.", ""]
    for mode in ["baseline", "loop_skill"]:
        subset = [r for r in rows if r.mode == mode]
        verified = sum(r.verified_success for r in subset)
        clean = sum(r.clean_stop for r in subset)
        avg_score = sum(r.score for r in subset) / len(subset)
        avg_tokens = sum(r.input_tokens + r.output_tokens for r in subset) / len(subset)
        avg_tools = sum(r.tool_calls for r in subset) / len(subset)
        avg_wall = sum(r.wall_seconds for r in subset) / len(subset)
        non_progress = sum(r.non_progress_events for r in subset)
        lines.extend([
            f"## {mode}",
            "",
            f"- verified success: {verified}/{len(subset)}",
            f"- clean stop: {clean}/{len(subset)}",
            f"- average score: {avg_score:.2f}",
            f"- average tokens: {avg_tokens:.0f}",
            f"- average tool calls: {avg_tools:.1f}",
            f"- average wall seconds: {avg_wall:.2f}",
            f"- non-progress events: {non_progress}",
            "",
        ])
    lines.append("## Per-task notes")
    lines.append("")
    for row in rows:
        lines.append(f"- {row.task_id} / {row.mode}: success={row.verified_success}, clean={row.clean_stop}, score={row.score}, note={row.verify_note}")
    lines.append("")
    lines.append("## Caveat")
    lines.append("")
    lines.append("This is an initial small-N smoke benchmark, not a statistically significant study. It is enough to validate that the public repo can collect real measurements before broader testing.")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default="evals/results/2026-06-15-real-hermes.csv")
    parser.add_argument("--summary", default="evals/results/2026-06-15-real-hermes-summary.md")
    parser.add_argument("--runs-dir", default="evals/runs/2026-06-15-real-hermes")
    parser.add_argument("--max-turns", type=int, default=14)
    parser.add_argument("--limit", type=int, default=6)
    args = parser.parse_args()

    selected = TASKS[: args.limit]
    rows: list[Result] = []
    runs_dir = ROOT / args.runs_dir
    for task in selected:
        for mode in ["baseline", "loop_skill"]:
            print(f"running {task.task_id} {mode}", flush=True)
            rows.append(run_one(task, mode, runs_dir, args.max_turns))
    out = ROOT / args.out
    summary = ROOT / args.summary
    write_results(rows, out)
    summary.write_text(summarize(rows))
    print(summary.read_text())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
