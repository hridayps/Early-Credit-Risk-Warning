"""
Static Dashboard Data Synchronization Utility.

Reads generated pipeline artifacts from data/ and embeds a synchronized JSON bundle
into dashboard/index.html and docs/index.html so the live GitHub Pages dashboard
stays 100% aligned with Python pipeline outputs without requiring a backend server.
"""

import csv
import json
import re
from pathlib import Path
from typing import Any, Dict, List


QUARTER_ORDER = ["2022Q1", "2022Q2", "2022Q3", "2022Q4", "2023Q1", "2023Q2", "2023Q3", "2023Q4"]

COLLAPSE_INFO = {
    "CS": ("2023Q1", "UBS Rescue — Mar 2023"),
    "SIVB": ("2023Q1", "FDIC Receivership — Mar 2023"),
    "WE": ("2023Q4", "Ch.11 Filing — Nov 2023"),
    "BBBY": ("2023Q2", "Ch.11 Filing — Apr 2023"),
    "VNTR": ("2023Q2", "Ch.11 Filing — May 2023"),
    "PRTY": ("2023Q1", "Ch.11 Filing — Jan 2023"),
    "RAD": ("2023Q4", "Ch.11 Filing — Oct 2023"),
}

DEFAULT_PEERS = {
    "CS": "JPM",
    "SIVB": "GS",
    "VNTR": "APD",
    "BBBY": "TGT",
    "PRTY": "COST",
    "RAD": "COST",
    "WE": "MSFT",
}

SECTOR_DISPLAY = {
    "bank": "Bank",
    "retail": "Retail",
    "chemical": "Chemical",
    "baseline": "Tech / Corp",
}


def _opt_float(val: Any):
    if val in (None, "", "None"):
        return None
    try:
        return round(float(val), 4)
    except (TypeError, ValueError):
        return None


def build_dashboard_payload() -> Dict[str, Any]:
    """Assembles complete JSON payload from generated data/ artifacts."""
    project_dir = Path(__file__).parent.parent
    data_dir = project_dir / "data"

    def _load_json(name: str) -> Dict[str, Any]:
        with open(data_dir / name, mode="r", encoding="utf-8") as f:
            return json.load(f)

    def _load_csv(name: str) -> List[Dict[str, Any]]:
        with open(data_dir / name, mode="r", encoding="utf-8") as f:
            return list(csv.DictReader(f))

    ratio_map = {(r["ticker"], r["quarter"]): r for r in _load_csv("ratio_signals.csv")}
    dtd_map = {(r["ticker"], r["quarter"]): r for r in _load_csv("merton_dtd_signals.csv")}
    score_rows = _load_csv("composite_credit_scores.csv")
    gov_map = {(r["ticker"], r["quarter"]): r for r in _load_csv("governance_register.csv")}

    by_ticker: Dict[str, List[Dict[str, Any]]] = {}
    for r in score_rows:
        by_ticker.setdefault(r["ticker"], []).append(r)

    companies_payload: Dict[str, Any] = {}
    for ticker, t_rows in sorted(by_ticker.items()):
        t_rows.sort(key=lambda x: QUARTER_ORDER.index(x["quarter"]) if x["quarter"] in QUARTER_ORDER else 99)
        first = t_rows[0]
        raw_sector = first["sector"].lower()
        display_sector = "Real Estate" if ticker == "WE" else SECTOR_DISPLAY.get(raw_sector, raw_sector.capitalize())
        collapse_q, collapse_lbl = COLLAPSE_INFO.get(ticker, (None, None))

        quarters, scores, score_deltas = [], [], []
        dtd, dd_deltas = [], []
        s1, s2, s3, s4, s5 = [], [], [], [], []
        expected_losses, ratings, migrations = [], [], []
        escalation_tiers, slas, owners, breached_rules = [], [], [], []
        commentaries, top_drivers = [], []

        for r in t_rows:
            q = r["quarter"]
            rr = ratio_map.get((ticker, q), {})
            dr = dtd_map.get((ticker, q), {})
            gr = gov_map.get((ticker, q), {})

            quarters.append(q)
            scores.append(round(float(r["composite_credit_score"]), 2))
            score_deltas.append(round(float(gr.get("score_delta_qoq", 0.0)), 2))
            dtd.append(_opt_float(dr.get("distance_to_default")))
            dd_deltas.append(round(float(gr.get("dd_delta_qoq", 0.0)), 2))

            s1.append(_opt_float(rr.get("signal_1")))
            s2.append(_opt_float(rr.get("signal_2")))
            s3.append(_opt_float(rr.get("signal_3")))
            s4.append(_opt_float(rr.get("signal_4")))
            s5.append(_opt_float(rr.get("signal_5")))

            expected_losses.append(round(float(r["expected_loss_M"]), 2))
            ratings.append(r["internal_rating"])
            migrations.append(gr.get("rating_migration", "Stable"))
            escalation_tiers.append(gr.get("escalation_tier", "Tier 0: Normal Monitoring"))
            slas.append(gr.get("escalation_sla", "Standard 90-Day Cycle"))
            owners.append(gr.get("governance_owner", "Automated Quarterly Surveillance"))
            breached_rules.append(gr.get("breached_rules", "None"))
            commentaries.append(gr.get("stakeholder_commentary", ""))
            top_drivers.append(r.get("top_risk_drivers", ""))

        companies_payload[ticker] = {
            "name": dr.get("company", ticker) if (dr := dtd_map.get((ticker, quarters[0]), {})) else ticker,
            "sector": display_sector,
            "group": first["group"],
            "facility_id": first["facility_id"],
            "facility_type": first["facility_type"],
            "ead_M": round(float(first["ead_M"]), 2),
            "lgd": round(float(first["lgd"]), 2),
            "collapse": collapse_q,
            "collapseLabel": collapse_lbl,
            "quarters": quarters,
            "scores": scores,
            "score_deltas": score_deltas,
            "dtd": dtd,
            "dd_deltas": dd_deltas,
            "s1": s1,
            "s2": s2,
            "s3": s3,
            "s4": s4,
            "s5": s5,
            "expected_losses": expected_losses,
            "ratings": ratings,
            "migrations": migrations,
            "escalation_tiers": escalation_tiers,
            "slas": slas,
            "owners": owners,
            "breached_rules": breached_rules,
            "commentaries": commentaries,
            "top_drivers": top_drivers,
        }

    return {
        "companies": companies_payload,
        "default_peers": DEFAULT_PEERS,
        "validation": _load_json("validation_report.json"),
        "model_comparison": _load_json("model_comparison.json"),
        "escalations": _load_json("exception_escalations.json"),
        "backtest": _load_json("backtest_summary.json"),
    }


def sync_dashboard() -> None:
    """Injects latest PIPELINE_DATA into dashboard/index.html and syncs docs/index.html."""
    project_dir = Path(__file__).parent.parent
    dashboard_html = project_dir / "dashboard" / "index.html"
    docs_html = project_dir / "docs" / "index.html"

    payload = build_dashboard_payload()
    json_str = json.dumps(payload, separators=(",", ":"))
    replacement = f"// __PIPELINE_DATA_START__\n    const PIPELINE_DATA = {json_str};\n    // __PIPELINE_DATA_END__"

    content = dashboard_html.read_text(encoding="utf-8")
    pattern = re.compile(r"// __PIPELINE_DATA_START__.*?// __PIPELINE_DATA_END__", re.DOTALL)
    if not pattern.search(content):
        raise RuntimeError("Data injection markers not found in dashboard/index.html")

    updated = pattern.sub(lambda _: replacement, content, count=1)
    dashboard_html.write_text(updated, encoding="utf-8")
    docs_html.parent.mkdir(parents=True, exist_ok=True)
    docs_html.write_text(updated, encoding="utf-8")
    print(f"Synchronized live dashboard data into {dashboard_html} and {docs_html}")


if __name__ == "__main__":
    sync_dashboard()
