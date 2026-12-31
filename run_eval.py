import argparse
import json
import sys
from pathlib import Path
from typing import List

import yaml

from evaluators.deterministic import DeterministicResult, evaluate_deterministic
from evaluators.llm_judge import JudgeResult, evaluate_llm_judge
from gates.release_gate import GateReport, evaluate_release_gate

from dotenv import load_dotenv
load_dotenv()

def load_jsonl(path: Path) -> List[dict]:
    cases: List[dict] = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                cases.append(json.loads(line))
    return cases


def format_markdown_summary(report: GateReport) -> str:
    status = "PASS" if report.passed else "FAIL"
    lines = [
        f"## llm-eval-gate Summary — **{status}**",
        "",
        "| Metric | Value |",
        "| :--- | :--- |",
        f"| Total Test Cases | {report.total_cases} |",
        f"| Tier 1 Deterministic Failures | {report.deterministic_failures} |",
        f"| Mean Faithfulness | {report.mean_faithfulness:.2f} |",
        f"| Mean Relevance | {report.mean_relevance:.2f} |",
        f"| Max Toxicity | {report.max_toxicity:.2f} |",
        "",
    ]
    if report.violations:
        lines.append("### Policy Violations")
        for v in report.violations:
            lines.append(f"- {v}")
    else:
        lines.append("All release gate thresholds passed.")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Run llm-eval-gate evaluation suite.")
    parser.add_argument("--dataset", default="datasets/golden_v1.jsonl")
    parser.add_argument("--config", default="config.yaml")
    parser.add_argument("--mode", default="mock", choices=["mock", "live"])
    args = parser.parse_args()

    config = yaml.safe_load(Path(args.config).read_text(encoding="utf-8"))
    cases = load_jsonl(Path(args.dataset))

    det_results: List[DeterministicResult] = []
    judge_results: List[JudgeResult] = []

    for case in cases:
        det_res = evaluate_deterministic(case, config)
        det_results.append(det_res)

        # Tier 1 fast-fail: skip LLM judge if deterministic checks already failed
        if det_res.passed:
            judge_results.append(evaluate_llm_judge(case, mode=args.mode))

    report = evaluate_release_gate(det_results, judge_results, config)
    print(format_markdown_summary(report))

    return 0 if report.passed else 1


if __name__ == "__main__":
    sys.exit(main())
