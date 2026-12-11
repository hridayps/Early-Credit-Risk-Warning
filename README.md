# Early Credit Risk Warning System

### *Predictive Risk Analysis Framework* | [**Live Intelligent Solution Dashboard →**](https://hridayps.github.io/Early-Credit-Risk-Warning/)

An automated credit risk early-warning framework aligned with commercial banking standards. It evaluates corporate debt facilities and banking counterparties, validates underlying financial datasets, quantifies default probabilities, monitors risk thresholds for proactive exception escalation, and surfaces concise, data-driven stakeholder commentary in an interactive **Intelligent Solution Dashboard**.

---

## Why This Project?

Traditional accounting ratios often lag market distress by several quarters—and standard corporate metrics break down when applied to banks. This framework combines **sector-tailored financial ratios** with **market-based solvency signals** and **classification models** to flag deteriorating credit exposures well before default or emergency intervention.

---

## Key Highlights

- **~13.7 Months Average Early Warning**: Across 7 major 2023 corporate and bank collapses (Credit Suisse, Silicon Valley Bank, Bed Bath & Beyond, Party City, Rite Aid, WeWork, and Venator Materials), the framework flagged elevated default risk well ahead of bankruptcy or rescue.
- **Zero False Positives on Healthy Peers**: None of the 7 solvent control institutions (JPMorgan Chase, Goldman Sachs, Apple, Microsoft, Costco, Target, and Air Products) triggered false escalation alerts.
- **Credit Suisse Case Study**: While Credit Suisse's reported CET1 capital ratio still appeared healthy in early 2022, rising market equity volatility pushed its structural solvency signal into the warning zone **3 quarters before** the March 2023 UBS rescue.

---

## How It Works

1. **Dataset & Facility Validation**: Audits incoming financial statements, market price coverage, and corporate debt facility exposures for completeness and accounting consistency before scoring.
2. **Financial Ratios & Market Solvency**: Routes borrowers to sector-appropriate metrics (e.g., Altman Z-Score, Leverage, Coverage, and Liquidity for corporates; CET1, Loan-to-Deposit, and NPL ratios for banks) alongside market-based Distance-to-Default.
3. **Classification & Default Probability Scoring**: Evaluates classification models (Logistic Regression scorecard benchmarked against Random Forest and Gradient Boosting) to quantify default probabilities, attribute key risk drivers, and assign internal credit grades.
4. **Threshold Monitoring & Exception Escalation**: Tracks quarter-over-quarter risk movements and threshold breaches, routing deteriorating exposures through a tiered governance and SLA escalation workflow with automated **stakeholder commentary** for credit risk reviews.
5. **Interactive Intelligent Solution Dashboard**: Visualizes risk trajectories, peer benchmarks, facility exposures, governance escalations, and review commentary via GitHub Pages and Streamlit.

*For detailed mathematical formulations and empirical tables, see [research_note.md](research_note.md) and the [Credit Opportunity Memorandum (PDF)](reports/Credit_Opportunity_Memo_CreditSuisse.pdf).*

---

## Repository Overview

```text
Early-Credit-Risk-Warning/
├── start.py               # Single-command pipeline & dashboard launcher
├── src/                   # Validation, ratio engine, Merton DD, classification, governance & backtest
├── dashboard/             # Streamlit & standalone HTML Intelligent Solution dashboards
├── docs/                  # Live GitHub Pages dashboard
├── data/                  # Generated risk scores, validation reports, governance & backtest outputs
├── reports/               # Credit Suisse Credit Opportunity Memorandum (PDF / HTML / MD)
└── research_note.md       # Detailed quantitative & governance methodology
```

---

## Quick Start

```bash
pip install -r requirements.txt
python start.py
```

Or run the pipeline and Streamlit dashboard separately:

```bash
python src/run_pipeline.py
streamlit run dashboard/app.py
```
