"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date


def _normalize_vendor(vendor: str) -> str:
    return " ".join((vendor or "").upper().split())


def _rupees(amount: float) -> str:
    return f"₹{amount:,.0f}" if float(amount).is_integer() else f"₹{amount:,.2f}"


def _parse_date(value: str | date) -> date | None:
    if isinstance(value, date):
        return value
    try:
        return date.fromisoformat(str(value).strip())
    except ValueError:
        return None


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    # FIN-001: meal limit for the employee's grade
    grade = str(claim.get("grade") or "").strip()
    amount = float(claim["amount"])
    meal_limits = rules.get("meal_limit", {})
    limit = meal_limits.get(grade)
    if limit is None:
        limit_passed = False
        limit_checked = f"{_rupees(amount)} (no limit known for grade {grade or 'unknown'})"
    else:
        limit_val = float(limit)
        limit_passed = amount <= limit_val
        limit_checked = f"{_rupees(amount)} against the grade {grade} limit of {_rupees(limit_val)}"
    limit_check = {"rule_id": "FIN-001", "name": "Meal limit", "checked": limit_checked, "passed": limit_passed}

    # FIN-003: 30-day submission deadline (compare as datetime.date)
    max_age_days = int(rules.get("max_age_days", 30))
    expense_dt = _parse_date(claim.get("expense_date", ""))
    if expense_dt is None:
        too_old = False
        deadline_passed = False
        deadline_checked = f"unknown expense date against the {max_age_days}-day limit"
    else:
        age_days = (today - expense_dt).days
        too_old = age_days > max_age_days
        deadline_passed = 0 <= age_days <= max_age_days
        deadline_checked = f"{age_days} days old against the {max_age_days}-day limit"
    deadline_check = {"rule_id": "FIN-003", "name": "Submission deadline", "checked": deadline_checked, "passed": deadline_passed}

    # FIN-008: duplicate check via O(1) set lookup on (normalized_vendor, date)
    seen_pairs = {
        (
            _normalize_vendor(item.get("vendor", "")),
            _parse_date(item.get("expense_date", "")) or str(item.get("expense_date", "")).strip(),
        )
        for item in earlier_claims
    }
    vendor_norm = _normalize_vendor(claim.get("vendor", ""))
    date_key = expense_dt if expense_dt is not None else str(claim.get("expense_date", "")).strip()
    is_duplicate = (vendor_norm, date_key) in seen_pairs
    dup_passed = not is_duplicate
    dup_checked = (
        f"{vendor_norm or 'unknown'} on {claim.get('expense_date', '')} matches an earlier claim"
        if is_duplicate
        else f"{vendor_norm or 'unknown'} on {claim.get('expense_date', '')} against {len(seen_pairs)} earlier claim(s)"
    )
    duplicate_check = {"rule_id": "FIN-008", "name": "Duplicate claim", "checked": dup_checked, "passed": dup_passed}

    checks = [limit_check, deadline_check, duplicate_check]

    if is_duplicate:
        decision, decided_by = "refused", "FIN-008"
    elif too_old:
        decision, decided_by = "refused", "FIN-003"
    elif all(check["passed"] for check in checks):
        decision, decided_by = "approved", "AUTO-001"
    else:
        decision, decided_by = "manager_review", ""

    return {"decision": decision, "decided_by": decided_by, "checks": checks}
