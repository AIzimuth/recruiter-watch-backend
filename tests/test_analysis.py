import json
from pathlib import Path

import pytest

from analysis import analyze_with_rules, find_skills, parse_analysis
from evals.build_dataset import CASES, HOLDOUT
from evals.run import run, score


@pytest.mark.parametrize("text,skills", [
    ("Java services", ["Java"]),
    ("JavaScript pages", ["JavaScript"]),
    ("I go to work and express ideas", []),
    ("Go and Express services", ["Go", "Express"]),
    ("SQL Server", ["SQL Server"]),
    ("Wrote React. I have not worked with AWS.", ["React"]),
    ("golang, Golang", ["Go"]),
])
def test_find_skills(text, skills):
    assert analyze_with_rules(text).skills == skills


def test_mentions_point_at_the_text():
    text = "Résumé 🙂\nBuilt with NodeJS and React.js."
    assert [text[m.start:m.end] for m in find_skills(text)] == ["NodeJS", "React.js"]


def test_parse_analysis():
    assert parse_analysis('Sure:\n```json\n{"level": "Senior", "skills": ["Go"]}\n```').skills == ["Go"]
    for broken in ("no json", '{"level": "Wizard", "skills": []}', "{broken}"):
        with pytest.raises(ValueError):
            parse_analysis(broken)


def test_score_counts_missed_and_extra():
    outcome = {"hits": 1, "extra": ["a"], "missed": ["b", "c"], "level": "Junior", "expected_level": "Senior", "failed": False}
    result = score([outcome])
    assert (result["precision"], result["recall"], result["level_accuracy"]) == (0.5, 0.333, 0)


def test_dataset_matches_its_source():
    data = json.loads((Path(__file__).parent.parent / "evals" / "dataset.json").read_text())
    assert [(c["id"], c["text"]) for c in data] == [(i, t) for i, _, _, t in CASES + HOLDOUT]


def test_rules_quality_does_not_drop():
    """Published numbers: update eval-results.json if the rules change on purpose."""
    root = Path(__file__).parent.parent
    published = next(r for r in json.loads((root / "web/src/eval-results.json").read_text())["runs"] if r["name"] == "rules")
    actual = run("rules", json.loads((root / "evals/dataset.json").read_text()))
    assert (actual["holdout"], actual["dev"]) == (published["holdout"], published["dev"])
