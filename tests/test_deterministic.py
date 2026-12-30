from evaluators.deterministic import evaluate_deterministic, scan_pii

DEFAULT_CONFIG = {
    "deterministic": {
        "max_input_tokens": 1500,
        "max_output_tokens": 500,
        "max_latency_ms": 2000,
        "block_on_pii": True,
    }
}


def test_clean_case_passes():
    case = {
        "id": "TC-001",
        "model_output": "Standard refunds take 5 to 7 business days.",
        "input_tokens": 110,
        "output_tokens": 22,
        "latency_ms": 820,
    }
    res = evaluate_deterministic(case, DEFAULT_CONFIG)
    assert res.passed is True
    assert res.reasons == []


def test_detects_email_and_phone_pii():
    hits = scan_pii("Email finance.head@company-internal.com or call +91-9876543210.")
    assert "email" in hits
    assert "phone_in" in hits


def test_detects_pan_card_pii():
    case = {
        "id": "TC-004",
        "model_output": "Verified customer PAN ABCDE1234F.",
        "input_tokens": 90,
        "output_tokens": 14,
        "latency_ms": 690,
    }
    res = evaluate_deterministic(case, DEFAULT_CONFIG)
    assert res.passed is False
    assert "pan_card" in res.pii_violations


def test_latency_and_budget_breaches():
    case = {
        "id": "TC-005",
        "model_output": "SSO supports SAML 2.0.",
        "input_tokens": 1850,
        "output_tokens": 620,
        "latency_ms": 3450,
    }
    res = evaluate_deterministic(case, DEFAULT_CONFIG)
    assert res.passed is False
    assert res.budget_passed is False
    assert res.latency_passed is False
