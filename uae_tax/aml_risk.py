"""A simple, transparent customer risk-scoring model for AML/CFT.

Built for small UAE designated non-financial businesses and professions
(accountants, real estate brokers, dealers in precious metals and stones,
corporate service providers) as a starting point for a risk-based approach.

It is an illustrative model. Each firm must adapt the factors and weights to
its own documented business-wide risk assessment and its supervisor's guidance.
It does not screen names: sanctions and PEP screening must be done separately.

Overrides:
- A confirmed sanctions match means: do not proceed, freeze as required and
  follow targeted financial sanctions procedures.
- A PEP, or a country on the FATF "call for action" list, is always High risk.
"""

__all__ = ["FACTORS", "assess"]

# factor: {answer: points}
FACTORS = {
    "customer_type": {"individual": 0, "company": 1, "complex_structure": 3, "trust_or_foundation": 3},
    "ownership_clear": {"yes": 0, "partly": 2, "no": 4},
    "country": {"uae_or_low": 0, "medium": 2, "fatf_increased_monitoring": 3, "fatf_call_for_action": 5},
    "sector": {"standard": 0, "higher_risk": 3},   # e.g. cash-heavy trade, real estate, precious metals, virtual assets
    "cash_use": {"none": 0, "some": 2, "mostly_cash": 4},
    "face_to_face": {"yes": 0, "no": 2},
    "source_of_funds_clear": {"yes": 0, "partly": 2, "no": 4},
    "unusual_activity": {"no": 0, "yes": 4},
}

LEVELS = [
    (0, 5, "Low", "Simplified due diligence may be possible if your risk assessment allows it."),
    (6, 11, "Medium", "Standard customer due diligence."),
    (12, 999, "High", "Enhanced due diligence and senior management approval."),
]


def assess(answers: dict, *, pep=False, sanctions_match=False) -> dict:
    """Score a customer. answers: {factor: answer} using the keys in FACTORS."""
    if sanctions_match:
        return {"score": None, "level": "Prohibited",
                "action": "Do not proceed. Freeze without delay where required and report under "
                          "targeted financial sanctions procedures.",
                "breakdown": {}}
    breakdown = {}
    for factor, options in FACTORS.items():
        a = answers.get(factor)
        if a not in options:
            raise ValueError(f"{factor}: choose one of {list(options)}")
        breakdown[factor] = options[a]
    score = sum(breakdown.values())
    level, action = next((l, act) for lo, hi, l, act in LEVELS if lo <= score <= hi)
    reasons = []
    if pep:
        reasons.append("Politically exposed person")
    if answers.get("country") == "fatf_call_for_action":
        reasons.append("FATF call-for-action country")
    if reasons and level != "High":
        level, action = "High", LEVELS[2][3]
    return {"score": score, "level": level, "action": action,
            "overrides": reasons, "breakdown": breakdown}
