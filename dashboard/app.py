"""
Early Credit Risk Warning System — Intelligent Solution Dashboard (Streamlit).

Interactive Predictive Risk Analysis Framework aligned with commercial banking standards:
1. Single Company Deep-Dive with Risk Movements (QoQ Delta PD & DD), Corporate Debt Facility
   Exposure & Expected Loss (EL), Governance Escalation Tier/SLA, and Stakeholder Commentary.
2. Governance, Exception Escalation & Credit Risk Review Register across all 14 borrowers.
3. 14-Company Cross-Sectional Risk Ranking & Heatmap.
4. Backtest, Multi-Model Classification Benchmark & Risk Driver Attribution.
5. Dataset Validation Audit & Methodology Summary.
"""

import csv
import json
from pathlib import Path
import streamlit as st

st.set_page_config(
    page_title="Early Credit Risk Warning System — Intelligent Solution",
    page_icon="📉",
    layout="wide",
    initial_sidebar_state="expanded",
)

CUSTOM_CSS = """
<style>
    .stApp {
        background-color: #0b0f19;
        color: #f1f5f9;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }

    #MainMenu, footer, header, .stDeployButton {visibility: hidden; display:none;}

    .kpi-card {
        background-color: #161e2e;
        border: 1px solid #243044;
        border-radius: 8px;
        padding: 16px;
        margin-bottom: 12px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.3);
    }

    .kpi-title {
        font-size: 0.72rem;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        color: #94a3b8;
        margin-bottom: 6px;
    }

    .kpi-value {
        font-size: 1.5rem;
        font-weight: 700;
        color: #f8fafc;
    }

    .kpi-sub {
        font-size: 0.78rem;
        color: #64748b;
        margin-top: 4px;
    }

    .badge-safe { color: #10b981; background-color: rgba(16, 185, 129, 0.15); padding: 3px 8px; border-radius: 4px; font-weight: 600; font-size: 0.75rem; }
    .badge-warning { color: #f59e0b; background-color: rgba(245, 158, 11, 0.15); padding: 3px 8px; border-radius: 4px; font-weight: 600; font-size: 0.75rem; }
    .badge-danger { color: #ef4444; background-color: rgba(239, 68, 68, 0.15); padding: 3px 8px; border-radius: 4px; font-weight: 600; font-size: 0.75rem; }

    .callout-box {
        background-color: rgba(59, 130, 246, 0.12);
        border-left: 4px solid #3b82f6;
        padding: 14px 18px;
        border-radius: 4px;
        margin-bottom: 16px;
        font-size: 0.9rem;
        color: #e2e8f0;
        line-height: 1.55;
    }

    .header-bar {
        border-bottom: 1px solid #243044;
        padding-bottom: 12px;
        margin-bottom: 24px;
    }

    .header-title { font-size: 1.5rem; font-weight: 700; color: #f8fafc; }
    .header-subtitle { font-size: 0.875rem; color: #94a3b8; }
</style>
"""

st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


def _opt_float(val):
    if val in (None, "", "None"):
        return None
    try:
        return float(val)
    except (TypeError, ValueError):
        return None


@st.cache_data
def load_data():
    base_dir = Path(__file__).parent.parent / "data"

    scores_path = base_dir / "composite_credit_scores.csv"
    gov_path = base_dir / "governance_register.csv"
    backtest_path = base_dir / "backtest_summary.json"
    models_path = base_dir / "model_comparison.json"
    val_path = base_dir / "validation_report.json"
    esc_path = base_dir / "exception_escalations.json"

    score_rows = []
    if scores_path.exists():
        with open(scores_path, mode="r", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                r["composite_credit_score"] = float(r["composite_credit_score"])
                r["composite_pd"] = float(r["composite_pd"])
                r["signal_1_solvency"] = _opt_float(r.get("signal_1_solvency"))
                r["signal_2_leverage"] = _opt_float(r.get("signal_2_leverage"))
                r["signal_3_coverage"] = _opt_float(r.get("signal_3_coverage"))
                r["signal_4_liquidity"] = _opt_float(r.get("signal_4_liquidity"))
                r["signal_5_cashflow"] = _opt_float(r.get("signal_5_cashflow"))
                r["distance_to_default"] = _opt_float(r.get("distance_to_default"))
                r["commitment_M"] = _opt_float(r.get("commitment_M")) or 0.0
                r["ead_M"] = _opt_float(r.get("ead_M")) or 0.0
                r["lgd"] = _opt_float(r.get("lgd")) or 0.45
                r["expected_loss_M"] = _opt_float(r.get("expected_loss_M")) or 0.0
                score_rows.append(r)

    gov_map = {}
    gov_rows = []
    if gov_path.exists():
        with open(gov_path, mode="r", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                r["composite_credit_score"] = float(r["composite_credit_score"])
                r["score_delta_qoq"] = float(r["score_delta_qoq"])
                r["distance_to_default"] = float(r["distance_to_default"])
                r["dd_delta_qoq"] = float(r["dd_delta_qoq"])
                r["ead_M"] = float(r["ead_M"])
                r["expected_loss_M"] = float(r["expected_loss_M"])
                r["breach_count"] = int(r["breach_count"])
                gov_rows.append(r)
                gov_map[(r["ticker"], r["quarter"])] = r

    def _load_json(p):
        if p.exists():
            with open(p, mode="r", encoding="utf-8") as f:
                return json.load(f)
        return {}

    return (
        score_rows,
        gov_rows,
        gov_map,
        _load_json(backtest_path),
        _load_json(models_path),
        _load_json(val_path),
        _load_json(esc_path),
    )


COLLAPSE_EVENTS = {
    "CS": ("2023Q1", "March 2023: UBS Emergency Rescue"),
    "SIVB": ("2023Q1", "March 2023: FDIC Receivership"),
    "BBBY": ("2023Q2", "April 2023: Chapter 11 Bankruptcy"),
    "PRTY": ("2023Q1", "Jan 2023: Chapter 11 Bankruptcy"),
    "VNTR": ("2023Q2", "May 2023: Chapter 11 Bankruptcy"),
    "RAD": ("2023Q4", "Oct 2023: Chapter 11 Bankruptcy"),
    "WE": ("2023Q4", "Nov 2023: Chapter 11 Bankruptcy"),
}

DEFAULT_PAIRS = {
    "CS": "JPM",
    "SIVB": "GS",
    "VNTR": "APD",
    "BBBY": "TGT",
    "PRTY": "COST",
    "RAD": "COST",
    "WE": "MSFT",
}


def _tier_badge_class(tier: str) -> str:
    if "Tier 3" in tier:
        return "badge-danger"
    if "Tier 2" in tier or "Tier 1" in tier:
        return "badge-warning"
    return "badge-safe"


def main():
    (
        score_rows,
        gov_rows,
        gov_map,
        backtest_summary,
        model_comparison,
        validation_report,
        escalation_summary,
    ) = load_data()

    if not score_rows:
        st.error("Data files not found. Please run `python src/run_pipeline.py` first.")
        return

    st.markdown(
        """
        <div class="header-bar">
            <div class="header-title">EARLY CREDIT RISK WARNING SYSTEM — INTELLIGENT SOLUTION DASHBOARD</div>
            <div class="header-subtitle">Predictive Risk Analysis Framework · Commercial Banking Facility Assessment · Proactive Governance &amp; Stakeholder Reviews</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.sidebar.title("Navigation")
    view_mode = st.sidebar.radio(
        "Select View",
        [
            "Single Company Deep-Dive",
            "Governance, Escalation & Reviews",
            "Cohort Risk Heatmap & Ranking",
            "Backtest & Classification Models",
        ],
    )

    tickers = sorted(list(set(r["ticker"] for r in score_rows)))

    if view_mode == "Single Company Deep-Dive":
        st.sidebar.subheader("Borrower & Facility Selection")
        selected_ticker = st.sidebar.selectbox(
            "Primary Borrower",
            tickers,
            index=tickers.index("CS") if "CS" in tickers else 0,
        )

        primary_rows = sorted(
            [r for r in score_rows if r["ticker"] == selected_ticker],
            key=lambda x: x["quarter"],
        )
        quarters = [r["quarter"] for r in primary_rows]

        selected_quarter = st.sidebar.select_slider(
            "Review Quarter",
            options=quarters,
            value=quarters[-1],
        )

        default_overlay = DEFAULT_PAIRS.get(selected_ticker, "None")
        overlay_options = ["None"] + [t for t in tickers if t != selected_ticker]
        overlay_index = overlay_options.index(default_overlay) if default_overlay in overlay_options else 0
        enable_overlay = st.sidebar.checkbox("Overlay Peer Benchmark", value=(default_overlay != "None"))
        overlay_ticker = st.sidebar.selectbox(
            "Peer Benchmark Ticker",
            overlay_options,
            index=overlay_index,
            disabled=not enable_overlay,
        )

        q_row = next(r for r in primary_rows if r["quarter"] == selected_quarter)
        gov_row = gov_map.get((selected_ticker, selected_quarter), {})

        sector = q_row["sector"].capitalize()
        group = q_row["group"]
        is_distressed = group == "A"
        cur_score = q_row["composite_credit_score"]
        score_delta = gov_row.get("score_delta_qoq", 0.0)
        cur_dd = q_row["distance_to_default"]
        dd_delta = gov_row.get("dd_delta_qoq", 0.0)
        rating = q_row.get("internal_rating", "N/A")
        esc_tier = gov_row.get("escalation_tier", "Tier 0: Normal Monitoring")
        esc_sla = gov_row.get("escalation_sla", "Standard 90-Day Cycle")

        badge_cls = "badge-danger" if cur_score >= 70 else ("badge-warning" if cur_score >= 50 else "badge-safe")
        esc_cls = _tier_badge_class(esc_tier)

        col1, col2, col3, col4, col5 = st.columns(5)

        with col1:
            st.markdown(
                f"""
                <div class="kpi-card">
                    <div class="kpi-title">Risk Score &amp; Movement</div>
                    <div class="kpi-value">{cur_score:.1f}% <span style="font-size:0.9rem;color:#94a3b8;">({score_delta:+.1f} pp)</span></div>
                    <div class="kpi-sub"><span class="{badge_cls}">{rating}</span></div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        with col2:
            dd_str = f"{cur_dd:.2f}" if cur_dd is not None and cur_dd > -1.9 else "Delisted (-2.0)"
            st.markdown(
                f"""
                <div class="kpi-card">
                    <div class="kpi-title">Merton Distance-to-Default</div>
                    <div class="kpi-value">{dd_str}</div>
                    <div class="kpi-sub">QoQ Movement: {dd_delta:+.2f}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        with col3:
            st.markdown(
                f"""
                <div class="kpi-card">
                    <div class="kpi-title">Corporate Debt Facility</div>
                    <div class="kpi-value" style="font-size:1.15rem;">${q_row['ead_M']:,.1f}M EAD</div>
                    <div class="kpi-sub">{q_row.get('facility_id', '')} · LGD {q_row.get('lgd', 0.45)*100:.0f}%</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        with col4:
            st.markdown(
                f"""
                <div class="kpi-card">
                    <div class="kpi-title">Expected Loss (EL)</div>
                    <div class="kpi-value">${q_row['expected_loss_M']:,.1f}M</div>
                    <div class="kpi-sub">{sector} · Group {'A (Distressed)' if is_distressed else 'B (Healthy)'}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        with col5:
            st.markdown(
                f"""
                <div class="kpi-card">
                    <div class="kpi-title">Governance Escalation</div>
                    <div class="kpi-value" style="font-size:1.05rem;"><span class="{esc_cls}">{esc_tier}</span></div>
                    <div class="kpi-sub">{esc_sla} · Rules: {gov_row.get('breached_rules', 'None')}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        if gov_row.get("stakeholder_commentary"):
            st.markdown(
                f'<div class="callout-box"><b>Stakeholder Commentary (Credit Risk Review — {selected_quarter}):</b><br/>{gov_row["stakeholder_commentary"]}<br/><span style="color:#94a3b8;font-size:0.82rem;">Top Model Risk Drivers: {q_row.get("top_risk_drivers", "N/A")} · Facility: {q_row.get("facility_type", "N/A")}</span></div>',
                unsafe_allow_html=True,
            )

        st.subheader(f"{selected_ticker} — Composite Default Probability Trajectory & Risk Movement")

        try:
            import plotly.graph_objects as go

            scores = [r["composite_credit_score"] for r in primary_rows]
            fig = go.Figure()
            fig.add_hrect(y0=0, y1=40, fillcolor="rgba(16, 185, 129, 0.10)", line_width=0, annotation_text="Pass (<40%)", annotation_position="top left")
            fig.add_hrect(y0=40, y1=70, fillcolor="rgba(245, 158, 11, 0.12)", line_width=0, annotation_text="Watchlist / Substandard (40%-70%)", annotation_position="top left")
            fig.add_hrect(y0=70, y1=100, fillcolor="rgba(239, 68, 68, 0.15)", line_width=0, annotation_text="Critical Distress (>70%)", annotation_position="top left")

            fig.add_trace(
                go.Scatter(
                    x=quarters,
                    y=scores,
                    mode="lines+markers",
                    name=f"{selected_ticker} Risk Score (%)",
                    line=dict(color="#ef4444" if is_distressed else "#10b981", width=3.5),
                    marker=dict(size=8),
                )
            )

            if enable_overlay and overlay_ticker != "None":
                overlay_rows = sorted([r for r in score_rows if r["ticker"] == overlay_ticker], key=lambda x: x["quarter"])
                fig.add_trace(
                    go.Scatter(
                        x=[r["quarter"] for r in overlay_rows],
                        y=[r["composite_credit_score"] for r in overlay_rows],
                        mode="lines+markers",
                        name=f"Peer: {overlay_ticker} Risk Score (%)",
                        line=dict(color="#3b82f6", width=2.5, dash="dash"),
                        marker=dict(size=6),
                    )
                )

            if selected_ticker in COLLAPSE_EVENTS:
                evt_q, evt_text = COLLAPSE_EVENTS[selected_ticker]
                if evt_q in quarters:
                    evt_idx = quarters.index(evt_q)
                    fig.add_trace(
                        go.Scatter(
                            x=[evt_q],
                            y=[scores[evt_idx]],
                            mode="markers+text",
                            name="Collapse / Rescue Event",
                            marker=dict(color="#dc2626", size=16, symbol="x"),
                            text=[f"  <b>{evt_text}</b>"],
                            textposition="top right",
                        )
                    )

            fig.update_layout(
                template="plotly_dark",
                paper_bgcolor="#0b0f19",
                plot_bgcolor="#161e2e",
                height=440,
                margin=dict(l=40, r=40, t=40, b=40),
                yaxis=dict(title="Default Risk Score (%)", range=[0, 105], gridcolor="#243044"),
                xaxis=dict(title="Quarter", gridcolor="#243044"),
                showlegend=True,
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            )
            st.plotly_chart(fig, use_container_width=True)
        except ImportError:
            st.info("Install Plotly for interactive trajectory charts.")

        with st.expander(f"Detailed Underlying Financial Ratios & Market Signals — {selected_ticker} ({selected_quarter})", expanded=True):
            b_col1, b_col2, b_col3, b_col4, b_col5, b_col6 = st.columns(6)
            is_bank = sector.lower() == "bank"
            b_col1.metric("CET1 Ratio" if is_bank else "Altman Z-Score", f"{q_row['signal_1_solvency']:.3f}" if q_row["signal_1_solvency"] is not None else "N/A")
            b_col2.metric("Loan-to-Deposit" if is_bank else "Debt / EBITDA", f"{q_row['signal_2_leverage']:.3f}" if q_row["signal_2_leverage"] is not None else "N/A")
            b_col3.metric("NPL Ratio" if is_bank else "Interest Coverage", f"{q_row['signal_3_coverage']:.3f}" if q_row["signal_3_coverage"] is not None else "N/A")
            b_col4.metric("Net Interest Margin" if is_bank else "Current Ratio", f"{q_row['signal_4_liquidity']:.3f}" if q_row["signal_4_liquidity"] is not None else "N/A")
            b_col5.metric("Bank Leverage" if is_bank else "Cash Burn ($M)", f"{q_row['signal_5_cashflow']:.2f}" if q_row["signal_5_cashflow"] is not None else "N/A")
            b_col6.metric("Merton DD", f"{q_row['distance_to_default']:.2f}" if q_row["distance_to_default"] is not None else "Delisted")

    elif view_mode == "Governance, Escalation & Reviews":
        st.subheader("Proactive Governance, Exception Escalation & Credit Risk Review Commentary")
        kpis = escalation_summary.get("portfolio_governance_kpis", {})
        c1, c2, c3, c4 = st.columns(4)
        c1.markdown(f'<div class="kpi-card"><div class="kpi-title">Portfolio Facility EAD</div><div class="kpi-value">${kpis.get("total_facility_ead_M", 0):,.1f}M</div><div class="kpi-sub">14 Corporate &amp; Bank Facilities</div></div>', unsafe_allow_html=True)
        c2.markdown(f'<div class="kpi-card"><div class="kpi-title">Latest Quarter Expected Loss</div><div class="kpi-value">${kpis.get("latest_quarter_expected_loss_M", 0):,.1f}M</div><div class="kpi-sub">EL = PD × LGD × EAD</div></div>', unsafe_allow_html=True)
        c3.markdown(f'<div class="kpi-card"><div class="kpi-title">Active Escalations (2023Q4)</div><div class="kpi-value">{kpis.get("latest_active_escalations", 0)} / 14</div><div class="kpi-sub">Healthy False Escalations: {kpis.get("healthy_control_false_escalations", 0)}</div></div>', unsafe_allow_html=True)
        c4.markdown(f'<div class="kpi-card"><div class="kpi-title">Dataset Validation Audit</div><div class="kpi-value">{validation_report.get("validation_pass_rate_pct", 100):.0f}%</div><div class="kpi-sub">{validation_report.get("checks_passed", 0)}/{validation_report.get("checks_executed", 0)} Checks Passed</div></div>', unsafe_allow_html=True)

        review_quarter = st.selectbox("Select Review Quarter", sorted(list(set(r["quarter"] for r in gov_rows)), reverse=True))
        q_reviews = sorted([r for r in gov_rows if r["quarter"] == review_quarter], key=lambda x: x["composite_credit_score"], reverse=True)

        st.dataframe(
            [
                {
                    "Ticker": r["ticker"],
                    "Facility ID": r["facility_id"],
                    "EAD ($M)": f"${r['ead_M']:,.1f}",
                    "EL ($M)": f"${r['expected_loss_M']:,.1f}",
                    "Risk Score": f"{r['composite_credit_score']:.1f}%",
                    "QoQ Move": f"{r['score_delta_qoq']:+.1f} pp",
                    "Merton DD": f"{r['distance_to_default']:.2f}",
                    "Rating Migration": r["rating_migration"],
                    "Control Breaches": r["breached_rules"],
                    "Escalation Tier": r["escalation_tier"],
                    "SLA": r["escalation_sla"],
                    "Stakeholder Commentary": r["stakeholder_commentary"],
                }
                for r in q_reviews
            ],
            use_container_width=True,
        )

    elif view_mode == "Cohort Risk Heatmap & Ranking":
        st.subheader("14-Company Cross-Sectional Risk Ranking & Facility Exposure")
        latest_by_ticker = {}
        for r in score_rows:
            t = r["ticker"]
            if t not in latest_by_ticker or r["quarter"] > latest_by_ticker[t]["quarter"]:
                latest_by_ticker[t] = r
        sorted_comps = sorted(latest_by_ticker.values(), key=lambda x: x["composite_credit_score"], reverse=True)

        try:
            import plotly.express as px

            fig = px.bar(
                x=[r["ticker"] for r in sorted_comps],
                y=[r["composite_credit_score"] for r in sorted_comps],
                color=["Group A (Distressed)" if r["group"] == "A" else "Group B (Healthy)" for r in sorted_comps],
                color_discrete_map={"Group A (Distressed)": "#ef4444", "Group B (Healthy)": "#10b981"},
                labels={"x": "Borrower Ticker", "y": "Composite Risk Score (%)", "color": "Classification"},
                title="Latest Credit Risk Score Ranking Across 14-Borrower Portfolio",
            )
            fig.add_hline(y=60.0, line_dash="dash", line_color="#f59e0b", annotation_text="60% Escalation Threshold")
            fig.update_layout(template="plotly_dark", paper_bgcolor="#0b0f19", plot_bgcolor="#161e2e", height=460, yaxis=dict(range=[0, 105]))
            st.plotly_chart(fig, use_container_width=True)
        except ImportError:
            st.info("Install Plotly for interactive charts.")

        st.dataframe(
            [
                {
                    "Ticker": r["ticker"],
                    "Group": r["group"],
                    "Sector": r["sector"],
                    "Facility ID": r["facility_id"],
                    "EAD ($M)": f"${r['ead_M']:,.1f}",
                    "Expected Loss ($M)": f"${r['expected_loss_M']:,.1f}",
                    "Risk Score (%)": f"{r['composite_credit_score']:.1f}%",
                    "Internal Rating": r["internal_rating"],
                    "Merton DD": f"{r['distance_to_default']:.2f}" if r["distance_to_default"] is not None else "Delisted",
                    "Top Risk Drivers": r.get("top_risk_drivers", ""),
                }
                for r in sorted_comps
            ],
            use_container_width=True,
        )

    elif view_mode == "Backtest & Classification Models":
        st.subheader("Classification Model Benchmark, Risk Drivers & Formal Backtest")
        if backtest_summary:
            adv_60 = backtest_summary["group_a_advance_warning"]["threshold_60_pct"]["average_quarters_warning"]
            adv_60_mos = backtest_summary["group_a_advance_warning"]["threshold_60_pct"]["average_months_warning"]
            fp_60_cnt = backtest_summary["group_b_false_positives"]["threshold_60_pct"]["false_positive_count"]
            fp_60_pct = backtest_summary["group_b_false_positives"]["threshold_60_pct"]["false_positive_rate_pct"]

            c1, c2, c3 = st.columns(3)
            c1.markdown(f'<div class="kpi-card"><div class="kpi-title">Average Advance Warning</div><div class="kpi-value">{adv_60:.2f} Quarters</div><div class="kpi-sub">~{adv_60_mos:.1f} Months prior to collapse</div></div>', unsafe_allow_html=True)
            c2.markdown(f'<div class="kpi-card"><div class="kpi-title">Healthy False Positive Rate</div><div class="kpi-value">{fp_60_pct:.1f}%</div><div class="kpi-sub">{fp_60_cnt}/7 Healthy Controls Crossed 60%</div></div>', unsafe_allow_html=True)
            c3.markdown(f'<div class="kpi-card"><div class="kpi-title">Dataset Validation Status</div><div class="kpi-value">{validation_report.get("overall_status", "PASSED")}</div><div class="kpi-sub">{validation_report.get("checks_passed", 0)}/{validation_report.get("checks_executed", 0)} Checks Passed</div></div>', unsafe_allow_html=True)

        if model_comparison.get("models"):
            st.subheader("Multi-Model Classification Benchmark (5-Fold Stratified Cross-Validation)")
            st.dataframe(
                [
                    {
                        "Model": m["model_name"],
                        "Role": m["role"],
                        "CV ROC-AUC": f"{m['cv_roc_auc']:.4f}",
                        "CV F1": f"{m['cv_f1_score']:.4f}",
                        "Precision": f"{m['cv_precision']:.4f}",
                        "Recall": f"{m['cv_recall']:.4f}",
                        "Brier Score": f"{m['cv_brier_score']:.4f}",
                    }
                    for m in model_comparison["models"]
                ],
                use_container_width=True,
            )

        if model_comparison.get("risk_driver_ranking"):
            st.subheader("Core Risk Driver Attribution Ranking")
            st.dataframe(
                [
                    {
                        "Risk Driver": d["display_name"],
                        "Logistic Weight": f"{d['logistic_weight']:+.4f}",
                        "Mean Normalized Importance": f"{d['normalized_importance_avg']*100:.1f}%",
                    }
                    for d in model_comparison["risk_driver_ranking"]
                ],
                use_container_width=True,
            )


if __name__ == "__main__":
    main()
