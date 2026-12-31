# Architecture Decision Record: `llm-eval-gate`

- **Status:** Accepted (v1.0)
- **Date:** December 2026
- **Owner:** Kishore Kanna Suresh

## 1. Context

Traditional unit tests assert exact string matches (`assert output == expected`). For LLM applications, outputs are non-deterministic—two valid answers can use completely different wording, while a single hallucinated policy detail can slip past brittle keyword checks.

We need an automated, CI/CD-friendly release gate that blocks unsafe, inaccurate, or overly expensive LLM outputs before they reach production.

## 2. Decision

Implement a **3-tier hybrid evaluation gate** executed via a single CLI (`run_eval.py`) and integrated into GitHub Actions:

| Tier | Component | Checks | Cost & Speed |
| :--- | :--- | :--- | :--- |
| **Tier 1** | `evaluators/deterministic.py` | PII regex scan, token budget, latency ceiling | Zero cost, milliseconds |
| **Tier 2** | `evaluators/llm_judge.py` | Faithfulness, relevance, toxicity (0.0–1.0) | Free in `mock` mode; API call in `live` mode |
| **Tier 3** | `gates/release_gate.py` | Threshold enforcement from `config.yaml` | Zero cost, exit code `0` (PASS) or `1` (FAIL) |

## 3. Key Trade-offs

### Dual Execution Modes (`mock` vs. `live`)

- **`--mode mock` (CI default):** Reads curated `expected_checks` from the dataset. This validates gate logic, threshold enforcement, and Markdown reporting on every pull request with zero API cost and no secret exposure.
- **`--mode live` (Local pre-release):** Calls Gemini (`gemini-3.5-flash-lite` by default) with `temperature=0.0` and structured JSON output (`response_mime_type="application/json"`) to score real model responses.

### Security & Secret Handling

- `GEMINI_API_KEY` is kept strictly in a local `.env` file (excluded via `.gitignore`) or terminal environment variables.
- GitHub Actions uses standard `pull_request` and `push` triggers (avoiding `pull_request_target`) so external forks cannot access repository secrets.

### Fast-Fail Deterministic First

- Running deterministic PII, token, and latency checks before LLM-as-a-Judge evaluation catches hard policy violations immediately and avoids spending tokens judging already-disqualified responses.

## 4. Consequences

- **Positive:** Safe, zero-cost CI runs on every push/PR; clear pass/fail policy reports rendered directly in `$GITHUB_STEP_SUMMARY`; modular structure makes adding new evaluators straightforward.
- **Negative / Future Work:** Live evaluations depend on external API availability and rate limits; adding a passing golden dataset (`datasets/golden_pass.jsonl`) alongside `golden_v1.jsonl` is recommended to verify both green and red release paths.