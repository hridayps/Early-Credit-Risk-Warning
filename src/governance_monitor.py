"""
Proactive Governance, Threshold Monitoring, Exception Escalation & Stakeholder Commentary Engine.

Monitors credit exposures across quarters against commercial banking governance & control standards:
1. Tracks quarter-over-quarter risk movements (Delta Risk Score, Delta Merton DD, Rating Migration).
2. Evaluates formal control rules (CTRL-01 through CTRL-06) across composite PD, Merton DD,
   risk velocity, and sector-specific financial ratios.
3. Routes breaches into a 4-tier Exception Escalation framework with SLAs, governance owners,
   and remediation actions.
4. Generates concise, data-driven Stakeholder Commentary for Credit Risk Reviews.

Exports:
- data/governance_register.csv (full 112-observation movement, control breach, escalation, & commentary register)
- data/exception_escalations.json (portfolio-level governance summary, active escalations, & latest review commentary)
"""

import csv
import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from companies import COMPANIES, get_facility_profile


QUARTER_ORDER = ["2022Q1", "2022Q2", "2022Q3", "2022Q4", "2023Q1", "2023Q2", "2023Q3", "2023Q4"]

GRADE_RANK = {
    "Pass": 1,
    "Special Mention (Watchlist)": 2,
    "Substandard": 3,
    "Doubtful / Critical": 4,
}


def _parse_opt_float(val: Any) -> Optional[float]:
    if val is None or val == "" or val == "None":
        return None
    try:
        return float(val)
    except (TypeError, ValueError):
        return None


def _evaluate_control_rules(
    row: Dict[str, Any],
    score_delta: Optional[float],
    dd_delta: Optional[float],
) -> List[Dict[str, str]]:
    """Evaluates commercial banking control rules CTRL-01 through CTRL-06 for one observation."""
    breaches: List[Dict[str, str]] = []
    score = float(row["composite_credit_score"])
    dd = float(row["distance_to_default"])
    sector = str(row["sector"]).lower()
    s1 = float(row["signal_1_solvency"])
    s2 = float(row["signal_2_leverage"])
    s3 = float(row["signal_3_coverage"])
    s4 = float(row["signal_4_liquidity"])
    s5 = float(row["signal_5_cashflow"])

    # CTRL-01: Composite PD Escalation Threshold Breach
    if score >= 70.0:
        breaches.append({
            "rule_id": "CTRL-01",
            "control_name": "Critical Default Probability Breach (>=70%)",
            "severity": "CRITICAL",
            "detail": f"Composite risk score reached {score:.1f}% (Doubtful/Critical zone).",
        })
    elif score >= 60.0:
        breaches.append({
            "rule_id": "CTRL-01",
            "control_name": "Substandard PD Threshold Breach (>=60%)",
            "severity": "HIGH",
            "detail": f"Composite risk score reached {score:.1f}% (breached 60% early-warning trigger).",
        })

    # CTRL-02: Early Warning Watchlist Trajectory
    if 50.0 <= score < 60.0 and (dd <= 3.5 or (score_delta is not None and score_delta >= 4.0)):
        breaches.append({
            "rule_id": "CTRL-02",
            "control_name": "Early Warning Watchlist Trigger",
            "severity": "MODERATE",
            "detail": f"Score elevated at {score:.1f}% alongside market DD compression ({dd:.2f}).",
        })

    # CTRL-03: Market Structural Solvency Breach (Merton DD)
    if dd <= 1.0:
        breaches.append({
            "rule_id": "CTRL-03",
            "control_name": "Merton Structural Distress Breach (DD <= 1.0)",
            "severity": "CRITICAL",
            "detail": f"Merton Distance-to-Default compressed to {dd:.2f} (severe market insolvency signal).",
        })
    elif dd <= 1.75:
        breaches.append({
            "rule_id": "CTRL-03",
            "control_name": "Merton Structural Watch Breach (DD <= 1.75)",
            "severity": "HIGH",
            "detail": f"Merton Distance-to-Default narrowed to {dd:.2f}.",
        })

    # CTRL-04: Rapid Risk Velocity / Deterioration Migration
    if (score_delta is not None and score_delta >= 5.0 and score >= 40.0) or (
        dd_delta is not None and dd_delta <= -1.0 and dd <= 4.0
    ):
        delta_parts = []
        if score_delta is not None and score_delta >= 5.0 and score >= 40.0:
            delta_parts.append(f"+{score_delta:.1f} pp score jump")
        if dd_delta is not None and dd_delta <= -1.0 and dd <= 4.0:
            delta_parts.append(f"{dd_delta:+.2f} DD compression")
        breaches.append({
            "rule_id": "CTRL-04",
            "control_name": "Rapid Risk Movement Velocity",
            "severity": "HIGH",
            "detail": f"Material quarterly deterioration ({', '.join(delta_parts)}).",
        })

    # CTRL-05 / CTRL-06: Sector-Specific Core Financial Ratio Thresholds
    if sector == "bank":
        bank_flags = []
        if s1 < 0.105:
            bank_flags.append(f"CET1 {s1 * 100:.1f}% < 10.5%")
        if s2 > 1.0:
            bank_flags.append(f"Loan-to-Deposit {s2 * 100:.1f}% > 100%")
        if s3 > 0.03:
            bank_flags.append(f"NPL {s3 * 100:.2f}% > 3.0%")
        if bank_flags:
            breaches.append({
                "rule_id": "CTRL-06",
                "control_name": "Bank Regulatory Capital & Funding Control",
                "severity": "HIGH",
                "detail": "; ".join(bank_flags) + ".",
            })
    else:
        corp_flags = []
        if s1 < 1.81:
            corp_flags.append(f"Altman Z {s1:.2f} < 1.81")
        if s2 >= 15.0:
            corp_flags.append(f"Debt/EBITDA {s2:.1f}x")
        if s3 < 1.5:
            corp_flags.append(f"Interest Coverage {s3:.2f}x < 1.5x")
        if s4 < 0.90 and s5 < 0:
            corp_flags.append(f"Current Ratio {s4:.2f}x with negative cash burn")
        if corp_flags:
            breaches.append({
                "rule_id": "CTRL-05",
                "control_name": "Corporate Covenant & Ratio Control",
                "severity": "HIGH",
                "detail": "; ".join(corp_flags) + ".",
            })

    return breaches


def _determine_escalation_tier(
    score: float, dd: float, breaches: List[Dict[str, str]]
) -> Tuple[str, str, str, str]:
    """Maps risk posture and control breaches to proactive governance escalation tier, owner, SLA, and action."""
    severities = [b["severity"] for b in breaches]
    high_or_crit = sum(1 for s in severities if s in ("HIGH", "CRITICAL"))

    if score >= 70.0 or dd <= 0.50 or (score >= 60.0 and high_or_crit >= 3):
        return (
            "Tier 3: Critical Workout",
            "Chief Credit Officer & Special Assets Group",
            "24-Hour SLA",
            "Freeze undrawn facility commitments, initiate collateral audit, and transfer to Special Assets workout review.",
        )
    if score >= 60.0 or (score >= 50.0 and high_or_crit >= 2):
        return (
            "Tier 2: Formal Exception Escalation",
            "Credit Risk Committee & Senior Credit Officer",
            "5-Business-Day SLA",
            "Escalate formal credit exception, enforce covenant compliance verification, and restrict incremental facility utilization.",
        )
    if breaches:
        return (
            "Tier 1: Early Warning Watchlist",
            "Sector Credit Analyst & Portfolio Lead",
            "15-Business-Day SLA",
            "Place facility on proactive Early Warning Watchlist and conduct targeted liquidity & management review.",
        )
    return (
        "Tier 0: Normal Monitoring",
        "Automated Quarterly Surveillance",
        "Standard 90-Day Cycle",
        "Maintain Pass rating under standard commercial banking facility monitoring.",
    )


def _generate_stakeholder_commentary(
    company_name: str,
    ticker: str,
    quarter: str,
    sector: str,
    row: Dict[str, Any],
    score_delta: Optional[float],
    dd_delta: Optional[float],
    migration: str,
    breaches: List[Dict[str, str]],
    escalation_tier: str,
    recommended_action: str,
    fac: Dict[str, Any],
) -> str:
    """Builds concise, data-driven stakeholder commentary tailored for credit risk reviews."""
    score = float(row["composite_credit_score"])
    dd = float(row["distance_to_default"])
    el_m = float(row["expected_loss_M"])
    ead_m = float(row["ead_M"])
    rating = row["internal_rating"]
    s1 = float(row["signal_1_solvency"])
    s2 = float(row["signal_2_leverage"])
    s3 = float(row["signal_3_coverage"])
    s4 = float(row["signal_4_liquidity"])

    if score_delta is None:
        move_str = f"initial baseline score of {score:.1f}% ({rating})"
    elif abs(score_delta) < 0.25:
        move_str = f"score steady at {score:.1f}% ({score_delta:+.1f} pp QoQ, {rating})"
    elif score_delta > 0:
        move_str = f"risk deteriorating to {score:.1f}% ({score_delta:+.1f} pp QoQ, {migration})"
    else:
        move_str = f"risk improving to {score:.1f}% ({score_delta:+.1f} pp QoQ, {migration})"

    dd_str = (
        f"Merton DD at {dd:.2f}"
        if dd > -1.9
        else "Merton DD at post-delisting insolvency floor (-2.00)"
    )
    if dd_delta is not None and dd > -1.9:
        dd_str += f" ({dd_delta:+.2f} QoQ)"

    if sector.lower() == "bank":
        ratio_summary = (
            f"CET1 {s1 * 100:.1f}%, Loan-to-Deposit {s2 * 100:.1f}%, NPL {s3 * 100:.2f}%"
        )
    else:
        lev_text = "negative/impaired EBITDA (50.0x cap)" if s2 >= 50.0 else f"Debt/EBITDA {s2:.1f}x"
        ratio_summary = (
            f"Altman Z {s1:.2f}, {lev_text}, Int. Coverage {s3:.2f}x, Current Ratio {s4:.2f}x"
        )

    facility_note = (
        f"Facility {fac.get('facility_id', '')} (${ead_m:,.1f}M EAD, Expected Loss ${el_m:,.1f}M)"
    )

    if breaches:
        rule_ids = ", ".join(sorted(set(b["rule_id"] for b in breaches)))
        return (
            f"{company_name} ({ticker}) [{quarter}]: {move_str}; {dd_str}. "
            f"Core drivers: {ratio_summary}. {facility_note}. "
            f"Governance: {escalation_tier} triggered ({rule_ids}) — {recommended_action}"
        )

    return (
        f"{company_name} ({ticker}) [{quarter}]: {move_str}; {dd_str}. "
        f"Fundamentals healthy ({ratio_summary}). {facility_note}. "
        f"Governance: {escalation_tier} — {recommended_action}"
    )


def run_governance_monitoring() -> Dict[str, Any]:
    """
    Runs threshold monitoring, risk movement tracking, exception escalation, and
    stakeholder commentary generation across all scored observations.
    """
    project_dir = Path(__file__).parent.parent
    scores_csv = project_dir / "data" / "composite_credit_scores.csv"
    company_map = {c["ticker"]: c for c in COMPANIES}

    rows: List[Dict[str, Any]] = []
    with open(scores_csv, mode="r", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            rows.append(r)

    # Group chronologically by ticker to compute QoQ movements & rating migrations
    by_ticker: Dict[str, List[Dict[str, Any]]] = {}
    for r in rows:
        by_ticker.setdefault(r["ticker"], []).append(r)

    register_rows: List[Dict[str, Any]] = []
    latest_summaries: List[Dict[str, Any]] = []
    tier_counts = {
        "Tier 0: Normal Monitoring": 0,
        "Tier 1: Early Warning Watchlist": 0,
        "Tier 2: Formal Exception Escalation": 0,
        "Tier 3: Critical Workout": 0,
    }
    first_escalation_by_ticker: Dict[str, Dict[str, Any]] = {}

    for ticker in sorted(by_ticker.keys()):
        comp = company_map.get(ticker, {})
        company_name = comp.get("name", ticker)
        fac = get_facility_profile(ticker) or {}
        comp_rows = sorted(
            by_ticker[ticker],
            key=lambda x: QUARTER_ORDER.index(x["quarter"]) if x["quarter"] in QUARTER_ORDER else 99,
        )

        prev_score: Optional[float] = None
        prev_dd: Optional[float] = None
        prev_rating: Optional[str] = None

        for r in comp_rows:
            score = float(r["composite_credit_score"])
            dd = float(r["distance_to_default"])
            rating = r["internal_rating"]

            score_delta = round(score - prev_score, 2) if prev_score is not None else None
            dd_delta = round(dd - prev_dd, 2) if prev_dd is not None else None

            if prev_rating is None:
                migration = f"Baseline ({rating})"
            elif GRADE_RANK.get(rating, 0) > GRADE_RANK.get(prev_rating, 0):
                migration = f"Downgrade: {prev_rating} -> {rating}"
            elif GRADE_RANK.get(rating, 0) < GRADE_RANK.get(prev_rating, 0):
                migration = f"Upgrade: {prev_rating} -> {rating}"
            else:
                migration = f"Stable ({rating})"

            breaches = _evaluate_control_rules(r, score_delta, dd_delta)
            tier, owner, sla, action = _determine_escalation_tier(score, dd, breaches)
            tier_counts[tier] += 1

            commentary = _generate_stakeholder_commentary(
                company_name=company_name,
                ticker=ticker,
                quarter=r["quarter"],
                sector=r["sector"],
                row=r,
                score_delta=score_delta,
                dd_delta=dd_delta,
                migration=migration,
                breaches=breaches,
                escalation_tier=tier,
                recommended_action=action,
                fac=fac,
            )

            breached_rules_str = "; ".join(b["rule_id"] for b in breaches) if breaches else "None"

            reg_entry = {
                "ticker": ticker,
                "company": company_name,
                "quarter": r["quarter"],
                "sector": r["sector"],
                "group": r["group"],
                "facility_id": r["facility_id"],
                "ead_M": float(r["ead_M"]),
                "expected_loss_M": float(r["expected_loss_M"]),
                "composite_credit_score": score,
                "score_delta_qoq": score_delta if score_delta is not None else 0.0,
                "distance_to_default": dd,
                "dd_delta_qoq": dd_delta if dd_delta is not None else 0.0,
                "internal_rating": rating,
                "rating_migration": migration,
                "breach_count": len(breaches),
                "breached_rules": breached_rules_str,
                "escalation_tier": tier,
                "governance_owner": owner,
                "escalation_sla": sla,
                "recommended_action": action,
                "stakeholder_commentary": commentary,
            }
            register_rows.append(reg_entry)

            if ticker not in first_escalation_by_ticker and tier in (
                "Tier 2: Formal Exception Escalation",
                "Tier 3: Critical Workout",
            ):
                first_escalation_by_ticker[ticker] = {
                    "ticker": ticker,
                    "company": company_name,
                    "first_escalation_quarter": r["quarter"],
                    "score_at_escalation": score,
                    "escalation_tier": tier,
                    "breached_rules": breached_rules_str,
                }

            prev_score = score
            prev_dd = dd
            prev_rating = rating

        latest_summaries.append(register_rows[-1])

    # Export governance_register.csv
    data_dir = project_dir / "data"
    register_csv = data_dir / "governance_register.csv"
    with open(register_csv, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(register_rows[0].keys()))
        writer.writeheader()
        writer.writerows(register_rows)

    # Compute portfolio-level latest KPIs
    total_ead_m = round(sum(x["ead_M"] for x in latest_summaries), 2)
    total_el_m = round(sum(x["expected_loss_M"] for x in latest_summaries), 2)
    active_escalations = [
        x for x in latest_summaries if x["escalation_tier"] != "Tier 0: Normal Monitoring"
    ]
    group_b_escalations = [x for x in active_escalations if x["group"] == "B"]

    summary_payload = {
        "portfolio_governance_kpis": {
            "total_observations_monitored": len(register_rows),
            "total_facility_ead_M": total_ead_m,
            "latest_quarter_expected_loss_M": total_el_m,
            "latest_active_escalations": len(active_escalations),
            "healthy_control_false_escalations": len(group_b_escalations),
            "tier_distribution_all_quarters": tier_counts,
        },
        "first_formal_escalations": list(first_escalation_by_ticker.values()),
        "latest_quarter_reviews": latest_summaries,
    }

    escalations_json = data_dir / "exception_escalations.json"
    with open(escalations_json, mode="w", encoding="utf-8") as f:
        json.dump(summary_payload, f, indent=2)

    print("=" * 85)
    print("PROACTIVE GOVERNANCE, EXCEPTION ESCALATION & COMMENTARY REPORT")
    print("=" * 85)
    print(f"Portfolio EAD Monitored        : ${total_ead_m:,.1f}M")
    print(f"Latest Quarter Expected Loss   : ${total_el_m:,.1f}M")
    print(f"Active Escalations (2023Q4)    : {len(active_escalations)}/14 borrowers (Healthy False Escalations: {len(group_b_escalations)})")
    print(f"Governance Register Exported   : {register_csv}")
    print(f"Exception Escalations Exported : {escalations_json}")
    print("=" * 85)

    return summary_payload


if __name__ == "__main__":
    run_governance_monitoring()
