from pathlib import Path
import re
import yaml

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "autonomous-ai-agents" / "loop-engineering" / "SKILL.md"
PRIVATE_PATTERNS = [
    "/" + "Users" + "/",
    "fatty" + "claw",
    "Alex " + "Covo",
    "alex" + "covo",
    "fil" + "ippo",
    "Total Recall " + "home",
    "TELE" + "GRAM_",
    "HERMES_" + "SESSION",
    r"api[_-]?key",
    r"token\s*[:=]",
    r"secret\s*[:=]",
]


def test_skill_package_shape_exists():
    required = [
        SKILL,
        ROOT / "skills/autonomous-ai-agents/loop-engineering/templates/loop-spec.yaml",
        ROOT / "skills/autonomous-ai-agents/loop-engineering/templates/loop-run-report.md",
        ROOT / "skills/autonomous-ai-agents/loop-engineering/references/hermes-loop-patterns.md",
        ROOT / "skills/autonomous-ai-agents/loop-engineering/references/public-loop-skill-packaging.md",
        ROOT / "evals/harness/run_eval.py",
        ROOT / "evals/fixtures/tasks.yaml",
        ROOT / "README.md",
    ]
    missing = [str(path.relative_to(ROOT)) for path in required if not path.exists()]
    assert not missing, "Missing package files: " + ", ".join(missing)


def test_skill_frontmatter_is_valid_and_public_facing():
    content = SKILL.read_text()
    assert content.startswith("---\n")
    match = re.search(r"\n---\s*\n", content[4:])
    assert match, "SKILL.md must close YAML frontmatter"
    end = match.start() + 4
    frontmatter = yaml.safe_load(content[4:end])
    assert frontmatter["name"] == "loop-engineering"
    assert frontmatter["description"].startswith("Use when ")
    assert len(frontmatter["description"]) <= 1024
    assert frontmatter.get("license") == "MIT"
    assert "## Verification Checklist" in content


def test_public_files_are_scrubbed_of_private_context():
    public_files = [p for p in ROOT.rglob("*") if p.is_file() and ".git" not in p.parts and ".venv" not in p.parts]
    checked = []
    for path in public_files:
        if path.suffix.lower() not in {".md", ".yaml", ".yml", ".py", ".json", ".csv", ".txt"}:
            continue
        text = path.read_text(errors="ignore")
        checked.append(path.relative_to(ROOT).as_posix())
        for pattern in PRIVATE_PATTERNS:
            assert not re.search(pattern, text, re.I), f"Private pattern {pattern!r} found in {path.relative_to(ROOT)}"
    assert checked


def test_loop_spec_template_has_control_fields():
    spec = yaml.safe_load((ROOT / "skills/autonomous-ai-agents/loop-engineering/templates/loop-spec.yaml").read_text())
    for key in ["trigger", "goal", "scope", "observe", "act", "verify", "retry_policy", "stall_detection", "human_gate", "abort_conditions", "audit"]:
        assert key in spec
    assert spec["retry_policy"]["max_revision_attempts"] <= 3
    assert spec["stall_detection"]["repeated_identical_tool_result_limit"] <= 2
