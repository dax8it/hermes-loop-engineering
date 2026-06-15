#!/usr/bin/env python3
"""Small public eval harness for Hermes loop-engineering fixtures.

The default fixture is synthetic: it proves the metrics and reporting pipeline.
For real benchmarks, replace fixture values with measured run logs from identical
baseline and loop-skill sessions.
"""

from __future__ import annotations

import argparse
import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml


@dataclass
class EvalRow:
    task_id: str
    task_type: str
    mode: str
    verified_success: bool
    clean_stop: bool
    token_estimate: int
    tool_calls: int
    retries: int
    non_progress_events: int
    human_rework_score: int

    @property
    def score(self) -> float:
        score = 0.0
        score += 100 if self.verified_success else 0
        score += 20 if self.clean_stop else -20
        score -= self.non_progress_events * 12
        score -= self.retries * 4
        score -= self.human_rework_score * 8
        score -= self.tool_calls * 0.5
        score -= self.token_estimate / 1000.0
        return round(score, 2)

    def as_csv_row(self) -> dict[str, Any]:
        return {
            "task_id": self.task_id,
            "task_type": self.task_type,
            "mode": self.mode,
            "verified_success": str(self.verified_success).lower(),
            "clean_stop": str(self.clean_stop).lower(),
            "token_estimate": self.token_estimate,
            "tool_calls": self.tool_calls,
            "retries": self.retries,
            "non_progress_events": self.non_progress_events,
            "human_rework_score": self.human_rework_score,
            "score": self.score,
        }


def load_rows(path: Path) -> list[EvalRow]:
    data = yaml.safe_load(path.read_text())
    rows: list[EvalRow] = []
    for task in data.get("tasks", []):
        for mode in ("baseline", "loop_skill"):
            values = task[mode]
            rows.append(
                EvalRow(
                    task_id=task["task_id"],
                    task_type=task["task_type"],
                    mode=mode,
                    verified_success=bool(values["verified_success"]),
                    clean_stop=bool(values["clean_stop"]),
                    token_estimate=int(values["token_estimate"]),
                    tool_calls=int(values["tool_calls"]),
                    retries=int(values["retries"]),
                    non_progress_events=int(values["non_progress_events"]),
                    human_rework_score=int(values["human_rework_score"]),
                )
            )
    return rows


def write_csv(rows: list[EvalRow], out: Path) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = list(rows[0].as_csv_row().keys())
    with out.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow(row.as_csv_row())


def summarize(rows: list[EvalRow]) -> str:
    modes = sorted({row.mode for row in rows})
    lines = ["# Loop Engineering Eval Summary", "", "Fixture status: synthetic smoke data; not a real model-performance claim.", ""]
    for mode in modes:
        subset = [row for row in rows if row.mode == mode]
        verified = sum(row.verified_success for row in subset)
        clean = sum(row.clean_stop for row in subset)
        avg_score = sum(row.score for row in subset) / len(subset)
        avg_tokens = sum(row.token_estimate for row in subset) / len(subset)
        non_progress = sum(row.non_progress_events for row in subset)
        lines.extend([
            f"## {mode}",
            "",
            f"- verified success: {verified}/{len(subset)}",
            f"- clean stop: {clean}/{len(subset)}",
            f"- average score: {avg_score:.2f}",
            f"- average token estimate: {avg_tokens:.0f}",
            f"- non-progress events: {non_progress}",
            "",
        ])
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--tasks", default="evals/fixtures/tasks.yaml")
    parser.add_argument("--out", default="evals/results/latest_smoke.csv")
    parser.add_argument("--summary", default="")
    args = parser.parse_args()

    rows = load_rows(Path(args.tasks))
    if not rows:
        raise SystemExit("no rows loaded")
    write_csv(rows, Path(args.out))
    summary = summarize(rows)
    if args.summary:
        Path(args.summary).parent.mkdir(parents=True, exist_ok=True)
        Path(args.summary).write_text(summary)
    print(summary)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
