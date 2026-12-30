# llm-eval-gate

**Enterprise-grade, cost-aware CI/CD quality gate for non-deterministic GenAI & RAG systems.**

Traditional unit tests break on LLM outputs because exact string matching (`assert output == expected`) fails against valid phrasing variations and misses silent failures like hallucinations, tone drift, and PII leakage. `llm-eval-gate` replaces brittle assertions with a **tiered, threshold-based release gate** designed for production engineering teams.

## Architecture Overview

1. **Tier 1 — Deterministic Fast-Fail (`evaluators/deterministic.py`)**
   * Zero LLM cost, millisecond execution.
   * Enforces **PII leakage rules** (emails, phone numbers, IDs, API keys), **token budgets**, and **p95 latency bounds**.
2. **Tier 2 — Probabilistic LLM-as-a-Judge (`evaluators/llm_judge.py`)**
   * Scores valid responses from `0.0` to `1.0` on **Faithfulness**, **Relevance**, and **Toxicity**.
3. **Tier 3 — Risk-Based Release Gate (`gates/release_gate.py`)**
   * Compares aggregate run metrics against versioned policy thresholds (`config.yaml`).

## Quick Start

```bash
pip install -r requirements.txt
pytest
```
