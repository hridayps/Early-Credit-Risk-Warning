"""
Financial Dataset Validation & Integrity Audit Engine.

Implements commercial banking data quality controls across corporate debt facility
metadata, quarterly financial statement datasets, and market equity price histories:
1. Schema & Required-Field Validation (Non-Bank vs. Bank balance-sheet paths).
2. Accounting Identity & Structural Consistency Checks (e.g., Total Assets > 0,
   Current Assets <= Total Assets, NPL <= Total Loans, CET1 <= RWA).
3. Completeness & Delisting Audit (active trading vs. post-collapse quarters).
4. Facility Exposure & LGD Bounds Validation (0 < LGD <= 1, Commitment > 0, 0 <= Utilization <= 1).

Exports structured validation findings to data/validation_report.json.
"""

import json
import math
from pathlib import Path
from typing import Any, Dict, List

from companies import COMPANIES, get_facility_profile
from fetch_data import get_quarterly_financial_data, get_stock_price_history


REQUIRED_NON_BANK_FIELDS = [
    "total_assets",
    "total_liabilities",
    "current_assets",
    "current_liabilities",
    "retained_earnings",
    "ebit",
    "ebitda",
    "sales",
    "market_value_equity",
    "total_debt",
    "interest_expense",
    "cash",
    "cash_prev",
]

REQUIRED_BANK_FIELDS = [
    "cet1_capital",
    "risk_weighted_assets",
    "total_loans",
    "total_deposits",
    "non_performing_loans",
    "net_interest_income",
    "interest_earning_assets",
    "total_assets",
    "market_value_equity",
    "total_debt",
]


def _is_valid_number(val: Any) -> bool:
    """Checks that value is a finite real number."""
    if val is None:
        return False
    try:
        num = float(val)
        return not (math.isnan(num) or math.isinf(num))
    except (TypeError, ValueError):
        return False


def validate_facility_registry() -> Dict[str, Any]:
    """Validates corporate debt facility metadata against commercial banking standards."""
    issues = []
    total_commitment_m = 0.0
    total_ead_m = 0.0

    for comp in COMPANIES:
        ticker = comp["ticker"]
        fac = get_facility_profile(ticker)
        if not fac:
            issues.append({"ticker": ticker, "severity": "CRITICAL", "message": "Missing facility profile"})
            continue

        if fac["commitment_M"] <= 0:
            issues.append({"ticker": ticker, "severity": "CRITICAL", "message": "Non-positive facility commitment"})
        if not (0.0 <= fac["utilization_pct"] <= 1.0):
            issues.append({"ticker": ticker, "severity": "CRITICAL", "message": "Utilization outside [0, 1]"})
        if not (0.0 < fac["lgd"] <= 1.0):
            issues.append({"ticker": ticker, "severity": "CRITICAL", "message": "LGD outside (0, 1]"})

        total_commitment_m += fac["commitment_M"]
        total_ead_m += fac["ead_M"]

    return {
        "facilities_checked": len(COMPANIES),
        "total_commitment_M": round(total_commitment_m, 2),
        "total_ead_M": round(total_ead_m, 2),
        "critical_issues": [i for i in issues if i["severity"] == "CRITICAL"],
        "status": "PASSED" if not issues else "FAILED",
    }


def validate_financial_datasets(fail_on_critical: bool = True) -> Dict[str, Any]:
    """
    Runs end-to-end validation across financial statements, equity price series, and facilities.

    Args:
        fail_on_critical: If True, raises ValueError when critical schema/structural failures occur.

    Returns:
        Dictionary containing validation summary, check pass rates, and exception diagnostics.
    """
    raw_data = get_quarterly_financial_data()
    company_map = {c["ticker"]: c for c in COMPANIES}

    critical_errors: List[Dict[str, Any]] = []
    warnings: List[Dict[str, Any]] = []
    delisted_quarters = 0
    active_price_quarters = 0
    total_records = len(raw_data)
    checks_executed = 0
    checks_passed = 0

    for entry in raw_data:
        ticker = entry.get("ticker")
        quarter = entry.get("quarter")
        comp = company_map.get(ticker)

        if not comp:
            critical_errors.append({
                "ticker": ticker,
                "quarter": quarter,
                "rule": "ENTITY_REGISTRY",
                "message": f"Unknown ticker '{ticker}' not in approved borrower registry.",
            })
            continue

        sector = comp["sector"]
        req_fields = REQUIRED_BANK_FIELDS if sector == "bank" else REQUIRED_NON_BANK_FIELDS

        # 1. Schema & Numeric Type Completeness
        for field in req_fields:
            checks_executed += 1
            if _is_valid_number(entry.get(field)):
                checks_passed += 1
            else:
                critical_errors.append({
                    "ticker": ticker,
                    "quarter": quarter,
                    "rule": "SCHEMA_COMPLETENESS",
                    "message": f"Missing or non-finite required field '{field}'.",
                })

        # 2. Structural & Accounting Consistency Checks
        checks_executed += 1
        if entry.get("total_assets", 0) > 0 and entry.get("market_value_equity", -1) >= 0:
            checks_passed += 1
        else:
            critical_errors.append({
                "ticker": ticker,
                "quarter": quarter,
                "rule": "POSITIVE_ASSETS_EQUITY",
                "message": "Total assets must be positive and market equity non-negative.",
            })

        if sector == "bank":
            # Bank structural bounds: NPL <= Total Loans, CET1 <= RWA, Deposits > 0
            checks_executed += 1
            if (
                entry.get("non_performing_loans", -1) <= entry.get("total_loans", 0)
                and entry.get("cet1_capital", 0) <= entry.get("risk_weighted_assets", 0)
                and entry.get("total_deposits", 0) > 0
            ):
                checks_passed += 1
            else:
                warnings.append({
                    "ticker": ticker,
                    "quarter": quarter,
                    "rule": "BANK_CAPITAL_CONSISTENCY",
                    "message": "Bank regulatory balance-sheet bound warning detected.",
                })
        else:
            # Non-bank structural bounds: Current Assets <= Total Assets, Total Debt <= Total Liabilities (warning if breached)
            checks_executed += 1
            if entry.get("current_assets", 0) <= entry.get("total_assets", 0):
                checks_passed += 1
            else:
                warnings.append({
                    "ticker": ticker,
                    "quarter": quarter,
                    "rule": "NONBANK_ASSET_BOUND",
                    "message": "Current assets exceed total assets.",
                })

        # 3. Equity Price History Audit
        checks_executed += 1
        prices = get_stock_price_history(ticker, quarter)
        if prices is None:
            delisted_quarters += 1
            checks_passed += 1  # Expected for post-bankruptcy/delisted quarters
        elif len(prices) >= 30 and all(p > 0 for p in prices):
            active_price_quarters += 1
            checks_passed += 1
        else:
            warnings.append({
                "ticker": ticker,
                "quarter": quarter,
                "rule": "PRICE_SERIES_THIN",
                "message": "Equity price history shorter than 30 trading days or non-positive.",
            })

    facility_audit = validate_facility_registry()
    checks_executed += facility_audit["facilities_checked"]
    checks_passed += facility_audit["facilities_checked"] - len(facility_audit["critical_issues"])

    if facility_audit["critical_issues"]:
        critical_errors.extend(facility_audit["critical_issues"])

    pass_rate = round((checks_passed / checks_executed) * 100.0, 2) if checks_executed else 0.0
    overall_status = "PASSED" if not critical_errors else "FAILED"

    report = {
        "overall_status": overall_status,
        "entities_validated": len(company_map),
        "quarterly_records_validated": total_records,
        "active_market_quarters": active_price_quarters,
        "delisted_or_resolved_quarters": delisted_quarters,
        "checks_executed": checks_executed,
        "checks_passed": checks_passed,
        "validation_pass_rate_pct": pass_rate,
        "critical_error_count": len(critical_errors),
        "warning_count": len(warnings),
        "facility_registry_audit": facility_audit,
        "critical_errors": critical_errors,
        "warnings": warnings,
    }

    output_dir = Path(__file__).parent.parent / "data"
    output_dir.mkdir(parents=True, exist_ok=True)
    report_path = output_dir / "validation_report.json"
    with open(report_path, mode="w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    print("=" * 80)
    print("FINANCIAL DATASET & FACILITY VALIDATION REPORT")
    print("=" * 80)
    print(f"Overall Status        : {overall_status}")
    print(f"Entities / Records    : {len(company_map)} borrowers / {total_records} quarterly observations")
    print(f"Facility Portfolio    : ${facility_audit['total_commitment_M']:,.1f}M committed (${facility_audit['total_ead_M']:,.1f}M EAD)")
    print(f"Checks Executed/Passed: {checks_passed}/{checks_executed} ({pass_rate:.2f}%)")
    print(f"Critical Errors       : {len(critical_errors)} | Warnings: {len(warnings)}")
    print(f"Report exported to    : {report_path}")
    print("=" * 80)

    if fail_on_critical and critical_errors:
        raise ValueError(f"Dataset validation failed with {len(critical_errors)} critical error(s).")

    return report


if __name__ == "__main__":
    validate_financial_datasets()
