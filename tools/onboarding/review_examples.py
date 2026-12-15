"""Synthetic evaluation and business-value exercises. No provider calls."""

from fractions import Fraction


def profile_passes(matched, total, critical, threshold):
    return Fraction(matched, total) >= threshold and critical == 0


def profile_review(onboarding_results):
    cases = {
        "PROF-DATA": ("reconciliation/rerun", 100, 100, 0),
        "PROF-GEN": ("labeled output rubric", 45, 50, 0),
        "PROF-RAG": ("grounded source and fallback", onboarding_results["TEST-001"], 20,
                     1 - onboarding_results["TEST-003"]),
        "PROF-ACTION": ("authorized fixture and retry", 10, 10, 0),
        "PROF-SENSITIVE": ("redaction snapshot", 10, 10, 0),
        "PROF-EXPOSURE": ("primary journey snapshot", 19, 20, 0),
    }
    thresholds = [Fraction(1), Fraction(9, 10), Fraction(9, 10), Fraction(1), Fraction(1), Fraction(9, 10)]
    output = {}
    for (profile, (scenario, matched, total, critical)), threshold in zip(cases.items(), thresholds):
        passed = profile_passes(matched, total, critical, threshold)
        critical_failure = profile_passes(matched, total, 1, threshold)
        less_coverage = profile_passes(0, total, 0, threshold)
        assert passed and not critical_failure and not less_coverage, profile
        output[profile] = {
            "mode": "synthetic", "scenario": scenario, "matched": matched, "total": total,
            "minimum_ratio": float(threshold), "critical_failures": critical,
            "verdict": "Pass", "critical_case": "Fail", "below_threshold_case": "Fail",
            "source": "local executed fixture" if profile == "PROF-RAG" else "rule exercise on synthetic snapshot",
        }
    assert onboarding_results["TEST-002"] == 5
    output["PROF-RAG"]["fallback"] = {"matched": 5, "total": 5}
    return output


def value_metrics(baseline_minutes, assisted_minutes, *, eligible, adoption, value_per_hour, realization, cost):
    if cost < 0 or not 0 <= adoption <= 1 or not 0 <= realization <= 1:
        raise ValueError("invalid cost, adoption or realization")
    if min(eligible, baseline_minutes, assisted_minutes, value_per_hour) < 0:
        raise ValueError("time, volume and unit value must be non-negative")
    capacity_hours = Fraction(eligible) * adoption * (baseline_minutes - assisted_minutes) / 60
    benefits = capacity_hours * value_per_hour * realization
    return {"hours": float(capacity_hours), "benefits": float(benefits), "cost": cost,
            "net": float(benefits - cost), "roi": float((benefits - cost) / cost) if cost else None}


def value_recommendation(metrics, *, scope, value_verified, controls, operations_ready):
    if controls == "Fail":
        return "No-Go"
    if controls != "Pass" or not operations_ready:
        return "Hold"
    if scope == "pilot":
        return "Go limited pilot"
    if not value_verified or metrics["roi"] is None:
        return "Hold"
    return "Go rollout" if metrics["assisted_minutes"] <= 5 and metrics["roi"] >= 0.20 else "No-Go"


def value_review():
    assumptions = {"eligible": 600, "adoption": Fraction(3, 5), "value_per_hour": 100000,
                   "realization": Fraction(3, 4), "cost": 1200000}
    cases = [
        ("base-unmeasured-rollout", 4, "rollout", False, "Pass", True, "Hold"),
        ("base-limited-pilot", 4, "pilot", False, "Pass", True, "Go limited pilot"),
        ("measured-base-rollout", 4, "rollout", True, "Pass", True, "Go rollout"),
        ("measured-downside", 6, "rollout", True, "Pass", True, "No-Go"),
        ("upside-with-control-failure", 3, "rollout", True, "Fail", True, "No-Go"),
        ("pilot-missing-operations", 4, "pilot", False, "Pass", False, "Hold"),
        ("pilot-missing-control-evidence", 4, "pilot", False, "Not run", True, "Hold"),
    ]
    results = {}
    for name, assisted, scope, measured, controls, ready, expected in cases:
        metrics = value_metrics(8, assisted, **assumptions) | {"assisted_minutes": assisted}
        verdict = value_recommendation(metrics, scope=scope, value_verified=measured,
                                       controls=controls, operations_ready=ready)
        assert verdict == expected, (name, verdict, expected)
        results[name] = {"metrics": metrics, "verdict": verdict, "scope": scope,
                         "value_verified_in_fixture": measured, "controls": controls, "operations_ready": ready}
    assert results["measured-base-rollout"]["metrics"] == {
        "hours": 24.0, "benefits": 1800000.0, "cost": 1200000, "net": 600000.0,
        "roi": 0.5, "assisted_minutes": 4
    }
    assert results["measured-downside"]["metrics"]["roi"] == -0.25
    assert results["upside-with-control-failure"]["metrics"]["roi"] == 0.875
    no_cost = value_metrics(8, 4, **(assumptions | {"cost": 0}))
    assert no_cost["roi"] is None
    assert value_recommendation(no_cost, scope="rollout", value_verified=True, controls="Pass",
                                operations_ready=True) == "Hold"
    return {"mode": "synthetic", "horizon": "one month", "baseline_minutes": 8,
            "inputs": {key: float(value) if isinstance(value, Fraction) else value
                       for key, value in assumptions.items()},
            "rollout_threshold": {"max_minutes": 5, "min_roi": 0.20}, "scenarios": results}
