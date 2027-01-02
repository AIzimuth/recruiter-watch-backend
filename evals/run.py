"""Compare analyzers on the labelled resumes.

python -m evals.run rules ollama:llama3.1:8b     free
python -m evals.run claude                       paid, needs ANTHROPIC_API_KEY
"""
import json
import statistics
import sys
import time
from datetime import date
from pathlib import Path

import httpx

from analysis import PROMPT, Analysis, analyze_with_claude, analyze_with_rules, canonical, parse_analysis

DATASET = Path(__file__).with_name("dataset.json")
RESULTS = Path(__file__).parent.parent / "web" / "src" / "eval-results.json"


def analyze_with_ollama(model: str, text: str) -> Analysis:
    response = httpx.post("http://127.0.0.1:11434/api/generate", timeout=120, json={
        "model": model, "prompt": PROMPT.format(text=text), "stream": False,
        "format": Analysis.model_json_schema(), "options": {"temperature": 0, "seed": 1, "num_predict": 500},
    })
    response.raise_for_status()
    return parse_analysis(response.json()["response"])


def run(name: str, cases: list[dict]) -> dict:
    def analyze(text: str) -> Analysis:
        if name == "rules":
            return analyze_with_rules(text)
        if name == "claude":
            return analyze_with_claude(text)
        return analyze_with_ollama(name.removeprefix("ollama:"), text)

    outcomes = []
    for case in cases:
        expected = {canonical(s) for s in case["skills"]}
        labels = {s.lower(): s for s in expected}
        started = time.perf_counter()
        try:
            result = analyze(case["text"])
            got, level, failed = {labels.get(canonical(s).lower(), canonical(s)) for s in result.skills}, result.level, False
        except (ValueError, httpx.HTTPError) as error:
            # A broken answer counts as finding nothing, it is not dropped from the score
            print(f"{case['id']}: {error}", file=sys.stderr)
            got, level, failed = set(), None, True
        outcomes.append({
            "id": case["id"], "split": case["split"], "hits": len(got & expected),
            "extra": sorted(got - expected), "missed": sorted(expected - got),
            "level": level, "expected_level": case["level"],
            "failed": failed, "ms": (time.perf_counter() - started) * 1000,
        })
    return {
        "name": name, "date": date.today().isoformat(),
        **{split: score([o for o in outcomes if o["split"] == split]) for split in ("holdout", "dev")},
        "median_ms": round(statistics.median(o["ms"] for o in outcomes), 1),
        "errors": [
            {k: o[k] for k in ("id", "split", "extra", "missed", "level", "expected_level")}
            for o in outcomes if o["extra"] or o["missed"] or o["level"] != o["expected_level"]
        ],
    }


def score(outcomes: list[dict]) -> dict:
    tp = sum(o["hits"] for o in outcomes)
    fp = sum(len(o["extra"]) for o in outcomes)
    fn = sum(len(o["missed"]) for o in outcomes)
    return {
        "resumes": len(outcomes),
        "precision": round(tp / (tp + fp), 3) if tp else 0,
        "recall": round(tp / (tp + fn), 3) if tp else 0,
        "f1": round(2 * tp / (2 * tp + fp + fn), 3) if tp else 0,
        "level_accuracy": round(sum(o["level"] == o["expected_level"] for o in outcomes) / len(outcomes), 3),
        "failures": sum(o["failed"] for o in outcomes),
    }


if __name__ == "__main__":
    cases = json.loads(DATASET.read_text())
    saved = json.loads(RESULTS.read_text())["runs"] if RESULTS.exists() else []
    for name in sys.argv[1:] or ["rules"]:
        result = run(name, cases)
        print({k: v for k, v in result.items() if k != "errors"})
        saved = [r for r in saved if r["name"] != name] + [result]
    RESULTS.parent.mkdir(parents=True, exist_ok=True)
    RESULTS.write_text(json.dumps({"runs": saved}, indent=2) + "\n")
